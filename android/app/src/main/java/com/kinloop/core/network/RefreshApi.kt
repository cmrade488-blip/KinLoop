package com.kinloop.core.network

import com.kinloop.core.network.dto.RefreshRequest
import com.kinloop.core.network.dto.TokenPair
import retrofit2.http.Body
import retrofit2.http.POST

/**
 * Token refresh, called by [com.kinloop.core.network.TokenAuthenticator].
 *
 * Kept separate from [AuthApi] and built on a bare OkHttpClient with no
 * interceptors and no authenticator: a refresh must never recurse into itself,
 * add a stale bearer token, or be blocked by a mutex it already holds.
 */
interface RefreshApi {
  @POST("api/v1/auth/refresh")
  suspend fun refresh(
    @Body body: RefreshRequest,
  ): TokenPair
}
