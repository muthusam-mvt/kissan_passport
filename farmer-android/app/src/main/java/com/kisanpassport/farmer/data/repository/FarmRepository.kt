package com.kisanpassport.farmer.data.repository

import com.kisanpassport.farmer.data.local.FarmDao
import com.kisanpassport.farmer.data.local.FarmEntity
import com.kisanpassport.farmer.data.remote.RetrofitClient
import com.kisanpassport.farmer.data.remote.models.FarmCreateRequest
import kotlinx.coroutines.flow.Flow

class FarmRepository(
    private val farmDao: FarmDao,
    private val authRepository: AuthRepository
) {
    val farmsFlow: Flow<List<FarmEntity>> = farmDao.getAllFarms()

    suspend fun refreshFarms(): Result<Unit> {
        val token = authRepository.getToken() ?: return Result.failure(Exception("Not logged in"))
        return try {
            val response = RetrofitClient.apiService.getFarms("Bearer $token")
            if (response.isSuccessful && response.body() != null) {
                val remoteFarms = response.body()!!
                val entities = remoteFarms.map { rf ->
                    FarmEntity(
                        remoteId = rf.id,
                        farmName = rf.farmName,
                        cropType = rf.cropType,
                        area = rf.area,
                        measurementUnit = rf.measurementUnit,
                        village = rf.village,
                        district = rf.district,
                        latitude = rf.latitude,
                        longitude = rf.longitude,
                        isSynced = true
                    )
                }
                farmDao.clearFarms()
                farmDao.insertAll(entities)
                Result.success(Unit)
            } else {
                Result.failure(Exception("Failed to fetch farms"))
            }
        } catch (e: Exception) {
            // Offline - retain cached Room data
            Result.failure(e)
        }
    }

    suspend fun addFarm(
        farmName: String,
        cropType: String,
        area: Double,
        unit: String,
        village: String,
        district: String,
        lat: Double?,
        lng: Double?
    ): Result<Long> {
        // Save locally first
        val localEntity = FarmEntity(
            farmName = farmName,
            cropType = cropType,
            area = area,
            measurementUnit = unit,
            village = village,
            district = district,
            latitude = lat,
            longitude = lng,
            isSynced = false
        )
        val localId = farmDao.insertFarm(localEntity)

        // Try pushing to remote if online
        val token = authRepository.getToken()
        if (token != null) {
            try {
                val req = FarmCreateRequest(
                    farmName = farmName,
                    cropType = cropType,
                    area = area,
                    measurementUnit = unit,
                    village = village,
                    district = district,
                    latitude = lat,
                    longitude = lng
                )
                val resp = RetrofitClient.apiService.createFarm("Bearer $token", req)
                if (resp.isSuccessful && resp.body() != null) {
                    val created = resp.body()!!
                    farmDao.insertFarm(localEntity.copy(localId = localId, remoteId = created.id, isSynced = true))
                }
            } catch (ignored: Exception) {
                // Remains stored locally with isSynced = false
            }
        }
        return Result.success(localId)
    }
}
