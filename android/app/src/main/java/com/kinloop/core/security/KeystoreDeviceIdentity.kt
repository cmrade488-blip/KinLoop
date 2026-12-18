package com.kinloop.core.security

import android.content.Context
import android.os.Build
import android.security.keystore.KeyGenParameterSpec
import android.security.keystore.KeyProperties
import android.util.Log
import java.security.GeneralSecurityException
import java.security.KeyPairGenerator
import java.security.KeyStore
import java.security.PrivateKey
import java.security.Signature
import java.security.spec.ECGenParameterSpec
import java.util.Base64
import java.util.UUID

/**
 * `DeviceIdentity` backed by the Android Keystore: the ECDSA P-256 private key is
 * generated on-device, non-exportable, and never leaves hardware.
 *
 * StrongBox is requested first (API 28+); if the device has no StrongBox the key
 * falls back to TEE. Which one was used is logged at INFO once, at generation -
 * never any key material.
 */
class KeystoreDeviceIdentity(context: Context) : DeviceIdentity {
  private val prefs = context.getSharedPreferences(PREFS_NAME, Context.MODE_PRIVATE)

  override val deviceId: String =
    prefs.getString(KEY_DEVICE_ID, null)
      ?: UUID.randomUUID().toString().also { fresh ->
        prefs.edit().putString(KEY_DEVICE_ID, fresh).apply()
      }

  private val keyStore: KeyStore =
    KeyStore.getInstance(ANDROID_KEYSTORE).apply { load(null) }

  init {
    ensureKeyPair()
  }

  override fun publicKeyBase64(): String {
    val publicKey = keyStore.getCertificate(ALIAS).publicKey
    return Base64.getEncoder().encodeToString(publicKey.encoded)
  }

  override fun sign(message: ByteArray): String {
    val signature = Signature.getInstance(SIGNATURE_ALGORITHM)
    signature.initSign(privateKey())
    signature.update(message)
    return Base64.getEncoder().encodeToString(signature.sign())
  }

  private fun privateKey(): PrivateKey = keyStore.getKey(ALIAS, null) as PrivateKey

  private fun ensureKeyPair() {
    if (keyStore.containsAlias(ALIAS)) return
    val hardware =
      if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.P && generateKey(strongBox = true)) {
        "StrongBox"
      } else {
        check(generateKey(strongBox = false)) { "cannot generate the device signing key" }
        "TEE"
      }
    // INFO only: which hardware holds the key, never the key itself.
    Log.i(TAG, "device signing key generated in $hardware")
  }

  /** Returns false when StrongBox is unavailable so the caller can fall back to TEE. */
  private fun generateKey(strongBox: Boolean): Boolean =
    try {
      val spec =
        KeyGenParameterSpec.Builder(ALIAS, KeyProperties.PURPOSE_SIGN)
          .setAlgorithmParameterSpec(ECGenParameterSpec(CURVE))
          .setDigests(KeyProperties.DIGEST_SHA256)
          .apply { if (strongBox) setIsStrongBoxBacked(true) }
          .build()
      val generator = KeyPairGenerator.getInstance(KeyProperties.KEY_ALGORITHM_EC, ANDROID_KEYSTORE)
      generator.initialize(spec)
      generator.generateKeyPair()
      true
    } catch (error: GeneralSecurityException) {
      Log.i(TAG, "strongBox unavailable (${error.javaClass.simpleName}), falling back to TEE")
      false
    } catch (error: SecurityException) {
      Log.i(TAG, "strongBox unavailable (${error.javaClass.simpleName}), falling back to TEE")
      false
    }

  companion object {
    private const val TAG = "KinLoop"
    private const val PREFS_NAME = "kinloop_device"
    private const val KEY_DEVICE_ID = "device_id"
    private const val ANDROID_KEYSTORE = "AndroidKeyStore"
    private const val ALIAS = "kinloop_device_key"
    private const val CURVE = "secp256r1"
    private const val SIGNATURE_ALGORITHM = "SHA256withECDSA"
  }
}
