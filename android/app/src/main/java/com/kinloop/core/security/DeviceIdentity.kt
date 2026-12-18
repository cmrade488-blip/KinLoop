package com.kinloop.core.security

/**
 * The device's identity: a UUID generated once and an ECDSA P-256 key pair whose
 * private half never leaves the Android Keystore.
 */
interface DeviceIdentity {
  /** App-generated UUID; stable for as long as the app's data exists. */
  val deviceId: String

  /** The public key as base64 of the DER SubjectPublicKeyInfo (what the server stores). */
  fun publicKeyBase64(): String

  /** Signs [message] with the Keystore key; returns base64 of the DER ECDSA P-256 signature. */
  fun sign(message: ByteArray): String
}
