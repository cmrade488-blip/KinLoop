package com.kinloop.core.security

import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertNotEquals
import org.junit.Assert.assertThrows
import org.junit.Assert.assertTrue
import org.junit.Test
import java.security.GeneralSecurityException
import java.util.Base64
import javax.crypto.SecretKey
import javax.crypto.spec.SecretKeySpec

class TokenCipherTest {
  private val keyProvider =
    KeyProvider { SecretKeySpec(ByteArray(32) { index -> index.toByte() }, "AES") }

  private val cipher = TokenCipher(keyProvider)

  @Test
  fun roundTripsAToken() {
    val token = "eyJhbGciOiJIUzI1NiJ9.payload.signature"
    assertEquals(token, cipher.decrypt(cipher.encrypt(token)))
  }

  @Test
  fun ciphertextNeverContainsThePlaintext() {
    val token = "super-secret-refresh-token"
    val encrypted = cipher.encrypt(token)
    assertNotEquals(token, encrypted)
    assertFalse(encrypted.contains(token))
    val decoded = String(Base64.getDecoder().decode(encrypted), Charsets.ISO_8859_1)
    assertFalse(decoded.contains(token))
  }

  @Test
  fun usesAFreshIvPerCall() {
    val token = "same-input"
    assertNotEquals(cipher.encrypt(token), cipher.encrypt(token))
  }

  @Test
  fun tamperedCiphertextIsRejected() {
    val encrypted = cipher.encrypt("token-to-protect")
    val raw = Base64.getDecoder().decode(encrypted)
    raw[raw.size - 1] = (raw[raw.size - 1].toInt() xor 0x01).toByte()
    val tampered = Base64.getEncoder().encodeToString(raw)
    assertThrows(GeneralSecurityException::class.java) { cipher.decrypt(tampered) }
  }

  @Test
  fun truncatedCiphertextIsRejected() {
    assertThrows(IllegalArgumentException::class.java) { cipher.decrypt("AAAA") }
  }

  @Test
  fun keyComesFromTheInjectedProvider() {
    // The same provider must be used for both directions - decryption with a
    // different key fails, proving no key material is embedded in the wrapper.
    val other: SecretKey = SecretKeySpec(ByteArray(32) { 7 }, "AES")
    val encrypted = cipher.encrypt("token")
    val wrong = TokenCipher(KeyProvider { other })
    assertThrows(GeneralSecurityException::class.java) { wrong.decrypt(encrypted) }
    assertTrue(cipher.decrypt(encrypted).isNotEmpty())
  }
}
