package com.kisanpassport.farmer.data.sync

import android.content.Context
import androidx.work.CoroutineWorker
import androidx.work.WorkerParameters
import com.kisanpassport.farmer.data.local.AppDatabase
import com.kisanpassport.farmer.data.remote.RetrofitClient
import com.kisanpassport.farmer.data.remote.models.HarvestSyncItem
import com.kisanpassport.farmer.data.remote.models.HarvestSyncRequest
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.withContext

class HarvestSyncWorker(
    appContext: Context,
    workerParams: WorkerParameters
) : CoroutineWorker(appContext, workerParams) {

    override suspend fun doWork(): Result = withContext(Dispatchers.IO) {
        val database = AppDatabase.getDatabase(applicationContext)
        val harvestDao = database.harvestDao()

        // Get stored auth token from SharedPreferences
        val prefs = applicationContext.getSharedPreferences("kisan_prefs", Context.MODE_PRIVATE)
        val token = prefs.getString("jwt_token", null)

        if (token.isNullOrBlank()) {
            return@withContext Result.failure()
        }

        val pending = harvestDao.getPendingSyncHarvests()
        if (pending.isEmpty()) {
            return@withContext Result.success()
        }

        try {
            val syncItems = pending.map { h ->
                HarvestSyncItem(
                    idempotencyKey = h.idempotencyKey,
                    farmId = h.farmId,
                    cropName = h.cropName,
                    variety = h.variety,
                    quantity = h.quantity,
                    measurementUnit = h.measurementUnit,
                    harvestDate = h.harvestDate,
                    latitude = h.latitude,
                    longitude = h.longitude,
                    notes = h.notes,
                    deviceTimestamp = h.deviceTimestamp
                )
            }

            val request = HarvestSyncRequest(items = syncItems)
            val response = RetrofitClient.apiService.syncHarvests("Bearer $token", request)

            if (response.isSuccessful && response.body() != null) {
                val syncResult = response.body()!!
                // Mark acknowledged keys as SYNCED
                for (key in syncResult.acknowledgedKeys) {
                    harvestDao.markHarvestSynced(
                        idempotencyKey = key,
                        remoteId = null,
                        code = null
                    )
                }
                Result.success()
            } else {
                // If temporary server error, retry later
                Result.retry()
            }
        } catch (e: Exception) {
            // Preserve local data, schedule retry
            for (item in pending) {
                harvestDao.markHarvestFailed(item.idempotencyKey, e.localizedMessage ?: "Sync error")
            }
            Result.retry()
        }
    }
}
