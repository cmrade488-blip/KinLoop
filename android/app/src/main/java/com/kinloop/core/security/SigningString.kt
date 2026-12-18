package com.kinloop.core.security

import java.security.MessageDigest

/**
 * The exact string a device signs for every request.
 *
 * UTF-8, newline separated: METHOD / PATH_WITH_QUERY / X-Timestamp / X-Nonce /
 * SHA256_HEX(body) - byte for byte what the server re-computes. The contract and
 * fixed vectors live in `shared/contracts/signing-vectors.json`; the scheme is
 * specified in `docs/security/device-identity.md`.
 */
object SigningString {
  fun sha256Hex(bytes: ByteArray): String =
    MessageDigest.getInstance("SHA-256")
      .digest(bytes)
      .joinToString(separator = "") { byte -> "%02x".format(byte) }

  fun build(
    method: String,
    pathWithQuery: String,
    timestamp: String,
    nonce: String,
    body: ByteArray,
  ): String =
    listOf(
      method.uppercase(),
      pathWithQuery,
      timestamp,
      nonce,
      sha256Hex(body),
    ).joinToString(separator = "\n")
}
