package com.kinloop.core.security

import androidx.test.ext.junit.runners.AndroidJUnit4
import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertNotEquals
import org.junit.Assert.assertTrue
import org.junit.Test
import org.junit.runner.RunWith
import java.util.Base64

/** AES-GCM key lives in the Keystore here; the JVM twin of this test uses a fixed key. */
@RunWith(AndroidJUnit4::class)
class KeystoreTokenCipherTest {
  private val cipher = TokenCipher(KeystoreKeyProvider())

  @Test
  fun roundTripThroughTheKeystoreKey() {
    val token = "eyJhbGciOiJIUzI1NiJ9.payload.signature"

    val encrypted = cipher.encrypt(token)

    assertNotEquals(token, encrypted)
    assertFalse(encrypted.contains(token))
    assertEquals(token, cipher.decrypt(encrypted))
  }

  @Test
  fun freshIvPerEncryption() {
    val token = "same-token-every-time"
    assertNotEquals(cipher.encrypt(token), cipher.encrypt(token))
  }

  @Test
  fun storedBlobIsBase64OfIvPlusCiphertext() {
    val encrypted = cipher.encrypt("token")
    val raw = Base64.getDecoder().decode(encrypted)
    // 12-byte IV + at least 16 bytes of GCM tag, no plaintext anywhere.
    assertTrue(raw.size > TokenCipher.IV_BYTES + 16)
    assertFalse(String(raw, Charsets.ISO_8859_1).contains("token"))
  }
}
