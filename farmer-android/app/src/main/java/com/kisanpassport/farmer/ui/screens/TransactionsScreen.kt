package com.kisanpassport.farmer.ui.screens

import androidx.compose.foundation.background
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.verticalScroll
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.AccountBalance
import androidx.compose.material.icons.filled.CheckCircle
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.res.stringResource
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import com.kisanpassport.farmer.R
import com.kisanpassport.farmer.data.remote.RetrofitClient
import com.kisanpassport.farmer.data.remote.models.PaymentItemResponse
import com.kisanpassport.farmer.data.repository.AuthRepository
import com.kisanpassport.farmer.ui.theme.*
import kotlinx.coroutines.launch

@OptIn(ExperimentalMaterial3Api::class)
@Composable
fun TransactionsScreen(authRepository: AuthRepository) {
    var payments by remember { mutableStateOf<List<PaymentItemResponse>>(emptyList()) }
    var isLoading by remember { mutableStateOf(true) }
    val scope = rememberCoroutineScope()

    LaunchedEffect(Unit) {
        scope.launch {
            val token = authRepository.getToken()
            if (token != null) {
                try {
                    val resp = RetrofitClient.apiService.getPayments("Bearer $token")
                    if (resp.isSuccessful && resp.body() != null) {
                        payments = resp.body()!!
                    }
                } catch (ignored: Exception) {}
            }
            isLoading = false
        }
    }

    Scaffold(
        topBar = {
            TopAppBar(
                title = { Text(stringResource(R.string.transactions_title), fontWeight = FontWeight.Bold, fontSize = 18.sp, color = SurfaceWhite) },
                colors = TopAppBarDefaults.topAppBarColors(containerColor = GreenPrimary)
            )
        }
    ) { paddingValues ->
        if (isLoading) {
            Box(modifier = Modifier.fillMaxSize().padding(paddingValues), contentAlignment = Alignment.Center) {
                CircularProgressIndicator(color = GreenPrimary)
            }
        } else if (payments.isEmpty()) {
            Box(
                modifier = Modifier.fillMaxSize().padding(paddingValues).background(NeutralLight),
                contentAlignment = Alignment.Center
            ) {
                Column(horizontalAlignment = Alignment.CenterHorizontally) {
                    Icon(Icons.Default.AccountBalance, contentDescription = null, tint = NeutralMedium, modifier = Modifier.size(56.dp))
                    Spacer(modifier = Modifier.height(12.dp))
                    Text(stringResource(R.string.transactions_empty), fontWeight = FontWeight.Bold, color = NeutralDark)
                }
            }
        } else {
            LazyColumn(
                modifier = Modifier
                    .fillMaxSize()
                    .padding(paddingValues)
                    .background(NeutralLight)
                    .padding(16.dp),
                verticalArrangement = Arrangement.spacedBy(12.dp)
            ) {
                items(payments) { p ->
                    PaymentCard(payment = p)
                }
            }
        }
    }
}

@Composable
fun PaymentCard(payment: PaymentItemResponse) {
    Card(
        modifier = Modifier.fillMaxWidth(),
        shape = RoundedCornerShape(12.dp),
        colors = CardDefaults.cardColors(containerColor = SurfaceWhite),
        elevation = CardDefaults.cardElevation(defaultElevation = 2.dp)
    ) {
        Column(modifier = Modifier.padding(16.dp)) {
            Row(
                modifier = Modifier.fillMaxWidth(),
                horizontalArrangement = Arrangement.SpaceBetween,
                verticalAlignment = Alignment.CenterVertically
            ) {
                Text(payment.paymentId, fontWeight = FontWeight.Bold, fontSize = 14.sp, color = GreenDark)
                Surface(
                    color = Color(0xFFD4EDDA),
                    shape = RoundedCornerShape(12.dp)
                ) {
                    Row(
                        modifier = Modifier.padding(horizontal = 8.dp, vertical = 3.dp),
                        verticalAlignment = Alignment.CenterVertically
                    ) {
                        Icon(Icons.Default.CheckCircle, contentDescription = null, tint = Color(0xFF155724), modifier = Modifier.size(12.dp))
                        Spacer(modifier = Modifier.width(4.dp))
                        Text(payment.status, color = Color(0xFF155724), fontSize = 11.sp, fontWeight = FontWeight.Medium)
                    }
                }
            }


            Spacer(modifier = Modifier.height(8.dp))

            Text(
                text = "₹ ${"%,.2f".format(payment.amount)}",
                fontSize = 22.sp,
                fontWeight = FontWeight.Bold,
                color = GreenPrimary
            )

            Spacer(modifier = Modifier.height(4.dp))

            Text(stringResource(R.string.transactions_method, payment.paymentMethod), fontSize = 13.sp, color = NeutralDark)
            if (!payment.paymentReference.isNullOrBlank()) {
                Text(stringResource(R.string.transactions_ref, payment.paymentReference), fontSize = 12.sp, color = NeutralMedium)
            }
            if (!payment.remarks.isNullOrBlank()) {
                Text(payment.remarks, fontSize = 12.sp, color = NeutralMedium)
            }
        }
    }
}
