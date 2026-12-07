package com.kisanpassport.farmer.data.remote.models

import com.google.gson.annotations.SerializedName

data class HarvestSyncItem(
    @SerializedName("idempotency_key") val idempotencyKey: String,
    @SerializedName("farm_id") val farmId: Int,
    @SerializedName("crop_name") val cropName: String,
    @SerializedName("variety") val variety: String?,
    @SerializedName("quantity") val quantity: Double,
    @SerializedName("measurement_unit") val measurementUnit: String,
    @SerializedName("harvest_date") val harvestDate: String,
    @SerializedName("latitude") val latitude: Double?,
    @SerializedName("longitude") val longitude: Double?,
    @SerializedName("photos") val photos: List<String> = emptyList(),
    @SerializedName("notes") val notes: String?,
    @SerializedName("device_timestamp") val deviceTimestamp: String
)

data class HarvestSyncRequest(
    @SerializedName("items") val items: List<HarvestSyncItem>
)

data class HarvestSyncResponse(
    @SerializedName("synced_count") val syncedCount: Int,
    @SerializedName("failed_count") val failedCount: Int,
    @SerializedName("acknowledged_keys") val acknowledgedKeys: List<String>
)

data class HarvestResponse(
    @SerializedName("id") val id: Int,
    @SerializedName("harvest_id") val harvestId: String,
    @SerializedName("farmer_id") val farmerId: Int,
    @SerializedName("farm_id") val farmId: Int,
    @SerializedName("farm_name") val farmName: String?,
    @SerializedName("crop_name") val cropName: String,
    @SerializedName("variety") val variety: String?,
    @SerializedName("quantity") val quantity: Double,
    @SerializedName("measurement_unit") val measurementUnit: String,
    @SerializedName("harvest_date") val harvestDate: String,
    @SerializedName("status") val status: String,
    @SerializedName("quality_grade") val qualityGrade: String?,
    @SerializedName("verification_remarks") val verificationRemarks: String?,
    @SerializedName("idempotency_key") val idempotencyKey: String,
    @SerializedName("batch_id") val batchId: String? = null,
    @SerializedName("public_trace_token") val publicTraceToken: String? = null,
    @SerializedName("public_trace_url") val publicTraceUrl: String? = null,
    @SerializedName("qr_status") val qrStatus: String? = null
)
