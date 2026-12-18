package com.kinloop.core.network

import org.junit.Assert.assertNotNull
import org.junit.Assert.assertNull
import org.junit.Assert.assertThrows
import org.junit.Test
import java.util.Base64

class CertificatePinningTest {
  // A syntactically valid pin: base64 of exactly 32 bytes (a SHA-256 digest).
  private val sha256Pin = Base64.getEncoder().encodeToString(ByteArray(32) { 1 })

  @Test
  fun debugWithoutPinsSkipsPinning() {
    assertNull(CertificatePinning.build(emptyList(), isRelease = false))
    assertNull(CertificatePinning.build(listOf("", "  "), isRelease = false))
  }

  @Test
  fun releaseWithoutPinsFailsClosed() {
    assertThrows(IllegalStateException::class.java) {
      CertificatePinning.build(emptyList(), isRelease = true)
    }
    assertThrows(IllegalStateException::class.java) {
      CertificatePinning.build(listOf("", " "), isRelease = true)
    }
  }

  @Test
  fun validPinsBuildAPinner() {
    val pinner =
      CertificatePinning.build(
        listOf("example.com:sha256/$sha256Pin", "api.example.com:sha256/$sha256Pin"),
        isRelease = true,
      )
    assertNotNull(pinner)
  }

  @Test
  fun entryWithoutAHostIsRejected() {
    assertThrows(IllegalArgumentException::class.java) {
      CertificatePinning.build(listOf(sha256Pin), isRelease = false)
    }
  }

  @Test
  fun nonSha256PinIsRejected() {
    assertThrows(IllegalArgumentException::class.java) {
      CertificatePinning.build(listOf("example.com:sha1/abcdef"), isRelease = false)
    }
  }

  @Test
  fun releaseWithPinsBuildsAPinner() {
    assertNotNull(CertificatePinning.build(listOf("example.com:sha256/$sha256Pin"), isRelease = true))
  }
}
