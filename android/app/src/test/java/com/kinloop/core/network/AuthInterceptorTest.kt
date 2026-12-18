package com.kinloop.core.network

import com.kinloop.core.security.TokenStore
import okhttp3.OkHttpClient
import okhttp3.Request
import okhttp3.mockwebserver.MockResponse
import okhttp3.mockwebserver.MockWebServer
import org.junit.After
import org.junit.Assert.assertEquals
import org.junit.Assert.assertNull
import org.junit.Before
import org.junit.Test

class AuthInterceptorTest {
  private class FakeTokenStore(
    @Volatile var access: String?,
  ) : TokenStore {
    override suspend fun accessToken(): String? = access

    override suspend fun refreshToken(): String? = null

    override suspend fun save(
      accessToken: String,
      refreshToken: String,
    ) = Unit

    override suspend fun clear() = Unit
  }

  private lateinit var server: MockWebServer
  private lateinit var client: OkHttpClient

  @Before
  fun setUp() {
    server = MockWebServer()
    server.start()
    client = OkHttpClient.Builder().build()
  }

  @After
  fun tearDown() {
    server.shutdown()
  }

  @Test
  fun addsTheBearerTokenWhenOneExists() {
    val store = FakeTokenStore("token-1")
    val withAuth = client.newBuilder().addInterceptor(AuthInterceptor(store)).build()
    server.enqueue(MockResponse().setResponseCode(200).setBody("{}"))

    withAuth.newCall(Request.Builder().url(server.url("/api/v1/users/me")).build()).execute()

    assertEquals("Bearer token-1", server.takeRequest().getHeader("Authorization"))
  }

  @Test
  fun sendsNoAuthorizationHeaderWithoutAToken() {
    val withAuth = client.newBuilder().addInterceptor(AuthInterceptor(FakeTokenStore(null))).build()
    server.enqueue(MockResponse().setResponseCode(200).setBody("{}"))

    withAuth.newCall(Request.Builder().url(server.url("/api/v1/users/me")).build()).execute()

    assertNull(server.takeRequest().getHeader("Authorization"))
  }

  @Test
  fun readsTheTokenPerRequestInsteadOfCachingIt() {
    // The token arrives after the client was built; every request must re-read the store.
    val store = FakeTokenStore(null)
    val withAuth = client.newBuilder().addInterceptor(AuthInterceptor(store)).build()
    server.enqueue(MockResponse().setResponseCode(200).setBody("{}"))
    server.enqueue(MockResponse().setResponseCode(200).setBody("{}"))

    withAuth.newCall(Request.Builder().url(server.url("/health")).build()).execute()
    assertNull(server.takeRequest().getHeader("Authorization"))

    store.access = "late-token"
    withAuth.newCall(Request.Builder().url(server.url("/health")).build()).execute()
    assertEquals("Bearer late-token", server.takeRequest().getHeader("Authorization"))
  }
}
