package com.kisanpassport.farmer

import android.app.Application
import androidx.work.ExistingPeriodicWorkPolicy
import androidx.work.PeriodicWorkRequestBuilder
import androidx.work.WorkManager
import com.kisanpassport.farmer.data.local.AppDatabase
import com.kisanpassport.farmer.data.repository.AuthRepository
import com.kisanpassport.farmer.data.repository.FarmRepository
import com.kisanpassport.farmer.data.repository.HarvestRepository
import com.kisanpassport.farmer.data.sync.HarvestSyncWorker
import java.util.concurrent.TimeUnit

class KisanApplication : Application() {
    val database by lazy { AppDatabase.getDatabase(this) }
    val authRepository by lazy { AuthRepository(this) }
    val farmRepository by lazy { FarmRepository(database.farmDao(), authRepository) }
    val harvestRepository by lazy { HarvestRepository(this, database.harvestDao(), authRepository) }

    override fun onCreate() {
        super.onCreate()
        
        // Setup periodic background sync every 15 minutes when online
        val periodicSyncRequest = PeriodicWorkRequestBuilder<HarvestSyncWorker>(15, TimeUnit.MINUTES)
            .build()
        WorkManager.getInstance(this).enqueueUniquePeriodicWork(
            "kisan_periodic_sync",
            ExistingPeriodicWorkPolicy.KEEP,
            periodicSyncRequest
        )
    }
}
