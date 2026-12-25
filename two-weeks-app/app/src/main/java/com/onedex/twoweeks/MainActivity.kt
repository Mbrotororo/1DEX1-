package com.onedex.twoweeks

import android.os.Bundle
import androidx.activity.ComponentActivity
import androidx.activity.SystemBarStyle
import androidx.activity.compose.BackHandler
import androidx.activity.compose.setContent
import androidx.activity.enableEdgeToEdge
import androidx.activity.viewModels
import androidx.compose.runtime.Composable

class MainActivity : ComponentActivity() {
    private val vm: AppViewModel by viewModels()

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        val bars = SystemBarStyle.dark(android.graphics.Color.TRANSPARENT)
        enableEdgeToEdge(bars, bars)
        setContent { AppTheme { App(vm) } }
    }

    override fun onResume() {
        super.onResume()
        vm.refreshToday()
    }
}

@Composable
fun App(vm: AppViewModel) {
    if (vm.state.level == null) return WelcomeScreen(vm::setLevel)
    BackHandler(vm.screen != Screen.HOME) { vm.screen = Screen.HOME }
    when (vm.screen) {
        Screen.HOME -> HomeScreen(vm)
        Screen.WORKOUT -> WorkoutScreen(vm)
        Screen.FINISHED -> FinishedScreen(vm)
        Screen.SHOWER -> ShowerScreen(vm)
        Screen.PHOTOS -> PhotosScreen(vm)
        Screen.RESULTS -> ResultsScreen(vm)
        Screen.SETTINGS -> SettingsScreen(vm)
    }
}
