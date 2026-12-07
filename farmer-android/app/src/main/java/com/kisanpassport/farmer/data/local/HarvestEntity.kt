package com.kisanpassport.farmer.data.local

import androidx.room.Entity
import androidx.room.PrimaryKey
import java.util.UUID

@Entity(tableName = "harvests")
data class HarvestEntity(
    @PrimaryKey(autoGenerate = true)
    val localId: Long = 0,
    val idempotencyKey: String = UUID.randomUUID().toString(),
    val remoteId: Int? = null,
    val harvestIdCode: String? = null, // e.g. KP-HRV-2026-0001
    val farmId: Int,
    val farmName: String,
    val cropName: String,
    val variety: String? = null,
    val quantity: Double,
    val measurementUnit: String = "Quintals",
    val harvestDate: String, // ISO timestamp
    val latitude: Double? = null,
    val longitude: Double? = null,
    val photoUrlsJson: String = "[]",
    val notes: String? = null,
    val syncStatus: String = "PENDING_SYNC", // PENDING_SYNC, SYNCED, SYNC_FAILED
    val serverStatus: String = "SUBMITTED", // SUBMITTED, UNDER_REVIEW, VERIFIED, REJECTED
    val qualityGrade: String? = null,
    val deviceTimestamp: String,
    val syncErrorMessage: String? = null,
    val batchId: String? = null,
    val publicTraceToken: String? = null,
    val publicTraceUrl: String? = null,
    val qrStatus: String? = null
)
