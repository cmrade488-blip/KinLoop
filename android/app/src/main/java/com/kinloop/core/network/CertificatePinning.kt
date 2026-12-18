package com.kinloop.core.network

import okhttp3.CertificatePinner

/**
 * Builds the OkHttp [CertificatePinner] from configured pins.
 *
 * Pin format: comma-separated `host:sha256/<base64-of-sha256>` entries (one line
 * can hold several), configured via `cert.pins` in `local.properties`.
 *
 * - Debug build, no pins: returns null, pinning is skipped (local dev servers
 *   have no pin-able certificate).
 * - Release build, no pins: throws - release must fail closed and never connect
 *   unpinned.
 *
 * How to compute and rotate pins: `docs/security/certificate-pinning.md`.
 */
object CertificatePinning {
  fun build(
    pins: List<String>,
    isRelease: Boolean,
  ): CertificatePinner? {
    val cleaned = pins.map { it.trim() }.filter { it.isNotEmpty() }
    if (cleaned.isEmpty()) {
      check(!isRelease) {
        "Release build has no certificate pins configured; refusing to start unpinned."
      }
      return null
    }

    val builder = CertificatePinner.Builder()
    cleaned.forEach { pin ->
      val host = pin.substringBefore(':', missingDelimiterValue = "")
      require(host.isNotEmpty() && pin.contains(":sha256/")) {
        "Malformed certificate pin '$pin'; expected host:sha256/<base64>."
      }
      builder.add(host, pin.substringAfter(':'))
    }
    return builder.build()
  }
}
