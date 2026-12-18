package com.kinloop.core.network

import com.kinloop.core.network.dto.LoginRequest
import com.kinloop.core.network.dto.LogoutRequest
import com.kinloop.core.network.dto.SignupRequest
import com.kinloop.core.network.dto.StatusResponse
import com.kinloop.core.network.dto.TokenPair
import com.kinloop.core.network.dto.VerifyRequest
import retrofit2.http.Body
import retrofit2.http.POST

/** /api/v1/auth (M1 slice 1). Refresh is deliberately not here - see [RefreshApi]. */
interface AuthApi {
  @POST("api/v1/auth/signup")
  suspend fun signup(
    @Body body: SignupRequest,
  ): StatusResponse

  @POST("api/v1/auth/verify")
  suspend fun verify(
    @Body body: VerifyRequest,
  ): StatusResponse

  @POST("api/v1/auth/login")
  suspend fun login(
    @Body body: LoginRequest,
  ): TokenPair

  @POST("api/v1/auth/logout")
  suspend fun logout(
    @Body body: LogoutRequest,
  ): StatusResponse
}
