package com.kisanpassport.farmer.data.local

import androidx.room.Entity
import androidx.room.PrimaryKey

@Entity(tableName = "farms")
data class FarmEntity(
    @PrimaryKey(autoGenerate = true)
    val localId: Long = 0,
    val remoteId: Int? = null,
    val farmName: String,
    val cropType: String,
    val area: Double,
    val measurementUnit: String = "Acres",
    val village: String,
    val district: String,
    val latitude: Double? = null,
    val longitude: Double? = null,
    val isSynced: Boolean = true
)
