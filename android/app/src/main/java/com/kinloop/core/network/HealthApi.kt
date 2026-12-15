package com.kinloop.core.network

import kotlinx.serialization.Serializable
import retrofit2.http.GET

@Serializable
data class HealthResponse(
    val status: String,
    val version: String? = null,
)

interface HealthApi {
    @GET("health")
    suspend fun health(): HealthResponse
}
