package com.kisanpassport.farmer.data.repository

import android.content.Context
import androidx.work.*
import com.kisanpassport.farmer.data.local.HarvestDao
import com.kisanpassport.farmer.data.local.HarvestEntity
import com.kisanpassport.farmer.data.remote.RetrofitClient
import com.kisanpassport.farmer.data.sync.HarvestSyncWorker
import kotlinx.coroutines.flow.Flow
import java.text.SimpleDateFormat
import java.util.*

class HarvestRepository(
    private val context: Context,
    private val harvestDao: HarvestDao,
    private val authRepository: AuthRepository
) {
    val harvestsFlow: Flow<List<HarvestEntity>> = harvestDao.getAllHarvests()
    val pendingSyncCountFlow: Flow<Int> = harvestDao.getPendingSyncCount()

    suspend fun recordHarvestOffline(
        farmId: Int,
        farmName: String,
        cropName: String,
        variety: String?,
        quantity: Double,
        measurementUnit: String,
        harvestDate: String,
        latitude: Double?,
        longitude: Double?,
        notes: String?
    ): Long {
        val isoFormat = SimpleDateFormat("yyyy-MM-dd'T'HH:mm:ss'Z'", Locale.US).apply {
            timeZone = TimeZone.getTimeZone("UTC")
        }
        val nowIso = isoFormat.format(Date())

        val harvest = HarvestEntity(
            idempotencyKey = UUID.randomUUID().toString(),
            farmId = farmId,
            farmName = farmName,
            cropName = cropName,
            variety = variety,
            quantity = quantity,
            measurementUnit = measurementUnit,
            harvestDate = harvestDate,
            latitude = latitude,
            longitude = longitude,
            notes = notes,
            syncStatus = "PENDING_SYNC",
            serverStatus = "SUBMITTED",
            deviceTimestamp = nowIso
        )

        val id = harvestDao.insertHarvest(harvest)
        
        // Trigger background sync worker automatically
        triggerBackgroundSync()

        return id
    }

    fun triggerBackgroundSync() {
        val constraints = Constraints.Builder()
            .setRequiredNetworkType(NetworkType.CONNECTED)
            .build()

        val syncRequest = OneTimeWorkRequestBuilder<HarvestSyncWorker>()
            .setConstraints(constraints)
            .setBackoffCriteria(BackoffPolicy.EXPONENTIAL, 15, java.util.concurrent.TimeUnit.SECONDS)
            .build()

        WorkManager.getInstance(context).enqueueUniqueWork(
            "harvest_sync_work",
            ExistingWorkPolicy.REPLACE,
            syncRequest
        )
    }

    suspend fun refreshRemoteHarvests(): Result<Unit> {
        val token = authRepository.getToken() ?: return Result.failure(Exception("Not logged in"))
        return try {
            val resp = RetrofitClient.apiService.getHarvests("Bearer $token")
            if (resp.isSuccessful && resp.body() != null) {
                val list = resp.body()!!
                for (remote in list) {
                    harvestDao.updateRemoteStatusAndQr(
                        idempotencyKey = remote.idempotencyKey,
                        remoteId = remote.id,
                        code = remote.harvestId,
                        serverStatus = remote.status,
                        qualityGrade = remote.qualityGrade,
                        batchId = remote.batchId,
                        publicTraceToken = remote.publicTraceToken,
                        publicTraceUrl = remote.publicTraceUrl,
                        qrStatus = remote.qrStatus
                    )
                }
                Result.success(Unit)
            } else {
                Result.failure(Exception("Failed to fetch remote harvests"))
            }
        } catch (e: Exception) {
            Result.failure(e)
        }
    }
}
