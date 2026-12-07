package com.kisanpassport.farmer.data.local

import androidx.room.*
import kotlinx.coroutines.flow.Flow

@Dao
interface HarvestDao {
    @Query("SELECT * FROM harvests ORDER BY localId DESC")
    fun getAllHarvests(): Flow<List<HarvestEntity>>

    @Query("SELECT * FROM harvests WHERE syncStatus = 'PENDING_SYNC'")
    suspend fun getPendingSyncHarvests(): List<HarvestEntity>

    @Query("SELECT COUNT(*) FROM harvests WHERE syncStatus = 'PENDING_SYNC'")
    fun getPendingSyncCount(): Flow<Int>

    @Insert(onConflict = OnConflictStrategy.REPLACE)
    suspend fun insertHarvest(harvest: HarvestEntity): Long

    @Query("UPDATE harvests SET syncStatus = 'SYNCED', remoteId = :remoteId, harvestIdCode = :code, syncErrorMessage = null WHERE idempotencyKey = :idempotencyKey")
    suspend fun markHarvestSynced(idempotencyKey: String, remoteId: Int?, code: String?)

    @Query("UPDATE harvests SET syncStatus = 'SYNCED', remoteId = :remoteId, harvestIdCode = :code, serverStatus = :serverStatus, qualityGrade = :qualityGrade, batchId = :batchId, publicTraceToken = :publicTraceToken, publicTraceUrl = :publicTraceUrl, qrStatus = :qrStatus, syncErrorMessage = null WHERE idempotencyKey = :idempotencyKey")
    suspend fun updateRemoteStatusAndQr(
        idempotencyKey: String,
        remoteId: Int?,
        code: String?,
        serverStatus: String,
        qualityGrade: String?,
        batchId: String?,
        publicTraceToken: String?,
        publicTraceUrl: String?,
        qrStatus: String?
    )

    @Query("UPDATE harvests SET syncStatus = 'SYNC_FAILED', syncErrorMessage = :errorMessage WHERE idempotencyKey = :idempotencyKey")
    suspend fun markHarvestFailed(idempotencyKey: String, errorMessage: String)

    @Query("DELETE FROM harvests")
    suspend fun clearHarvests()
}
