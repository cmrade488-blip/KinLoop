package com.kinloop.core.network

import com.kinloop.core.security.DeviceIdentity
import com.kinloop.core.security.SigningString
import okhttp3.MediaType.Companion.toMediaType
import okhttp3.OkHttpClient
import okhttp3.Request
import okhttp3.RequestBody.Companion.toRequestBody
import okhttp3.mockwebserver.MockResponse
import okhttp3.mockwebserver.MockWebServer
import org.junit.After
import org.junit.Assert.assertArrayEquals
import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertNotNull
import org.junit.Assert.assertTrue
import org.junit.Before
import org.junit.Test
import java.util.Base64

class DeviceSignatureInterceptorTest {
  private class FakeIdentity : DeviceIdentity {
    override val deviceId = "3f1d2a4c-8e6b-4a5f-9c3d-1b2e3f4a5b6c"
    var lastSigned: ByteArray? = null

    override fun publicKeyBase64(): String = "unused-in-this-test"

    override fun sign(message: ByteArray): String {
      lastSigned = message
      return "ZmFrZS1zaWduYXR1cmU"
    }
  }

  private lateinit var server: MockWebServer
  private val identity = FakeIdentity()

  @Before
  fun setUp() {
    server = MockWebServer()
    server.start()
  }

  @After
  fun tearDown() {
    server.shutdown()
  }

  private fun clientWith(
    clock: () -> Long = { 1766012345L },
    nonce: () -> String = { NONCE },
  ) = OkHttpClient.Builder()
    .addInterceptor(DeviceSignatureInterceptor(identity, clock = clock, nonce = nonce))
    .build()

  @Test
  fun signsTheExactBytesThatAreSent() {
    server.enqueue(MockResponse().setResponseCode(200).setBody("{}"))
    val body = """{"name":"Pixel 9"}"""

    clientWith()
      .newCall(
        Request
          .Builder()
          .url(server.url("/api/v1/devices/abc?x=1"))
          .post(body.toRequestBody("application/json".toMediaType()))
          .build(),
      ).execute()

    val recorded = server.takeRequest()
    val sentBytes = recorded.body.readByteArray()
    // The signature covered exactly the bytes on the wire.
    assertArrayEquals(body.toByteArray(Charsets.UTF_8), sentBytes)
    val canonical =
      SigningString.build(
        method = "POST",
        pathWithQuery = recorded.path!!,
        timestamp = "1766012345",
        nonce = NONCE,
        body = sentBytes,
      )
    assertEquals(canonical, identity.lastSigned!!.toString(Charsets.UTF_8))
    assertEquals(canonical.toByteArray(Charsets.UTF_8).toList(), identity.lastSigned!!.toList())
  }

  @Test
  fun setsAllFourSigningHeaders() {
    server.enqueue(MockResponse().setResponseCode(200).setBody("{}"))

    clientWith()
      .newCall(Request.Builder().url(server.url("/api/v1/devices")).post("{}".toRequestBody()).build())
      .execute()

    val recorded = server.takeRequest()
    assertEquals(identity.deviceId, recorded.getHeader("X-Device-Id"))
    assertEquals("1766012345", recorded.getHeader("X-Timestamp"))
    assertEquals(NONCE, recorded.getHeader("X-Nonce"))
    assertNotNull(recorded.getHeader("X-Signature"))
  }

  @Test
  fun getWithoutBodySignsTheHashOfTheEmptyString() {
    server.enqueue(MockResponse().setResponseCode(200).setBody("{}"))

    clientWith().newCall(Request.Builder().url(server.url("/api/v1/devices")).build()).execute()

    val recorded = server.takeRequest()
    val expected =
      SigningString.build("GET", "/api/v1/devices", "1766012345", NONCE, ByteArray(0))
    assertEquals(expected, identity.lastSigned!!.toString(Charsets.UTF_8))
    assertTrue(expected.contains(SigningString.sha256Hex(ByteArray(0))))
  }

  @Test
  fun defaultNonceIs16RandomBase64urlBytes() {
    val nonce = DeviceSignatureInterceptor.randomNonce()
    assertFalse(nonce.contains("="))
    val decoded = Base64.getUrlDecoder().decode(nonce)
    assertEquals(16, decoded.size)
    // Two calls must not collide (replay protection depends on it).
    assertFalse(nonce == DeviceSignatureInterceptor.randomNonce())
  }

  companion object {
    private const val NONCE = "bm9uY2UtMTYtYnl0ZXMtMDAw"
  }
}
