package com.kisanpassport.farmer.data.remote.models

import com.google.gson.annotations.SerializedName

data class LoginRequest(
    @SerializedName("phone_number") val phoneNumber: String,
    @SerializedName("password") val password: String
)

data class FarmerRegisterRequest(
    @SerializedName("phone_number") val phoneNumber: String,
    @SerializedName("password") val password: String,
    @SerializedName("full_name") val fullName: String,
    @SerializedName("village") val village: String,
    @SerializedName("district") val district: String,
    @SerializedName("state") val state: String = "Maharashtra",
    @SerializedName("preferred_language") val preferredLanguage: String = "mr",
    @SerializedName("organization_id") val organizationId: Int? = 1
)

data class TokenResponse(
    @SerializedName("access_token") val accessToken: String,
    @SerializedName("token_type") val tokenType: String,
    @SerializedName("role") val role: String,
    @SerializedName("user_id") val userId: Int,
    @SerializedName("full_name") val fullName: String,
    @SerializedName("organization_id") val organizationId: Int?,
    @SerializedName("farmer_id") val farmerId: String?
)

data class UserProfileResponse(
    @SerializedName("id") val id: Int,
    @SerializedName("phone_number") val phoneNumber: String,
    @SerializedName("full_name") val fullName: String,
    @SerializedName("role") val role: String,
    @SerializedName("organization_name") val organizationName: String?,
    @SerializedName("farmer_profile") val farmerProfile: FarmerProfileData?
)

data class FarmerProfileData(
    @SerializedName("farmer_id") val farmerId: String,
    @SerializedName("village") val village: String,
    @SerializedName("district") val district: String,
    @SerializedName("state") val state: String,
    @SerializedName("preferred_language") val preferredLanguage: String
)
