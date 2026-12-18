package com.kinloop.core.security

import java.security.SecureRandom
import java.util.Base64
import javax.crypto.Cipher
import javax.crypto.SecretKey
import javax.crypto.spec.GCMParameterSpec

/** Supplies the AES key for [TokenCipher]; the Android impl keeps it in the Keystore. */
fun interface KeyProvider {
  fun secretKey(): SecretKey
}

/**
 * AES-256-GCM encrypt/decrypt wrapper around token strings.
 *
 * Output is base64(IV || ciphertext); a fresh random IV per call. The key provider
 * is injected so JVM tests can exercise the wrapper with a fixed key while the app
 * uses [KeystoreKeyProvider] (non-exportable, Keystore-backed).
 */
class TokenCipher(private val keyProvider: KeyProvider) {
  private val random = SecureRandom()

  fun encrypt(plaintext: String): String {
    val iv = ByteArray(IV_BYTES).also { random.nextBytes(it) }
    val cipher = Cipher.getInstance(TRANSFORMATION)
    cipher.init(Cipher.ENCRYPT_MODE, keyProvider.secretKey(), GCMParameterSpec(TAG_BITS, iv))
    val ciphertext = cipher.doFinal(plaintext.toByteArray(Charsets.UTF_8))
    return Base64.getEncoder().encodeToString(iv + ciphertext)
  }

  fun decrypt(encoded: String): String {
    val raw = Base64.getDecoder().decode(encoded)
    require(raw.size > IV_BYTES) { "ciphertext too short" }
    val cipher = Cipher.getInstance(TRANSFORMATION)
    cipher.init(
      Cipher.DECRYPT_MODE,
      keyProvider.secretKey(),
      GCMParameterSpec(TAG_BITS, raw, 0, IV_BYTES),
    )
    return String(cipher.doFinal(raw, IV_BYTES, raw.size - IV_BYTES), Charsets.UTF_8)
  }

  companion object {
    const val TRANSFORMATION = "AES/GCM/NoPadding"
    const val IV_BYTES = 12
    const val TAG_BITS = 128
  }
}
