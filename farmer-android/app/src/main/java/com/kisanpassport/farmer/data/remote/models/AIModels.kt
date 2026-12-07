package com.kisanpassport.farmer.data.remote.models

import com.google.gson.annotations.SerializedName

data class AIChatRequest(
    @SerializedName("message") val message: String,
    @SerializedName("language") val language: String = "en",
    @SerializedName("farm_id") val farmId: Int? = null,
    @SerializedName("farm_name") val farmName: String? = null
)

data class AIChatResponse(
    @SerializedName("type") val type: String, // "INFORMATION" or "HARVEST_DRAFT"
    @SerializedName("reply") val reply: String,
    @SerializedName("language") val language: String,
    @SerializedName("draft_harvest") val draftHarvest: AIDraftHarvest? = null,
    @SerializedName("ready_for_confirmation") val readyForConfirmation: Boolean = false,
    @SerializedName("missing_fields") val missingFields: List<String>? = emptyList()
)

data class AIDraftHarvest(
    @SerializedName("farm_id") val farmId: Int? = 1,
    @SerializedName("farm_name") val farmName: String? = "Primary Farm Plot",
    @SerializedName("crop_name") val cropName: String = "Soybean",
    @SerializedName("variety") val variety: String? = "JS-335",
    @SerializedName("quantity") val quantity: Double? = null,
    @SerializedName("measurement_unit") val measurementUnit: String = "Quintals",
    @SerializedName("harvest_date") val harvestDate: String? = null,
    @SerializedName("notes") val notes: String? = null
)

data class AIConfirmHarvestRequest(
    @SerializedName("farm_id") val farmId: Int,
    @SerializedName("crop_name") val cropName: String,
    @SerializedName("variety") val variety: String?,
    @SerializedName("quantity") val quantity: Double,
    @SerializedName("measurement_unit") val measurementUnit: String = "Quintals",
    @SerializedName("harvest_date") val harvestDate: String? = null,
    @SerializedName("notes") val notes: String? = null,
    @SerializedName("latitude") val latitude: Double? = null,
    @SerializedName("longitude") val longitude: Double? = null
)
