package com.kinloop.core.security

import android.security.keystore.KeyGenParameterSpec
import android.security.keystore.KeyProperties
import java.security.KeyStore
import javax.crypto.KeyGenerator
import javax.crypto.SecretKey

/**
 * A 256-bit AES-GCM key inside the Android Keystore (non-exportable). Used by
 * [TokenCipher] to encrypt tokens before they touch DataStore.
 */
class KeystoreKeyProvider : KeyProvider {
  private val keyStore: KeyStore =
    KeyStore.getInstance(ANDROID_KEYSTORE).apply { load(null) }

  override fun secretKey(): SecretKey {
    if (!keyStore.containsAlias(ALIAS)) generateKey()
    return keyStore.getKey(ALIAS, null) as SecretKey
  }

  private fun generateKey() {
    val spec =
      KeyGenParameterSpec.Builder(
        ALIAS,
        KeyProperties.PURPOSE_ENCRYPT or KeyProperties.PURPOSE_DECRYPT,
      )
        .setBlockModes(KeyProperties.BLOCK_MODE_GCM)
        .setEncryptionPaddings(KeyProperties.ENCRYPTION_PADDING_NONE)
        .setKeySize(KEY_BITS)
        .build()
    val generator = KeyGenerator.getInstance(KeyProperties.KEY_ALGORITHM_AES, ANDROID_KEYSTORE)
    generator.init(spec)
    generator.generateKey()
  }

  companion object {
    private const val ANDROID_KEYSTORE = "AndroidKeyStore"
    private const val ALIAS = "kinloop_token_key"
    private const val KEY_BITS = 256
  }
}
