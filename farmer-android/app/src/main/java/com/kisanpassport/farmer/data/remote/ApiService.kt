package com.kisanpassport.farmer.data.remote

import com.kisanpassport.farmer.data.remote.models.*
import retrofit2.Response
import retrofit2.http.*

interface ApiService {
    @POST("api/v1/auth/login")
    suspend fun login(@Body request: LoginRequest): Response<TokenResponse>

    @POST("api/v1/auth/register/farmer")
    suspend fun registerFarmer(@Body request: FarmerRegisterRequest): Response<TokenResponse>

    @GET("api/v1/auth/me")
    suspend fun getProfile(@Header("Authorization") token: String): Response<UserProfileResponse>

    @GET("api/v1/farmers/dashboard")
    suspend fun getDashboardStats(@Header("Authorization") token: String): Response<FarmerDashboardStats>

    @GET("api/v1/farms")
    suspend fun getFarms(@Header("Authorization") token: String): Response<List<FarmResponse>>

    @POST("api/v1/farms")
    suspend fun createFarm(
        @Header("Authorization") token: String,
        @Body farm: FarmCreateRequest
    ): Response<FarmResponse>

    @GET("api/v1/harvests")
    suspend fun getHarvests(@Header("Authorization") token: String): Response<List<HarvestResponse>>

    @POST("api/v1/harvests/sync")
    suspend fun syncHarvests(
        @Header("Authorization") token: String,
        @Body request: HarvestSyncRequest
    ): Response<HarvestSyncResponse>

    @GET("api/v1/payments")
    suspend fun getPayments(@Header("Authorization") token: String): Response<List<PaymentItemResponse>>

    @POST("api/v1/ai/chat")
    suspend fun aiChat(
        @Header("Authorization") token: String?,
        @Body request: AIChatRequest
    ): Response<AIChatResponse>

    @POST("api/v1/ai/confirm-harvest")
    suspend fun aiConfirmHarvest(
        @Header("Authorization") token: String,
        @Body request: AIConfirmHarvestRequest
    ): Response<HarvestResponse>
}
