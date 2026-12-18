package com.kinloop.core.security

import android.content.Context
import androidx.test.core.app.ApplicationProvider
import androidx.test.ext.junit.runners.AndroidJUnit4
import org.junit.Assert.assertEquals
import org.junit.Assert.assertTrue
import org.junit.Test
import org.junit.runner.RunWith
import java.security.KeyFactory
import java.security.Signature
import java.security.spec.X509EncodedKeySpec
import java.util.Base64
import java.util.UUID

/**
 * Keystore-backed identity: needs a real device/emulator (the Keystore does not
 * exist on the JVM). Not run by CI in this slice - see the PR notes.
 */
@RunWith(AndroidJUnit4::class)
class KeystoreDeviceIdentityTest {
  private val context: Context = ApplicationProvider.getApplicationContext()

  @Test
  fun deviceIdIsGeneratedOnceAndStaysStable() {
    val first = KeystoreDeviceIdentity(context).deviceId
    val second = KeystoreDeviceIdentity(context).deviceId

    assertEquals(first, second)
    // Must be a valid app-supplied UUID (the server stores it as the primary key).
    assertEquals(first, UUID.fromString(first).toString())
  }

  @Test
  fun signaturesVerifyWithTheStoredPublicKey() {
    val identity = KeystoreDeviceIdentity(context)
    val message =
      "PATCH\n/api/v1/devices/3f1d2a4c\n1766012345\nbm9uY2U\n535bc6002e4d67d0".toByteArray(
        Charsets.UTF_8,
      )

    val signature = Base64.getDecoder().decode(identity.sign(message))
    val publicKey =
      KeyFactory.getInstance("EC")
        .generatePublic(X509EncodedKeySpec(Base64.getDecoder().decode(identity.publicKeyBase64())))
    val verifier = Signature.getInstance("SHA256withECDSA")
    verifier.initVerify(publicKey)
    verifier.update(message)

    assertTrue(verifier.verify(signature))
  }

  @Test
  fun publicKeyIsADerSubjectPublicKeyInfo() {
    val identity = KeystoreDeviceIdentity(context)
    val decoded = Base64.getDecoder().decode(identity.publicKeyBase64())
    // X.509 SubjectPublicKeyInfo starts with a DER sequence header.
    assertTrue(decoded.isNotEmpty() && decoded[0] == 0x30.toByte())
    val publicKey =
      KeyFactory.getInstance("EC").generatePublic(X509EncodedKeySpec(decoded))
    assertEquals("EC", publicKey.algorithm)
  }

  @Test
  fun differentMessagesProduceDifferentSignatures() {
    val identity = KeystoreDeviceIdentity(context)
    val other = identity.sign("message-a".toByteArray())
    val one = identity.sign("message-b".toByteArray())
    // ECDSA is randomized (fresh nonce per signature), so equal output would be a bug.
    assertTrue(other != one)
  }
}
