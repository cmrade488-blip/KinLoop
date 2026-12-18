package com.kinloop.core.network

import com.kinloop.core.network.dto.UserResponse
import retrofit2.http.GET

/** /api/v1/users (M1 slice 1). */
interface UsersApi {
  @GET("api/v1/users/me")
  suspend fun me(): UserResponse
}
