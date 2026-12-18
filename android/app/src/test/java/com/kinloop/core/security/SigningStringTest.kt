package com.kinloop.core.security

import kotlinx.serialization.Serializable
import kotlinx.serialization.json.Json
import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertTrue
import org.junit.Test
import java.io.File
import java.security.KeyFactory
import java.security.Signature
import java.security.spec.X509EncodedKeySpec
import java.util.Base64

/**
 * `shared/contracts/signing-vectors.json` is the cross-platform contract: the
 * server has a test proving the same file, so both ends must agree byte for byte.
 */
class SigningStringTest {
  private val vectors = loadVectors()

  @Test
  fun canonicalStringMatchesTheContract() {
    assertTrue(vectors.vectors.isNotEmpty())
    vectors.vectors.forEach { vector ->
      val built =
        SigningString.build(
          method = vector.method,
          pathWithQuery = vector.pathWithQuery,
          timestamp = vector.timestamp,
          nonce = vector.nonce,
          body = vector.body.toByteArray(Charsets.UTF_8),
        )
      assertEquals(vector.name, vector.canonicalString, built)
    }
  }

  @Test
  fun bodyHashMatchesTheContract() {
    vectors.vectors.forEach { vector ->
      val hash = SigningString.sha256Hex(vector.body.toByteArray(Charsets.UTF_8))
      assertEquals(vector.name, vector.bodySha256, hash)
      assertTrue(vector.name, vector.canonicalString.contains(hash))
    }
  }

  @Test
  fun methodIsUppercasedLikeTheServer() {
    val vector = vectors.vectors.first()
    val built =
      SigningString.build(
        method = vector.method.lowercase(),
        pathWithQuery = vector.pathWithQuery,
        timestamp = vector.timestamp,
        nonce = vector.nonce,
        body = vector.body.toByteArray(Charsets.UTF_8),
      )
    assertEquals(vector.canonicalString, built)
  }

  @Test
  fun vectorSignaturesVerifyWithTheContractKey() {
    val publicKey =
      KeyFactory.getInstance("EC")
        .generatePublic(X509EncodedKeySpec(Base64.getDecoder().decode(vectors.publicKeyBase64)))
    vectors.vectors.forEach { vector ->
      val verifier = Signature.getInstance("SHA256withECDSA")
      verifier.initVerify(publicKey)
      verifier.update(vector.canonicalString.toByteArray(Charsets.UTF_8))
      assertTrue(
        vector.name,
        verifier.verify(Base64.getDecoder().decode(vector.signatureBase64)),
      )
    }
  }

  @Test
  fun tamperedMessageDoesNotVerify() {
    val vector = vectors.vectors.first()
    val publicKey =
      KeyFactory.getInstance("EC")
        .generatePublic(X509EncodedKeySpec(Base64.getDecoder().decode(vectors.publicKeyBase64)))
    val verifier = Signature.getInstance("SHA256withECDSA")
    verifier.initVerify(publicKey)
    verifier.update((vector.canonicalString + "tampered").toByteArray(Charsets.UTF_8))
    assertFalse(verifier.verify(Base64.getDecoder().decode(vector.signatureBase64)))
  }

  companion object {
    private val json = Json { ignoreUnknownKeys = true }

    /** Walks up from the test's working dir (android/app) to the repo root. */
    fun loadVectors(): SigningVectors {
      var dir: File? = File(System.getProperty("user.dir") ?: ".")
      while (dir != null) {
        val candidate = File(dir, "shared/contracts/signing-vectors.json")
        if (candidate.isFile) {
          return json.decodeFromString(SigningVectors.serializer(), candidate.readText())
        }
        dir = dir.parentFile
      }
      error("shared/contracts/signing-vectors.json not found above ${System.getProperty("user.dir")}")
    }
  }
}

@Serializable
data class SigningVectors(
  val publicKeyBase64: String,
  val vectors: List<SigningVector>,
)

@Serializable
data class SigningVector(
  val name: String,
  val method: String,
  val pathWithQuery: String,
  val timestamp: String,
  val nonce: String,
  val body: String,
  val bodySha256: String,
  val canonicalString: String,
  val signatureBase64: String,
)
