package com.kisanpassport.farmer.data.remote.models

import com.google.gson.annotations.SerializedName

data class FarmCreateRequest(
    @SerializedName("farm_name") val farmName: String,
    @SerializedName("crop_type") val cropType: String,
    @SerializedName("area") val area: Double,
    @SerializedName("measurement_unit") val measurementUnit: String = "Acres",
    @SerializedName("village") val village: String,
    @SerializedName("district") val district: String,
    @SerializedName("latitude") val latitude: Double?,
    @SerializedName("longitude") val longitude: Double?
)

data class FarmResponse(
    @SerializedName("id") val id: Int,
    @SerializedName("farmer_id") val farmerId: Int,
    @SerializedName("farm_name") val farmName: String,
    @SerializedName("crop_type") val cropType: String,
    @SerializedName("area") val area: Double,
    @SerializedName("measurement_unit") val measurementUnit: String,
    @SerializedName("village") val village: String,
    @SerializedName("district") val district: String,
    @SerializedName("latitude") val latitude: Double?,
    @SerializedName("longitude") val longitude: Double?
)
