package com.kinloop.core.network.dto

import kotlinx.serialization.SerialName
import kotlinx.serialization.Serializable

/** Bodies and shapes of /api/v1/auth. Field names mirror `docs/api/openapi.yaml`. */

@Serializable
data class SignupRequest(
  val email: String,
  val password: String,
  @SerialName("display_name") val displayName: String,
)

@Serializable
data class VerifyRequest(
  val email: String,
  val code: String,
)

@Serializable
data class LoginRequest(
  val email: String,
  val password: String,
  /** Links the issued refresh tokens to this device so revoking it revokes them. */
  @SerialName("device_id") val deviceId: String? = null,
)

@Serializable
data class RefreshRequest(
  @SerialName("refresh_token") val refreshToken: String,
)

@Serializable
data class LogoutRequest(
  @SerialName("refresh_token") val refreshToken: String,
)

/** `{"status": "pending_verification"}` / `{"status": "verified"}` etc. */
@Serializable
data class StatusResponse(
  val status: String,
)

/** `shared/contracts/auth-token-pair.schema.json`. */
@Serializable
data class TokenPair(
  @SerialName("access_token") val accessToken: String,
  @SerialName("refresh_token") val refreshToken: String,
  @SerialName("expires_in") val expiresIn: Int,
  @SerialName("token_type") val tokenType: String,
)
