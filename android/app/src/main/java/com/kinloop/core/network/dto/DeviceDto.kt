package com.kinloop.core.network.dto

import kotlinx.serialization.SerialName
import kotlinx.serialization.Serializable

/** Bodies and shapes of /api/v1/devices (M1 slice 2). */

@Serializable
data class DeviceCreateRequest(
  @SerialName("device_id") val deviceId: String,
  val name: String,
  @SerialName("public_key") val publicKey: String,
  val platform: String,
  @SerialName("app_version") val appVersion: String,
  @SerialName("fcm_token") val fcmToken: String? = null,
)

/** PATCH body: only the fields actually sent are encoded (server ignores the rest). */
@Serializable
data class DeviceUpdateRequest(
  val name: String? = null,
  @SerialName("fcm_token") val fcmToken: String? = null,
  @SerialName("app_version") val appVersion: String? = null,
)

@Serializable
data class DeviceResponse(
  val id: String,
  val name: String,
  @SerialName("public_key") val publicKey: String,
  val platform: String,
  @SerialName("app_version") val appVersion: String,
  @SerialName("fcm_token") val fcmToken: String? = null,
  @SerialName("last_seen_at") val lastSeenAt: String? = null,
  @SerialName("revoked_at") val revokedAt: String? = null,
  @SerialName("created_at") val createdAt: String,
)

@Serializable
data class DeviceListResponse(
  val devices: List<DeviceResponse>,
)
