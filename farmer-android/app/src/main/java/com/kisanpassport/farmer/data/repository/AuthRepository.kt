package com.kisanpassport.farmer.data.repository

import android.content.Context
import android.content.SharedPreferences
import com.kisanpassport.farmer.data.remote.RetrofitClient
import com.kisanpassport.farmer.data.remote.models.FarmerRegisterRequest
import com.kisanpassport.farmer.data.remote.models.LoginRequest
import com.kisanpassport.farmer.data.remote.models.TokenResponse
import com.kisanpassport.farmer.data.remote.models.UserProfileResponse

class AuthRepository(private val context: Context) {
    private val prefs: SharedPreferences = context.getSharedPreferences("kisan_prefs", Context.MODE_PRIVATE)

    fun getToken(): String? = prefs.getString("jwt_token", null)

    fun getFarmerId(): String? = prefs.getString("farmer_id", null)

    fun getFarmerName(): String? = prefs.getString("farmer_name", null)

    fun saveSession(token: String, farmerId: String?, fullName: String) {
        prefs.edit()
            .putString("jwt_token", token)
            .putString("farmer_id", farmerId)
            .putString("farmer_name", fullName)
            .apply()
    }

    fun clearSession() {
        // Preserve preferred language ("selected_language") across logouts
        prefs.edit()
            .remove("jwt_token")
            .remove("farmer_id")
            .remove("farmer_name")
            .apply()
    }

    suspend fun login(phone: String, password: String): Result<TokenResponse> {
        return try {
            val response = RetrofitClient.apiService.login(LoginRequest(phone, password))
            if (response.isSuccessful && response.body() != null) {
                val tokenResp = response.body()!!
                saveSession(tokenResp.accessToken, tokenResp.farmerId, tokenResp.fullName)
                Result.success(tokenResp)
            } else {
                Result.failure(Exception(response.errorBody()?.string() ?: "Login failed"))
            }
        } catch (e: Exception) {
            Result.failure(e)
        }
    }

    suspend fun registerFarmer(request: FarmerRegisterRequest): Result<TokenResponse> {
        return try {
            val response = RetrofitClient.apiService.registerFarmer(request)
            if (response.isSuccessful && response.body() != null) {
                val tokenResp = response.body()!!
                saveSession(tokenResp.accessToken, tokenResp.farmerId, tokenResp.fullName)
                Result.success(tokenResp)
            } else {
                Result.failure(Exception(response.errorBody()?.string() ?: "Registration failed"))
            }
        } catch (e: Exception) {
            Result.failure(e)
        }
    }

    suspend fun getProfile(): Result<UserProfileResponse> {
        val token = getToken() ?: return Result.failure(Exception("Not logged in"))
        return try {
            val response = RetrofitClient.apiService.getProfile("Bearer $token")
            if (response.isSuccessful && response.body() != null) {
                Result.success(response.body()!!)
            } else {
                Result.failure(Exception("Failed to load profile"))
            }
        } catch (e: Exception) {
            Result.failure(e)
        }
    }
}
