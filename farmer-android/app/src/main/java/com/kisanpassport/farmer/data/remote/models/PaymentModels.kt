package com.kisanpassport.farmer.data.remote.models

import com.google.gson.annotations.SerializedName

data class FarmerDashboardStats(
    @SerializedName("total_farms") val totalFarms: Int,
    @SerializedName("total_harvest_quantity") val totalHarvestQuantity: Double,
    @SerializedName("measurement_unit") val measurementUnit: String,
    @SerializedName("pending_verification_count") val pendingVerificationCount: Int,
    @SerializedName("verified_harvest_count") val verifiedHarvestCount: Int,
    @SerializedName("recent_payments_total") val recentPaymentsTotal: Double
)

data class PaymentItemResponse(
    @SerializedName("id") val id: Int,
    @SerializedName("payment_id") val paymentId: String,
    @SerializedName("order_id") val orderId: Int,
    @SerializedName("order_code") val orderCode: String?,
    @SerializedName("beneficiary_name") val beneficiaryName: String,
    @SerializedName("amount") val amount: Double,
    @SerializedName("payment_reference") val paymentReference: String?,
    @SerializedName("payment_method") val paymentMethod: String,
    @SerializedName("status") val status: String,
    @SerializedName("payment_date") val paymentDate: String,
    @SerializedName("is_manual_record") val isManualRecord: Boolean,
    @SerializedName("remarks") val remarks: String?
)
