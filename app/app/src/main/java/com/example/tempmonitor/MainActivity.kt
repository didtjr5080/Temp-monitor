package com.example.tempmonitor

import android.Manifest
import android.annotation.SuppressLint
import android.bluetooth.BluetoothDevice
import android.bluetooth.BluetoothManager
import android.bluetooth.BluetoothSocket
import android.content.Context
import android.content.pm.PackageManager
import android.os.Build
import android.os.Bundle
import android.os.Handler
import android.os.Looper
import android.util.Log
import androidx.activity.ComponentActivity
import androidx.activity.compose.rememberLauncherForActivityResult
import androidx.activity.compose.setContent
import androidx.activity.result.contract.ActivityResultContracts
import androidx.compose.foundation.background
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.navigationBarsPadding
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.statusBarsPadding
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.verticalScroll
import androidx.compose.material3.AssistChip
import androidx.compose.material3.AssistChipDefaults
import androidx.compose.material3.Button
import androidx.compose.material3.CardDefaults
import androidx.compose.material3.DropdownMenu
import androidx.compose.material3.DropdownMenuItem
import androidx.compose.material3.ElevatedCard
import androidx.compose.material3.FilledTonalButton
import androidx.compose.material3.HorizontalDivider
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.OutlinedButton
import androidx.compose.material3.OutlinedTextField
import androidx.compose.material3.Slider
import androidx.compose.material3.Surface
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.DisposableEffect
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableDoubleStateOf
import androidx.compose.runtime.mutableFloatStateOf
import androidx.compose.runtime.mutableStateListOf
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Brush
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.core.content.ContextCompat
import com.google.firebase.FirebaseApp
import com.google.firebase.firestore.FieldValue
import com.google.firebase.firestore.FirebaseFirestore
import com.google.firebase.firestore.SetOptions
import java.io.BufferedReader
import java.io.InputStreamReader
import java.util.UUID
import java.util.concurrent.ThreadLocalRandom
import java.util.concurrent.atomic.AtomicBoolean
import kotlin.math.roundToInt

class MainActivity : ComponentActivity() {

    companion object {
        private val SPP_UUID: UUID =
            UUID.fromString("00001101-0000-1000-8000-00805F9B34FB")
    }

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)

        FirebaseApp.initializeApp(this)

        setContent {
            MaterialTheme {
                Surface(
                    modifier = Modifier.fillMaxSize()
                ) {
                    PatientEnvironmentScreen(
                        context = this,
                        sppUuid = SPP_UUID
                    )
                }
            }
        }
    }
}

data class EnvData(
    val deviceId: String,
    val temperature: Double,
    val humidity: Double
)

@Composable
fun PatientEnvironmentScreen(
    context: Context,
    sppUuid: UUID
) {
    val mainHandler = remember {
        Handler(Looper.getMainLooper())
    }

    val bluetoothManager =
        context.getSystemService(Context.BLUETOOTH_SERVICE) as BluetoothManager

    val bluetoothAdapter = bluetoothManager.adapter

    val firestore = remember {
        FirebaseFirestore.getInstance()
    }

    val pairedDevices = remember {
        mutableStateListOf<BluetoothDevice>()
    }

    val patientIds = remember {
        mutableStateListOf<String>()
    }

    val keepReading = remember {
        AtomicBoolean(false)
    }

    val keepVirtualRunning = remember {
        AtomicBoolean(false)
    }

    var selectedBluetoothDevice by remember {
        mutableStateOf<BluetoothDevice?>(null)
    }

    var selectedDeviceName: String by remember {
        mutableStateOf("")
    }

    var selectedDeviceAddress: String by remember {
        mutableStateOf("")
    }

    var bluetoothDropdownExpanded by remember {
        mutableStateOf(false)
    }

    var connectionStatus: String by remember {
        mutableStateOf("미연결")
    }

    var logText: String by remember {
        mutableStateOf("대기 중")
    }

    var patientId: String by remember {
        mutableStateOf("patient_001")
    }

    var patientDropdownExpanded by remember {
        mutableStateOf(false)
    }

    var targetTempText: String by remember {
        mutableStateOf("24.0")
    }

    var targetHumidText: String by remember {
        mutableStateOf("50.0")
    }

    var targetTempValue by remember {
        mutableFloatStateOf(24.0f)
    }

    var targetHumidValue by remember {
        mutableFloatStateOf(50.0f)
    }

    var currentTemp by remember {
        mutableDoubleStateOf(Double.NaN)
    }

    var currentHumid by remember {
        mutableDoubleStateOf(Double.NaN)
    }

    var deviceId: String by remember {
        mutableStateOf("")
    }

    var bluetoothSocket by remember {
        mutableStateOf<BluetoothSocket?>(null)
    }

    var readThread by remember {
        mutableStateOf<Thread?>(null)
    }

    var virtualThread by remember {
        mutableStateOf<Thread?>(null)
    }

    val requiredPermissions: Array<String> = remember {
        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.S) {
            arrayOf(
                Manifest.permission.BLUETOOTH_CONNECT,
                Manifest.permission.BLUETOOTH_SCAN
            )
        } else {
            arrayOf(
                Manifest.permission.BLUETOOTH,
                Manifest.permission.BLUETOOTH_ADMIN,
                Manifest.permission.ACCESS_FINE_LOCATION
            )
        }
    }

    fun hasAllPermissions(): Boolean {
        for (permission in requiredPermissions) {
            val result = ContextCompat.checkSelfPermission(
                context,
                permission
            )

            if (result != PackageManager.PERMISSION_GRANTED) {
                return false
            }
        }

        return true
    }

    fun uploadToFirestore(envData: EnvData) {
        val cleanPatientId = patientId.trim()

        val targetTemp: Double? = try {
            java.lang.Double.parseDouble(targetTempText)
        } catch (e: Exception) {
            null
        }

        val targetHumid: Double? = try {
            java.lang.Double.parseDouble(targetHumidText)
        } catch (e: Exception) {
            null
        }

        if (cleanPatientId.isEmpty()) {
            logText = "오류: patientId가 비어 있습니다."
            return
        }

        if (targetTemp == null) {
            logText = "오류: 설정 온도는 숫자로 입력해야 합니다."
            return
        }

        if (targetHumid == null) {
            logText = "오류: 설정 습도는 숫자로 입력해야 합니다."
            return
        }

        val data = java.util.HashMap<String, Any>()

        data["currentTemp"] = envData.temperature
        data["currentHumid"] = envData.humidity
        data["targetTemp"] = targetTemp
        data["targetHumid"] = targetHumid
        data["deviceId"] = envData.deviceId
        data["updatedAt"] = FieldValue.serverTimestamp()

        firestore
            .collection("patients")
            .document(cleanPatientId)
            .collection("environment")
            .document("main")
            .set(data, SetOptions.merge())
            .addOnSuccessListener {
                val message =
                    "Firestore 업로드 완료: $cleanPatientId / " +
                            "${envData.temperature}°C / ${envData.humidity}% / " +
                            "설정 ${targetTemp}°C, ${targetHumid}%"

                logText = message
                Log.d("FirestoreTest", message)
            }
            .addOnFailureListener { e ->
                val message = "Firestore 업로드 실패: ${e.message}"
                logText = message
                Log.e("FirestoreTest", message, e)
            }
    }

    fun loadPatientEnvironment(patientIdValue: String) {
        if (patientIdValue.isEmpty()) {
            logText = "오류: 환자 ID가 비어 있습니다."
            return
        }

        firestore
            .collection("patients")
            .document(patientIdValue)
            .collection("environment")
            .document("main")
            .get()
            .addOnSuccessListener { document ->
                if (document.exists()) {
                    val loadedTargetTemp = document.getDouble("targetTemp")
                    val loadedTargetHumid = document.getDouble("targetHumid")
                    val loadedCurrentTemp = document.getDouble("currentTemp")
                    val loadedCurrentHumid = document.getDouble("currentHumid")
                    val loadedDeviceId = document.getString("deviceId")

                    if (loadedTargetTemp != null) {
                        targetTempValue = loadedTargetTemp.toFloat()
                        targetTempText = String.format("%.1f", loadedTargetTemp)
                    }

                    if (loadedTargetHumid != null) {
                        targetHumidValue = loadedTargetHumid.toFloat()
                        targetHumidText = String.format("%.1f", loadedTargetHumid)
                    }

                    if (loadedCurrentTemp != null) {
                        currentTemp = loadedCurrentTemp
                    }

                    if (loadedCurrentHumid != null) {
                        currentHumid = loadedCurrentHumid
                    }

                    if (loadedDeviceId != null) {
                        deviceId = loadedDeviceId
                    }

                    val message = "환자 환경 데이터 불러오기 완료: $patientIdValue"
                    logText = message
                    Log.d("FirestoreTest", message)
                } else {
                    val message = "선택한 환자의 환경 데이터가 아직 없습니다: $patientIdValue"
                    logText = message
                    Log.d("FirestoreTest", message)
                }
            }
            .addOnFailureListener { e ->
                val message = "환자 환경 데이터 불러오기 실패: ${e.message}"
                logText = message
                Log.e("FirestoreTest", message, e)
            }
    }

    fun loadPatientIdsFromFirestore() {
        firestore
            .collection("patients")
            .get()
            .addOnSuccessListener { result ->
                patientIds.clear()

                for (document in result.documents) {
                    patientIds.add(document.id)
                }

                if (patientIds.isEmpty()) {
                    logText = "Firestore에 등록된 환자가 없습니다."
                    Log.d("FirestoreTest", "Firestore에 등록된 환자가 없습니다.")
                } else {
                    val message = "환자 목록 ${patientIds.size}개 불러오기 완료"
                    logText = message
                    Log.d("FirestoreTest", message)

                    if (!patientIds.contains(patientId)) {
                        patientId = patientIds[0]
                    }

                    loadPatientEnvironment(patientId)
                }
            }
            .addOnFailureListener { e ->
                val message = "환자 목록 불러오기 실패: ${e.message}"
                logText = message
                Log.e("FirestoreTest", message, e)
            }
    }

    fun stopVirtualConnection() {
        keepVirtualRunning.set(false)

        try {
            virtualThread?.interrupt()
        } catch (_: Exception) {
        }

        virtualThread = null

        if (connectionStatus.startsWith("가상 연결")) {
            connectionStatus = "가상 연결 해제"
        }

        Log.d("VirtualDeviceTest", "가상 연결 중지")
    }

    fun stopConnection() {
        keepReading.set(false)

        try {
            readThread?.interrupt()
        } catch (_: Exception) {
        }

        readThread = null

        try {
            bluetoothSocket?.close()
        } catch (_: Exception) {
        }

        bluetoothSocket = null

        stopVirtualConnection()

        connectionStatus = "연결 해제"
        logText = "연결이 해제되었습니다."
    }

    fun uploadTestDataToFirestore() {
        val fakeTemp = ThreadLocalRandom.current().nextDouble(22.0, 28.0)
        val fakeHumid = ThreadLocalRandom.current().nextDouble(40.0, 65.0)

        val roundedTemp =
            java.lang.Math.round(fakeTemp * 10.0).toDouble() / 10.0

        val roundedHumid =
            java.lang.Math.round(fakeHumid * 10.0).toDouble() / 10.0

        val testEnvData = EnvData(
            deviceId = "android_test_device",
            temperature = roundedTemp,
            humidity = roundedHumid
        )

        deviceId = testEnvData.deviceId
        currentTemp = testEnvData.temperature
        currentHumid = testEnvData.humidity

        uploadToFirestore(testEnvData)
    }

    fun startVirtualConnection() {
        stopConnection()

        keepVirtualRunning.set(true)

        selectedBluetoothDevice = null
        selectedDeviceName = "가상 온습도 장비"
        selectedDeviceAddress = "VIRTUAL-DEVICE"
        deviceId = "virtual_temp_humid_device"
        connectionStatus = "가상 연결됨"
        logText = "가상 연결 시작: 2초마다 테스트 온습도 업로드"

        val thread = Thread {
            try {
                while (keepVirtualRunning.get()) {
                    val fakeTemp = ThreadLocalRandom.current().nextDouble(22.0, 28.0)
                    val fakeHumid = ThreadLocalRandom.current().nextDouble(40.0, 65.0)

                    val roundedTemp =
                        java.lang.Math.round(fakeTemp * 10.0).toDouble() / 10.0

                    val roundedHumid =
                        java.lang.Math.round(fakeHumid * 10.0).toDouble() / 10.0

                    val envData = EnvData(
                        deviceId = "virtual_temp_humid_device",
                        temperature = roundedTemp,
                        humidity = roundedHumid
                    )

                    mainHandler.post {
                        deviceId = envData.deviceId
                        currentTemp = envData.temperature
                        currentHumid = envData.humidity
                        uploadToFirestore(envData)

                        Log.d(
                            "VirtualDeviceTest",
                            "가상 데이터 생성: ${envData.temperature}°C / ${envData.humidity}%"
                        )
                    }

                    Thread.sleep(2000)
                }
            } catch (_: InterruptedException) {
                mainHandler.post {
                    logText = "가상 연결 중지됨"
                    Log.d("VirtualDeviceTest", "가상 연결 스레드 종료")
                }
            } catch (e: Exception) {
                mainHandler.post {
                    logText = "가상 연결 오류: ${e.message}"
                    connectionStatus = "가상 연결 오류"
                    Log.e("VirtualDeviceTest", "가상 연결 오류", e)
                }
            }
        }

        virtualThread = thread
        thread.start()
    }

    fun extractJsonString(source: String, key: String): String? {
        return try {
            val keyPattern = "\"$key\""
            val keyIndex = source.indexOf(keyPattern)

            if (keyIndex < 0) {
                return null
            }

            val colonIndex = source.indexOf(":", keyIndex)

            if (colonIndex < 0) {
                return null
            }

            val firstQuoteIndex = source.indexOf("\"", colonIndex + 1)

            if (firstQuoteIndex < 0) {
                return null
            }

            val secondQuoteIndex = source.indexOf("\"", firstQuoteIndex + 1)

            if (secondQuoteIndex < 0) {
                return null
            }

            source.substring(firstQuoteIndex + 1, secondQuoteIndex)
        } catch (e: Exception) {
            null
        }
    }

    fun extractJsonDouble(source: String, key: String): Double? {
        return try {
            val keyPattern = "\"$key\""
            val keyIndex = source.indexOf(keyPattern)

            if (keyIndex < 0) {
                return null
            }

            val colonIndex = source.indexOf(":", keyIndex)

            if (colonIndex < 0) {
                return null
            }

            var startIndex = colonIndex + 1

            while (
                startIndex < source.length &&
                (
                        source[startIndex] == ' ' ||
                                source[startIndex] == '\t' ||
                                source[startIndex] == '\n' ||
                                source[startIndex] == '\r'
                        )
            ) {
                startIndex++
            }

            var endIndex = startIndex

            while (
                endIndex < source.length &&
                source[endIndex] != ',' &&
                source[endIndex] != '}'
            ) {
                endIndex++
            }

            val numberText = source.substring(startIndex, endIndex)

            java.lang.Double.parseDouble(numberText)
        } catch (e: Exception) {
            null
        }
    }

    fun parseJsonLine(line: String): EnvData? {
        return try {
            val parsedDeviceId = extractJsonString(line, "deviceId")
            val parsedTemperature = extractJsonDouble(line, "temperature")
            val parsedHumidity = extractJsonDouble(line, "humidity")

            if (parsedDeviceId == null) {
                logText = "JSON 파싱 실패: deviceId 없음"
                return null
            }

            if (parsedTemperature == null) {
                logText = "JSON 파싱 실패: temperature 없음"
                return null
            }

            if (parsedHumidity == null) {
                logText = "JSON 파싱 실패: humidity 없음"
                return null
            }

            EnvData(
                deviceId = parsedDeviceId,
                temperature = parsedTemperature,
                humidity = parsedHumidity
            )
        } catch (e: Exception) {
            logText = "JSON 파싱 실패: $line"
            null
        }
    }

    @SuppressLint("MissingPermission")
    fun loadPairedDevices() {
        if (!hasAllPermissions()) {
            logText = "Bluetooth 권한이 필요합니다."
            return
        }

        if (bluetoothAdapter == null) {
            logText = "이 기기는 Bluetooth를 지원하지 않습니다."
            return
        }

        if (!bluetoothAdapter.isEnabled) {
            logText = "Bluetooth가 꺼져 있습니다. Android 설정에서 Bluetooth를 켜세요."
            return
        }

        pairedDevices.clear()

        val devices = bluetoothAdapter.bondedDevices

        if (devices != null) {
            for (device in devices) {
                pairedDevices.add(device)
            }
        }

        if (pairedDevices.isEmpty()) {
            logText =
                "페어링된 Bluetooth 기기가 없습니다. Android 설정에서 HC-05/HC-06을 먼저 페어링하세요."
        } else {
            logText = "페어링된 기기 ${pairedDevices.size}개를 불러왔습니다."

            if (selectedBluetoothDevice == null) {
                selectedBluetoothDevice = pairedDevices[0]
                selectedDeviceName = pairedDevices[0].name ?: "이름 없는 기기"
                selectedDeviceAddress = pairedDevices[0].address
            }
        }
    }

    @SuppressLint("MissingPermission")
    fun connectToDevice(device: BluetoothDevice) {
        if (!hasAllPermissions()) {
            logText = "Bluetooth 권한이 필요합니다."
            return
        }

        if (bluetoothAdapter == null) {
            logText = "이 기기는 Bluetooth를 지원하지 않습니다."
            return
        }

        stopConnection()

        selectedBluetoothDevice = device
        selectedDeviceName = device.name ?: "이름 없는 기기"
        selectedDeviceAddress = device.address

        connectionStatus = "연결 중: $selectedDeviceName"
        logText = "Bluetooth 연결 시도 중: $selectedDeviceName"

        keepReading.set(true)

        val thread = Thread {
            try {
                bluetoothAdapter.cancelDiscovery()

                val socket = device.createRfcommSocketToServiceRecord(sppUuid)
                socket.connect()

                bluetoothSocket = socket

                mainHandler.post {
                    connectionStatus = "연결됨: $selectedDeviceName"
                    logText = "Bluetooth Serial 수신 시작: $selectedDeviceName"
                    Log.d(
                        "BluetoothTest",
                        "Bluetooth 연결 성공: $selectedDeviceName / $selectedDeviceAddress"
                    )
                }

                val reader = BufferedReader(
                    InputStreamReader(socket.inputStream)
                )

                while (keepReading.get()) {
                    val line = reader.readLine() ?: break

                    mainHandler.post {
                        val envData = parseJsonLine(line)

                        if (envData != null) {
                            deviceId = envData.deviceId
                            currentTemp = envData.temperature
                            currentHumid = envData.humidity
                            uploadToFirestore(envData)
                        }
                    }
                }

                mainHandler.post {
                    connectionStatus = "수신 종료"
                    logText = "Bluetooth 연결이 종료되었습니다."
                }
            } catch (e: Exception) {
                mainHandler.post {
                    connectionStatus = "연결 오류"
                    logText = "Bluetooth 오류: ${e.message}"
                    Log.e("BluetoothTest", "Bluetooth 연결 오류", e)

                    try {
                        bluetoothSocket?.close()
                    } catch (_: Exception) {
                    }

                    bluetoothSocket = null
                }
            }
        }

        readThread = thread
        thread.start()
    }

    fun connectSelectedBluetoothDevice() {
        val device = selectedBluetoothDevice

        if (device == null) {
            logText = "연결할 Bluetooth 장비를 먼저 선택하세요."
            return
        }

        connectToDevice(device)
    }

    val permissionLauncher =
        rememberLauncherForActivityResult(
            contract = ActivityResultContracts.RequestMultiplePermissions()
        ) { result ->
            var granted = true

            for (entry in result.entries) {
                if (!entry.value) {
                    granted = false
                    break
                }
            }

            if (granted) {
                logText = "권한 허용 완료"
                loadPairedDevices()
            } else {
                logText = "권한 거부됨. Bluetooth 연결을 사용할 수 없습니다."
            }
        }

    LaunchedEffect(Unit) {
        loadPatientIdsFromFirestore()

        if (hasAllPermissions()) {
            loadPairedDevices()
        } else {
            permissionLauncher.launch(requiredPermissions)
        }
    }

    DisposableEffect(Unit) {
        onDispose {
            stopConnection()
        }
    }

    Box(
        modifier = Modifier
            .fillMaxSize()
            .background(
                Brush.verticalGradient(
                    colors = listOf(
                        Color(0xFFF8F7FF),
                        Color(0xFFF3F6FA),
                        Color(0xFFFFFFFF)
                    )
                )
            )
    ) {
        Column(
            modifier = Modifier
                .statusBarsPadding()
                .navigationBarsPadding()
                .padding(
                    start = 18.dp,
                    end = 18.dp,
                    top = 18.dp,
                    bottom = 20.dp
                )
                .fillMaxWidth()
                .verticalScroll(rememberScrollState()),
            verticalArrangement = Arrangement.spacedBy(18.dp)
        ) {
            Column(
                verticalArrangement = Arrangement.spacedBy(8.dp)
            ) {
                
            }

            ModernStatusCard(
                connectionStatus = connectionStatus,
                selectedDeviceName = if (selectedDeviceName.isEmpty()) "없음" else selectedDeviceName,
                selectedDeviceAddress = if (selectedDeviceAddress.isEmpty()) "없음" else selectedDeviceAddress,
                deviceId = if (deviceId.isEmpty()) "수신 전" else deviceId
            )

            ModernMetricSection(
                currentTemp = if (java.lang.Double.isNaN(currentTemp)) {
                    "수신 전"
                } else {
                    java.lang.String.format("%.1f °C", currentTemp)
                },
                currentHumid = if (java.lang.Double.isNaN(currentHumid)) {
                    "수신 전"
                } else {
                    java.lang.String.format("%.1f %%", currentHumid)
                }
            )

            ModernPatientCard(
                patientId = patientId,
                patientIds = patientIds,
                patientDropdownExpanded = patientDropdownExpanded,
                onDropdownExpandedChange = {
                    patientDropdownExpanded = it
                },
                onPatientSelected = { id ->
                    patientId = id
                    patientDropdownExpanded = false
                    loadPatientEnvironment(id)
                },
                onRefreshPatients = {
                    loadPatientIdsFromFirestore()
                }
            )

            ModernTargetCard(
                targetTempValue = targetTempValue,
                targetHumidValue = targetHumidValue,
                targetTempText = targetTempText,
                targetHumidText = targetHumidText,
                onTargetTempSliderChange = { value ->
                    val rounded = (value * 10.0f).roundToInt() / 10.0f
                    targetTempValue = rounded
                    targetTempText = String.format("%.1f", rounded)
                },
                onTargetHumidSliderChange = { value ->
                    val rounded = (value * 10.0f).roundToInt() / 10.0f
                    targetHumidValue = rounded
                    targetHumidText = String.format("%.1f", rounded)
                },
                onTargetTempTextChange = { value ->
                    targetTempText = value

                    val parsed = value.toFloatOrNull()
                    if (parsed != null && parsed >= 15.0f && parsed <= 35.0f) {
                        targetTempValue = parsed
                    }
                },
                onTargetHumidTextChange = { value ->
                    targetHumidText = value

                    val parsed = value.toFloatOrNull()
                    if (parsed != null && parsed >= 20.0f && parsed <= 90.0f) {
                        targetHumidValue = parsed
                    }
                }
            )

            ModernBluetoothCard(
                selectedBluetoothDevice = selectedBluetoothDevice,
                selectedDeviceName = selectedDeviceName,
                selectedDeviceAddress = selectedDeviceAddress,
                pairedDevices = pairedDevices,
                bluetoothDropdownExpanded = bluetoothDropdownExpanded,
                onDropdownExpandedChange = {
                    bluetoothDropdownExpanded = it
                },
                onDeviceSelected = { device ->
                    selectedBluetoothDevice = device
                    selectedDeviceName = device.name ?: "이름 없는 기기"
                    selectedDeviceAddress = device.address
                    bluetoothDropdownExpanded = false
                    logText = "Bluetooth 장비 선택: $selectedDeviceName"
                },
                onRefreshDevices = {
                    if (hasAllPermissions()) {
                        loadPairedDevices()
                    } else {
                        permissionLauncher.launch(requiredPermissions)
                    }
                },
                onConnectSelected = {
                    connectSelectedBluetoothDevice()
                },
                onDisconnect = {
                    stopConnection()
                },
                onStartVirtual = {
                    startVirtualConnection()
                },
                onStopVirtual = {
                    stopVirtualConnection()
                },
                onUploadOnce = {
                    uploadTestDataToFirestore()
                }
            )

            ModernPairedDeviceListCard(
                pairedDevices = pairedDevices,
                onDeviceSelected = { device ->
                    selectedBluetoothDevice = device
                    selectedDeviceName = device.name ?: "이름 없는 기기"
                    selectedDeviceAddress = device.address
                    logText = "Bluetooth 장비 선택: $selectedDeviceName"
                }
            )

            ModernLogCard(logText = logText)

            Spacer(modifier = Modifier.height(24.dp))
        }
    }
}

@Composable
fun ModernStatusCard(
    connectionStatus: String,
    selectedDeviceName: String,
    selectedDeviceAddress: String,
    deviceId: String
) {
    ElevatedCard(
        modifier = Modifier.fillMaxWidth(),
        shape = RoundedCornerShape(28.dp),
        colors = CardDefaults.elevatedCardColors(
            containerColor = Color.White
        ),
        elevation = CardDefaults.elevatedCardElevation(
            defaultElevation = 2.dp
        )
    ) {
        Column(
            modifier = Modifier.padding(20.dp),
            verticalArrangement = Arrangement.spacedBy(14.dp)
        ) {
            Row(
                modifier = Modifier.fillMaxWidth(),
                horizontalArrangement = Arrangement.SpaceBetween,
                verticalAlignment = Alignment.CenterVertically
            ) {
                Text(
                    text = "실시간 상태",
                    style = MaterialTheme.typography.titleLarge,
                    fontWeight = FontWeight.Bold,
                    color = Color(0xFF17151F)
                )

                StatusChip(connectionStatus)
            }

            ModernInfoBlock(
                label = "선택 장비",
                value = selectedDeviceName
            )

            ModernInfoBlock(
                label = "기기 주소",
                value = selectedDeviceAddress
            )

            ModernInfoBlock(
                label = "Device ID",
                value = deviceId
            )
        }
    }
}

@Composable
fun StatusChip(
    status: String
) {
    val chipColor = when {
        status.contains("가상") -> Color(0xFFEDE7FF)
        status.contains("연결됨") -> Color(0xFFE2F8EA)
        status.contains("오류") -> Color(0xFFFFE4E4)
        else -> Color(0xFFF0EEF6)
    }

    val textColor = when {
        status.contains("가상") -> Color(0xFF6750A4)
        status.contains("연결됨") -> Color(0xFF1B7A3D)
        status.contains("오류") -> Color(0xFFB3261E)
        else -> Color(0xFF6F6A7A)
    }

    AssistChip(
        onClick = {},
        label = {
            Text(
                text = status,
                color = textColor,
                fontWeight = FontWeight.SemiBold
            )
        },
        colors = AssistChipDefaults.assistChipColors(
            containerColor = chipColor,
            labelColor = textColor
        )
    )
}

@Composable
fun ModernMetricSection(
    currentTemp: String,
    currentHumid: String
) {
    Row(
        modifier = Modifier.fillMaxWidth(),
        horizontalArrangement = Arrangement.spacedBy(14.dp)
    ) {
        ModernMetricCard(
            title = "현재 온도",
            value = currentTemp,
            unitHint = "Temperature",
            modifier = Modifier.weight(1f)
        )

        ModernMetricCard(
            title = "현재 습도",
            value = currentHumid,
            unitHint = "Humidity",
            modifier = Modifier.weight(1f)
        )
    }
}

@Composable
fun ModernMetricCard(
    title: String,
    value: String,
    unitHint: String,
    modifier: Modifier = Modifier
) {
    ElevatedCard(
        modifier = modifier,
        shape = RoundedCornerShape(28.dp),
        colors = CardDefaults.elevatedCardColors(
            containerColor = Color.White
        ),
        elevation = CardDefaults.elevatedCardElevation(
            defaultElevation = 2.dp
        )
    ) {
        Column(
            modifier = Modifier.padding(18.dp),
            verticalArrangement = Arrangement.spacedBy(10.dp)
        ) {
            Text(
                text = unitHint,
                style = MaterialTheme.typography.labelMedium,
                color = Color(0xFF8A8496)
            )

            Text(
                text = title,
                style = MaterialTheme.typography.bodyMedium,
                color = Color(0xFF6F6A7A)
            )

            Text(
                text = value,
                style = MaterialTheme.typography.headlineSmall,
                fontWeight = FontWeight.Bold,
                color = Color(0xFF17151F)
            )
        }
    }
}

@Composable
fun ModernPatientCard(
    patientId: String,
    patientIds: List<String>,
    patientDropdownExpanded: Boolean,
    onDropdownExpandedChange: (Boolean) -> Unit,
    onPatientSelected: (String) -> Unit,
    onRefreshPatients: () -> Unit
) {
    ModernSectionCard(
        title = "환자 선택",
        subtitle = "Firestore에 등록된 환자를 선택합니다."
    ) {
        Box(
            modifier = Modifier.fillMaxWidth()
        ) {
            OutlinedButton(
                modifier = Modifier
                    .fillMaxWidth()
                    .height(54.dp),
                shape = RoundedCornerShape(18.dp),
                onClick = {
                    onDropdownExpandedChange(true)
                }
            ) {
                Text(
                    text = if (patientId.isEmpty()) {
                        "환자를 선택하세요"
                    } else {
                        patientId
                    },
                    fontWeight = FontWeight.SemiBold
                )
            }

            DropdownMenu(
                expanded = patientDropdownExpanded,
                onDismissRequest = {
                    onDropdownExpandedChange(false)
                }
            ) {
                if (patientIds.isEmpty()) {
                    DropdownMenuItem(
                        text = {
                            Text("환자 목록 없음")
                        },
                        onClick = {
                            onDropdownExpandedChange(false)
                        }
                    )
                } else {
                    for (id in patientIds) {
                        DropdownMenuItem(
                            text = {
                                Text(id)
                            },
                            onClick = {
                                onPatientSelected(id)
                            }
                        )
                    }
                }
            }
        }

        OutlinedButton(
            modifier = Modifier
                .fillMaxWidth()
                .height(52.dp),
            shape = RoundedCornerShape(18.dp),
            onClick = onRefreshPatients
        ) {
            Text("환자 목록 새로고침")
        }
    }
}

@Composable
fun ModernTargetCard(
    targetTempValue: Float,
    targetHumidValue: Float,
    targetTempText: String,
    targetHumidText: String,
    onTargetTempSliderChange: (Float) -> Unit,
    onTargetHumidSliderChange: (Float) -> Unit,
    onTargetTempTextChange: (String) -> Unit,
    onTargetHumidTextChange: (String) -> Unit
) {
    ModernSectionCard(
        title = "목표 온습도 설정",
        subtitle = "슬라이더 또는 직접 입력으로 목표값을 설정합니다."
    ) {
        Text(
            text = "설정 온도",
            style = MaterialTheme.typography.titleSmall,
            fontWeight = FontWeight.Bold
        )

        Text(
            text = String.format("%.1f °C", targetTempValue),
            style = MaterialTheme.typography.headlineSmall,
            fontWeight = FontWeight.Bold,
            color = Color(0xFF6750A4)
        )

        Slider(
            value = targetTempValue,
            onValueChange = onTargetTempSliderChange,
            valueRange = 15.0f..35.0f,
            steps = 199
        )

        OutlinedTextField(
            value = targetTempText,
            onValueChange = onTargetTempTextChange,
            label = {
                Text("설정 온도 직접 입력")
            },
            modifier = Modifier.fillMaxWidth(),
            singleLine = true,
            shape = RoundedCornerShape(18.dp)
        )

        HorizontalDivider(
            color = Color(0xFFE7E3EE)
        )

        Text(
            text = "설정 습도",
            style = MaterialTheme.typography.titleSmall,
            fontWeight = FontWeight.Bold
        )

        Text(
            text = String.format("%.1f %%", targetHumidValue),
            style = MaterialTheme.typography.headlineSmall,
            fontWeight = FontWeight.Bold,
            color = Color(0xFF6750A4)
        )

        Slider(
            value = targetHumidValue,
            onValueChange = onTargetHumidSliderChange,
            valueRange = 20.0f..90.0f,
            steps = 699
        )

        OutlinedTextField(
            value = targetHumidText,
            onValueChange = onTargetHumidTextChange,
            label = {
                Text("설정 습도 직접 입력")
            },
            modifier = Modifier.fillMaxWidth(),
            singleLine = true,
            shape = RoundedCornerShape(18.dp)
        )
    }
}

@Composable
fun ModernBluetoothCard(
    selectedBluetoothDevice: BluetoothDevice?,
    selectedDeviceName: String,
    selectedDeviceAddress: String,
    pairedDevices: List<BluetoothDevice>,
    bluetoothDropdownExpanded: Boolean,
    onDropdownExpandedChange: (Boolean) -> Unit,
    onDeviceSelected: (BluetoothDevice) -> Unit,
    onRefreshDevices: () -> Unit,
    onConnectSelected: () -> Unit,
    onDisconnect: () -> Unit,
    onStartVirtual: () -> Unit,
    onStopVirtual: () -> Unit,
    onUploadOnce: () -> Unit
) {
    ModernSectionCard(
        title = "Bluetooth 장비",
        subtitle = "페어링된 장비를 선택하거나 가상 장비로 테스트합니다."
    ) {
        Box(
            modifier = Modifier.fillMaxWidth()
        ) {
            OutlinedButton(
                modifier = Modifier
                    .fillMaxWidth()
                    .height(56.dp),
                shape = RoundedCornerShape(18.dp),
                onClick = {
                    onDropdownExpandedChange(true)
                }
            ) {
                Text(
                    text = if (selectedBluetoothDevice == null) {
                        "Bluetooth 장비를 선택하세요"
                    } else {
                        "$selectedDeviceName / $selectedDeviceAddress"
                    },
                    fontWeight = FontWeight.SemiBold
                )
            }

            DropdownMenu(
                expanded = bluetoothDropdownExpanded,
                onDismissRequest = {
                    onDropdownExpandedChange(false)
                }
            ) {
                if (pairedDevices.isEmpty()) {
                    DropdownMenuItem(
                        text = {
                            Text("페어링된 장비 없음")
                        },
                        onClick = {
                            onDropdownExpandedChange(false)
                        }
                    )
                } else {
                    for (device in pairedDevices) {
                        val name = device.name ?: "이름 없는 기기"
                        val address = device.address

                        DropdownMenuItem(
                            text = {
                                Text("$name / $address")
                            },
                            onClick = {
                                onDeviceSelected(device)
                            }
                        )
                    }
                }
            }
        }

        Row(
            modifier = Modifier.fillMaxWidth(),
            horizontalArrangement = Arrangement.spacedBy(10.dp)
        ) {
            OutlinedButton(
                modifier = Modifier
                    .weight(1f)
                    .height(52.dp),
                shape = RoundedCornerShape(18.dp),
                onClick = onRefreshDevices
            ) {
                Text("새로고침")
            }

            Button(
                modifier = Modifier
                    .weight(1f)
                    .height(52.dp),
                shape = RoundedCornerShape(18.dp),
                onClick = onConnectSelected
            ) {
                Text("연결")
            }
        }

        OutlinedButton(
            modifier = Modifier
                .fillMaxWidth()
                .height(52.dp),
            shape = RoundedCornerShape(18.dp),
            onClick = onDisconnect
        ) {
            Text("연결 해제")
        }

        HorizontalDivider(
            color = Color(0xFFE7E3EE)
        )

        Text(
            text = "테스트 모드",
            style = MaterialTheme.typography.titleSmall,
            fontWeight = FontWeight.Bold
        )

        Row(
            modifier = Modifier.fillMaxWidth(),
            horizontalArrangement = Arrangement.spacedBy(10.dp)
        ) {
            FilledTonalButton(
                modifier = Modifier
                    .weight(1f)
                    .height(52.dp),
                shape = RoundedCornerShape(18.dp),
                onClick = onStartVirtual
            ) {
                Text("가상 시작")
            }

            OutlinedButton(
                modifier = Modifier
                    .weight(1f)
                    .height(52.dp),
                shape = RoundedCornerShape(18.dp),
                onClick = onStopVirtual
            ) {
                Text("가상 중지")
            }
        }

        OutlinedButton(
            modifier = Modifier
                .fillMaxWidth()
                .height(52.dp),
            shape = RoundedCornerShape(18.dp),
            onClick = onUploadOnce
        ) {
            Text("테스트 데이터 1회 업로드")
        }
    }
}

@Composable
fun ModernPairedDeviceListCard(
    pairedDevices: List<BluetoothDevice>,
    onDeviceSelected: (BluetoothDevice) -> Unit
) {
    ModernSectionCard(
        title = "페어링된 장비 목록",
        subtitle = "목록에서 눌러도 장비가 선택됩니다."
    ) {
        LazyColumn(
            modifier = Modifier
                .fillMaxWidth()
                .height(180.dp)
        ) {
            items(pairedDevices) { device ->
                ModernBluetoothDeviceItem(
                    device = device,
                    onClick = {
                        onDeviceSelected(device)
                    }
                )
            }
        }
    }
}

@SuppressLint("MissingPermission")
@Composable
fun ModernBluetoothDeviceItem(
    device: BluetoothDevice,
    onClick: () -> Unit
) {
    ElevatedCard(
        modifier = Modifier
            .fillMaxWidth()
            .padding(vertical = 5.dp),
        shape = RoundedCornerShape(20.dp),
        colors = CardDefaults.elevatedCardColors(
            containerColor = Color(0xFFF9F7FF)
        ),
        elevation = CardDefaults.elevatedCardElevation(
            defaultElevation = 1.dp
        ),
        onClick = onClick
    ) {
        Column(
            modifier = Modifier.padding(14.dp),
            verticalArrangement = Arrangement.spacedBy(4.dp)
        ) {
            Text(
                text = device.name ?: "이름 없는 기기",
                style = MaterialTheme.typography.titleSmall,
                fontWeight = FontWeight.Bold,
                color = Color(0xFF17151F)
            )

            Text(
                text = device.address,
                style = MaterialTheme.typography.bodySmall,
                color = Color(0xFF6F6A7A)
            )
        }
    }
}

@Composable
fun ModernLogCard(
    logText: String
) {
    ModernSectionCard(
        title = "로그",
        subtitle = "최근 동작 상태를 표시합니다."
    ) {
        Text(
            text = logText,
            style = MaterialTheme.typography.bodyMedium,
            color = Color(0xFF4E4859)
        )
    }
}

@Composable
fun ModernSectionCard(
    title: String,
    subtitle: String,
    content: @Composable () -> Unit
) {
    ElevatedCard(
        modifier = Modifier.fillMaxWidth(),
        shape = RoundedCornerShape(28.dp),
        colors = CardDefaults.elevatedCardColors(
            containerColor = Color.White
        ),
        elevation = CardDefaults.elevatedCardElevation(
            defaultElevation = 2.dp
        )
    ) {
        Column(
            modifier = Modifier.padding(20.dp),
            verticalArrangement = Arrangement.spacedBy(14.dp)
        ) {
            Column(
                verticalArrangement = Arrangement.spacedBy(4.dp)
            ) {
                Text(
                    text = title,
                    style = MaterialTheme.typography.titleLarge,
                    fontWeight = FontWeight.Bold,
                    color = Color(0xFF17151F)
                )

                Text(
                    text = subtitle,
                    style = MaterialTheme.typography.bodyMedium,
                    color = Color(0xFF6F6A7A)
                )
            }

            content()
        }
    }
}

@Composable
fun ModernInfoBlock(
    label: String,
    value: String
) {
    Column(
        modifier = Modifier.fillMaxWidth(),
        verticalArrangement = Arrangement.spacedBy(4.dp)
    ) {
        Text(
            text = label,
            style = MaterialTheme.typography.labelMedium,
            color = Color(0xFF8A8496)
        )

        Text(
            text = value,
            style = MaterialTheme.typography.bodyLarge,
            fontWeight = FontWeight.SemiBold,
            color = Color(0xFF26212E)
        )
    }
}