package com.kinloop.core.network

import com.kinloop.core.network.dto.DeviceCreateRequest
import com.kinloop.core.network.dto.DeviceListResponse
import com.kinloop.core.network.dto.DeviceResponse
import com.kinloop.core.network.dto.DeviceUpdateRequest
import retrofit2.http.Body
import retrofit2.http.DELETE
import retrofit2.http.GET
import retrofit2.http.Header
import retrofit2.http.PATCH
import retrofit2.http.POST
import retrofit2.http.Path

/** /api/v1/devices (M1 slice 2). Registration is idempotent per Idempotency-Key. */
interface DevicesApi {
  @POST("api/v1/devices")
  suspend fun register(
    @Header("Idempotency-Key") idempotencyKey: String,
    @Body body: DeviceCreateRequest,
  ): DeviceResponse

  @GET("api/v1/devices")
  suspend fun list(): DeviceListResponse

  @PATCH("api/v1/devices/{id}")
  suspend fun patch(
    @Path("id") id: String,
    @Body body: DeviceUpdateRequest,
  ): DeviceResponse

  @DELETE("api/v1/devices/{id}")
  suspend fun revoke(
    @Path("id") id: String,
  ): DeviceResponse
}
