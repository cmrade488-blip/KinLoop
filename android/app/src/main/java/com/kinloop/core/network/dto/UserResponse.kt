package com.kinloop.core.network.dto

import kotlinx.serialization.SerialName
import kotlinx.serialization.Serializable

/** Response of GET /api/v1/users/me. */

@Serializable
data class UserResponse(
  val id: String,
  val email: String,
  @SerialName("display_name") val displayName: String,
)
