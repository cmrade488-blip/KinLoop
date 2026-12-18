package com.kinloop.core.network

import com.kinloop.core.security.TokenStore
import kotlinx.coroutines.runBlocking
import okhttp3.Interceptor
import okhttp3.Response

/** Adds `Authorization: Bearer <access token>` to every request when a token exists. */
class AuthInterceptor(private val tokenStore: TokenStore) : Interceptor {
  override fun intercept(chain: Interceptor.Chain): Response {
    // Interceptors run on OkHttp's threads, never the main thread.
    val token = runBlocking { tokenStore.accessToken() }
    val request =
      if (token.isNullOrEmpty()) {
        chain.request()
      } else {
        chain.request().newBuilder().header("Authorization", "Bearer $token").build()
      }
    return chain.proceed(request)
  }
}
