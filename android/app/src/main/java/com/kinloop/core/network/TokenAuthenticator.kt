package com.kinloop.core.network

import com.kinloop.core.network.dto.TokenPair
import com.kinloop.core.security.TokenStore
import kotlinx.coroutines.runBlocking
import kotlinx.coroutines.sync.Mutex
import kotlinx.coroutines.sync.withLock
import okhttp3.Authenticator
import okhttp3.Request
import okhttp3.Response
import okhttp3.Route

/**
 * Refreshes the access token once on 401 and retries the request.
 *
 * Exactly one refresh runs at a time: concurrent 401s queue on [mutex], and each
 * re-checks the store afterwards - whoever lost the race reuses the token the
 * winner just saved instead of refreshing again. When [refresh] fails (returns
 * null) the tokens are cleared and [onLoggedOut] signals the UI to return to login.
 *
 * [refresh] must return null on failure rather than throw.
 */
class TokenAuthenticator(
  private val tokenStore: TokenStore,
  private val refresh: suspend () -> TokenPair?,
  private val onLoggedOut: () -> Unit,
) : Authenticator {
  private val mutex = Mutex()

  override fun authenticate(
    route: Route?,
    response: Response,
  ): Request? {
    // One retry per request chain; a second 401 means the new token is also bad.
    if (responseCount(response) >= MAX_ATTEMPTS) return null

    return runBlocking {
      mutex.withLock {
        val current = tokenStore.accessToken()
        val sent = response.request.header(AUTHORIZATION)
        if (!current.isNullOrEmpty() && sent != "Bearer $current") {
          // Another request already refreshed while we waited: reuse its token.
          return@withLock retryWith(response.request, current)
        }

        val pair = refresh()
        if (pair == null) {
          tokenStore.clear()
          onLoggedOut()
          null
        } else {
          tokenStore.save(pair.accessToken, pair.refreshToken)
          retryWith(response.request, pair.accessToken)
        }
      }
    }
  }

  private fun retryWith(
    request: Request,
    accessToken: String,
  ): Request = request.newBuilder().header(AUTHORIZATION, "Bearer $accessToken").build()

  private fun responseCount(response: Response): Int {
    var count = 1
    var prior = response.priorResponse
    while (prior != null) {
      count++
      prior = prior.priorResponse
    }
    return count
  }

  companion object {
    private const val AUTHORIZATION = "Authorization"
    private const val MAX_ATTEMPTS = 2
  }
}
