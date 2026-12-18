package com.kinloop.core.network

import com.kinloop.core.network.dto.TokenPair
import com.kinloop.core.security.TokenStore
import okhttp3.Protocol
import okhttp3.Request
import okhttp3.Response
import org.junit.Assert.assertEquals
import org.junit.Assert.assertNotNull
import org.junit.Assert.assertNull
import org.junit.Assert.assertTrue
import org.junit.Test
import java.util.concurrent.CountDownLatch
import java.util.concurrent.Executors
import java.util.concurrent.TimeUnit
import java.util.concurrent.atomic.AtomicInteger

class TokenAuthenticatorTest {
  private class FakeTokenStore(
    @Volatile var access: String? = OLD_ACCESS,
    @Volatile var refresh: String? = OLD_REFRESH,
  ) : TokenStore {
    override suspend fun accessToken(): String? = access

    override suspend fun refreshToken(): String? = refresh

    override suspend fun save(
      accessToken: String,
      refreshToken: String,
    ) {
      access = accessToken
      refresh = refreshToken
    }

    override suspend fun clear() {
      access = null
      refresh = null
    }
  }

  private fun request(): Request =
    Request.Builder().url("http://localhost/api/v1/devices").header("Authorization", "Bearer $OLD_ACCESS").build()

  private fun unauthorized(
    request: Request,
    prior: Response? = null,
  ): Response =
    Response.Builder()
      .request(request)
      .protocol(Protocol.HTTP_1_1)
      .code(401)
      .message("Unauthorized")
      .apply { if (prior != null) priorResponse(prior) }
      .build()

  @Test
  fun refreshesExactlyOnceUnderConcurrent401s() {
    val store = FakeTokenStore()
    val refreshCount = AtomicInteger()
    val loggedOut = AtomicInteger()
    val authenticator =
      TokenAuthenticator(
        tokenStore = store,
        refresh = {
          refreshCount.incrementAndGet()
          // Hold the mutex long enough for every other request to queue up.
          Thread.sleep(200)
          TokenPair(NEW_ACCESS, NEW_REFRESH, 900, "bearer")
        },
        onLoggedOut = { loggedOut.incrementAndGet() },
      )

    val pool = Executors.newFixedThreadPool(8)
    try {
      val start = CountDownLatch(1)
      val futures =
        (1..8).map {
          pool.submit<Request?> {
            start.await()
            authenticator.authenticate(null, unauthorized(request()))
          }
        }
      start.countDown()
      val retried = futures.map { it.get(10, TimeUnit.SECONDS) }

      assertEquals(1, refreshCount.get())
      assertEquals(0, loggedOut.get())
      retried.forEach { retry ->
        assertNotNull(retry)
        assertEquals("Bearer $NEW_ACCESS", retry!!.header("Authorization"))
      }
      assertEquals(NEW_ACCESS, store.access)
      assertEquals(NEW_REFRESH, store.refresh)
    } finally {
      pool.shutdownNow()
    }
  }

  @Test
  fun retriesWithTheTokenAnotherRequestAlreadySaved() {
    val store = FakeTokenStore()
    val refreshCount = AtomicInteger()
    val authenticator =
      TokenAuthenticator(
        tokenStore = store,
        refresh = {
          refreshCount.incrementAndGet()
          TokenPair(NEW_ACCESS, NEW_REFRESH, 900, "bearer")
        },
        onLoggedOut = {},
      )

    // Simulate losing the race: while we waited, someone else refreshed.
    store.access = NEW_ACCESS
    store.refresh = NEW_REFRESH

    val retry = authenticator.authenticate(null, unauthorized(request()))

    assertNotNull(retry)
    assertEquals("Bearer $NEW_ACCESS", retry!!.header("Authorization"))
    assertEquals(0, refreshCount.get())
  }

  @Test
  fun clearsTokensAndSignalsLogoutWhenRefreshFails() {
    val store = FakeTokenStore()
    var loggedOut = false
    val authenticator =
      TokenAuthenticator(
        tokenStore = store,
        refresh = { null },
        onLoggedOut = { loggedOut = true },
      )

    val retry = authenticator.authenticate(null, unauthorized(request()))

    assertNull(retry)
    assertNull(store.access)
    assertNull(store.refresh)
    assertTrue(loggedOut)
  }

  @Test
  fun stopsAfterOneRetrySoABadNewTokenCannotLoop() {
    val store = FakeTokenStore()
    val refreshCount = AtomicInteger()
    val authenticator =
      TokenAuthenticator(
        tokenStore = store,
        refresh = {
          refreshCount.incrementAndGet()
          TokenPair(NEW_ACCESS, NEW_REFRESH, 900, "bearer")
        },
        onLoggedOut = {},
      )

    val first = unauthorized(request())
    val second = unauthorized(request(), prior = first)

    // The retry got a second 401: give up instead of refreshing forever.
    assertNull(authenticator.authenticate(null, second))
    assertEquals(0, refreshCount.get())
  }

  companion object {
    private const val OLD_ACCESS = "old-access-token"
    private const val OLD_REFRESH = "old-refresh-token"
    private const val NEW_ACCESS = "new-access-token"
    private const val NEW_REFRESH = "new-refresh-token"
  }
}
