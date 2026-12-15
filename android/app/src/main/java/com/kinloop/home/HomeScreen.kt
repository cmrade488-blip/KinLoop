package com.kinloop.home

import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.padding
import androidx.compose.material3.Button
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Surface
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.unit.dp
import androidx.hilt.navigation.compose.hiltViewModel
import androidx.lifecycle.compose.collectAsStateWithLifecycle

@Composable
fun HomeScreen(vm: HomeViewModel = hiltViewModel()) {
    val status by vm.status.collectAsStateWithLifecycle()
    Surface(modifier = Modifier.fillMaxSize()) {
        Column(
            modifier = Modifier.fillMaxSize().padding(24.dp),
            verticalArrangement = Arrangement.spacedBy(12.dp, Alignment.CenterVertically),
            horizontalAlignment = Alignment.CenterHorizontally,
        ) {
            Text("KinLoop", style = MaterialTheme.typography.displaySmall)
            Text("Your people, in the loop.", style = MaterialTheme.typography.bodyLarge)
            Text(
                text =
                    when (val s = status) {
                        ServerStatus.Checking -> "Checking server..."
                        is ServerStatus.Online -> "Server online (v${s.version ?: "?"})"
                        is ServerStatus.Offline -> "Server unreachable: ${s.reason}"
                    },
                style = MaterialTheme.typography.bodyMedium,
            )
            Button(onClick = vm::check) { Text("Retry") }
        }
    }
}
