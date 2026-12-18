package com.kinloop.core.network

import com.kinloop.core.security.DeviceIdentity
import com.kinloop.core.security.SigningString
import okhttp3.Interceptor
import okhttp3.RequestBody.Companion.toRequestBody
import okhttp3.Response
import okio.Buffer
import java.security.SecureRandom
import java.util.Base64

/**
 * Adds X-Device-Id / X-Timestamp / X-Nonce / X-Signature to every request.
 *
 * The signature covers the exact bytes that go on the wire: the body is buffered
 * once, hashed as-is, and re-attached unchanged. Scheme:
 * `docs/security/device-identity.md`.
 */
class DeviceSignatureInterceptor(
  private val identity: DeviceIdentity,
  private val clock: () -> Long = { System.currentTimeMillis() / 1000 },
  private val nonce: () -> String = { randomNonce() },
) : Interceptor {
  override fun intercept(chain: Interceptor.Chain): Response {
    val request = chain.request()
    val originalBody = request.body
    val bodyBytes =
      originalBody?.let { body ->
        Buffer().also { body.writeTo(it) }.readByteArray()
      } ?: ByteArray(0)

    val timestamp = clock().toString()
    val nonceValue = nonce()
    val pathWithQuery =
      request.url.encodedPath +
        (request.url.encodedQuery?.let { "?$it" } ?: "")
    val canonical =
      SigningString.build(request.method, pathWithQuery, timestamp, nonceValue, bodyBytes)

    val signed =
      request
        .newBuilder()
        .header(HEADER_DEVICE_ID, identity.deviceId)
        .header(HEADER_TIMESTAMP, timestamp)
        .header(HEADER_NONCE, nonceValue)
        .header(HEADER_SIGNATURE, identity.sign(canonical.toByteArray(Charsets.UTF_8)))
        .method(
          request.method,
          if (originalBody != null) bodyBytes.toRequestBody(originalBody.contentType()) else null,
        )
        .build()
    return chain.proceed(signed)
  }

  companion object {
    const val HEADER_DEVICE_ID = "X-Device-Id"
    const val HEADER_TIMESTAMP = "X-Timestamp"
    const val HEADER_NONCE = "X-Nonce"
    const val HEADER_SIGNATURE = "X-Signature"

    /** base64url of 16 random bytes, no padding (server requires 16+ bytes). */
    fun randomNonce(): String {
      val bytes = ByteArray(16).also { SecureRandom().nextBytes(it) }
      return Base64.getUrlEncoder().withoutPadding().encodeToString(bytes)
    }
  }
}
