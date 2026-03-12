#include "medgpt_config.h"
#ifdef MEDGPT_CAMERAWEBSERVERFORESPARDUINO30X

#include "CameraWebServerforesparduino30x.h"
#include "camera_pins.h"

// External function to start camera server (typically in app_httpd.cpp)
extern void startCameraServer();

CameraWebServerforesparduino30x::CameraWebServerforesparduino30x(const char* ssid, const char* password)
    : Node(basename),
      wifiSSID(ssid),
      wifiPassword(password),
      cameraSensor(nullptr),
      pinD0(Y2_GPIO_NUM),
      pinD1(Y3_GPIO_NUM),
      pinD2(Y4_GPIO_NUM),
      pinD3(Y5_GPIO_NUM),
      pinD4(Y6_GPIO_NUM),
      pinD5(Y7_GPIO_NUM),
      pinD6(Y8_GPIO_NUM),
      pinD7(Y9_GPIO_NUM),
      pinXCLK(XCLK_GPIO_NUM),
      pinPCLK(PCLK_GPIO_NUM),
      pinVSYNC(VSYNC_GPIO_NUM),
      pinHREF(HREF_GPIO_NUM),
      pinSCCBSDA(SIOD_GPIO_NUM),
      pinSCCBSCL(SIOC_GPIO_NUM),
      pinPWDN(PWDN_GPIO_NUM),
      pinRESET(RESET_GPIO_NUM),
      pinLedFlash(LED_GPIO_NUM),
      xclkFreqHz(20000000),
      jpegQuality(12),
      fbCount(1),
      frameSize(FRAMESIZE_UXGA),
      serverStarted(false) {
}

bool CameraWebServerforesparduino30x::init() {
    Serial.begin(115200);
    Serial.setDebugOutput(true);
    Serial.println("CameraWebServerforesparduino30x: Initializing...");

    // Configure camera pins
    configureCameraPins();

    // Configure camera settings
    configureCameraSettings();

    // Initialize camera
    if (!initializeCamera()) {
        Serial.println("CameraWebServerforesparduino30x: Camera initialization failed");
        return false;
    }

    // Get sensor and configure
    cameraSensor = esp_camera_sensor_get();
    if (cameraSensor) {
        cameraSensor->set_vflip(cameraSensor, 1);
        cameraSensor->set_brightness(cameraSensor, 1);
        cameraSensor->set_saturation(cameraSensor, -2);
        cameraSensor->set_framesize(cameraSensor, FRAMESIZE_QVGA);
    }

    // Setup LED flash
    setupLedFlash(pinLedFlash);

    // Connect to WiFi
    if (!connectToWiFi()) {
        Serial.println("CameraWebServerforesparduino30x: WiFi connection failed");
        return false;
    }

    // Start camera server
    startCameraServer();
    serverStarted = true;

    Serial.println("CameraWebServerforesparduino30x: Initialized successfully");
    Serial.print("Camera Ready! Use 'http://");
    Serial.print(WiFi.localIP());
    Serial.println("' to connect");

    return true;
}

void CameraWebServerforesparduino30x::update() {
    updateTimestamp();
    // Camera server runs independently, just delay
    delay(10000);
}

void CameraWebServerforesparduino30x::reset() {
    Serial.println("CameraWebServerforesparduino30x: Resetting...");
    if (serverStarted) {
        esp_camera_deinit();
        serverStarted = false;
    }
}

String CameraWebServerforesparduino30x::getType() const {
    return "CameraWebServerforesparduino30x";
}

bool CameraWebServerforesparduino30x::startServer() {
    if (!serverStarted) {
        startCameraServer();
        serverStarted = true;
        return true;
    }
    return false;
}

void CameraWebServerforesparduino30x::stopServer() {
    if (serverStarted) {
        esp_camera_deinit();
        serverStarted = false;
    }
}

bool CameraWebServerforesparduino30x::isConnected() const {
    return WiFi.status() == WL_CONNECTED;
}

String CameraWebServerforesparduino30x::getIPAddress() const {
    return WiFi.localIP().toString();
}

void CameraWebServerforesparduino30x::setFrameSize(framesize_t size) {
    if (cameraSensor) {
        cameraSensor->set_framesize(cameraSensor, size);
        frameSize = size;
    }
}

void CameraWebServerforesparduino30x::setJpegQuality(int quality) {
    if (cameraSensor) {
        cameraSensor->set_quality(cameraSensor, quality);
        jpegQuality = quality;
    }
}

void CameraWebServerforesparduino30x::setBrightness(int brightness) {
    if (cameraSensor) {
        cameraSensor->set_brightness(cameraSensor, brightness);
    }
}

void CameraWebServerforesparduino30x::setSaturation(int saturation) {
    if (cameraSensor) {
        cameraSensor->set_saturation(cameraSensor, saturation);
    }
}

void CameraWebServerforesparduino30x::setVFlip(bool enable) {
    if (cameraSensor) {
        cameraSensor->set_vflip(cameraSensor, enable ? 1 : 0);
    }
}

void CameraWebServerforesparduino30x::configureCameraPins() {
    cameraConfig.pin_d0 = pinD0;
    cameraConfig.pin_d1 = pinD1;
    cameraConfig.pin_d2 = pinD2;
    cameraConfig.pin_d3 = pinD3;
    cameraConfig.pin_d4 = pinD4;
    cameraConfig.pin_d5 = pinD5;
    cameraConfig.pin_d6 = pinD6;
    cameraConfig.pin_d7 = pinD7;
    cameraConfig.pin_xclk = pinXCLK;
    cameraConfig.pin_pclk = pinPCLK;
    cameraConfig.pin_vsync = pinVSYNC;
    cameraConfig.pin_href = pinHREF;
    cameraConfig.pin_sccb_sda = pinSCCBSDA;
    cameraConfig.pin_sccb_scl = pinSCCBSCL;
    cameraConfig.pin_pwdn = pinPWDN;
    cameraConfig.pin_reset = pinRESET;
}

void CameraWebServerforesparduino30x::configureCameraSettings() {
    cameraConfig.ledc_channel = LEDC_CHANNEL_0;
    cameraConfig.ledc_timer = LEDC_TIMER_0;
    cameraConfig.xclk_freq_hz = xclkFreqHz;
    cameraConfig.pixel_format = PIXFORMAT_JPEG;

    // Check for PSRAM
    if (psramFound()) {
        Serial.println("CameraWebServerforesparduino30x: PSRAM found");
        cameraConfig.frame_size = FRAMESIZE_UXGA;
        cameraConfig.jpeg_quality = 10;
        cameraConfig.fb_count = 2;
        cameraConfig.fb_location = CAMERA_FB_IN_PSRAM;
        cameraConfig.grab_mode = CAMERA_GRAB_LATEST;
        jpegQuality = 10;
        fbCount = 2;
    } else {
        Serial.println("CameraWebServerforesparduino30x: No PSRAM, using reduced settings");
        cameraConfig.frame_size = FRAMESIZE_SVGA;
        cameraConfig.jpeg_quality = 12;
        cameraConfig.fb_count = 1;
        cameraConfig.fb_location = CAMERA_FB_IN_DRAM;
        cameraConfig.grab_mode = CAMERA_GRAB_WHEN_EMPTY;
        frameSize = FRAMESIZE_SVGA;
        jpegQuality = 12;
        fbCount = 1;
    }
}

bool CameraWebServerforesparduino30x::initializeCamera() {
    esp_err_t err = esp_camera_init(&cameraConfig);
    if (err != ESP_OK) {
        Serial.printf("Camera init failed with error 0x%x\n", err);
        return false;
    }
    return true;
}

bool CameraWebServerforesparduino30x::connectToWiFi() {
    Serial.print("Connecting to WiFi: ");
    Serial.println(wifiSSID);

    WiFi.begin(wifiSSID, wifiPassword);
    WiFi.setSleep(false);

    int attempts = 0;
    while (WiFi.status() != WL_CONNECTED && attempts < 40) {
        delay(500);
        Serial.print(".");
        attempts++;
    }

    if (WiFi.status() == WL_CONNECTED) {
        Serial.println("\nWiFi connected");
        Serial.print("IP address: ");
        Serial.println(WiFi.localIP());
        return true;
    }

    Serial.println("\nWiFi connection failed");
    return false;
}

void CameraWebServerforesparduino30x::setupLedFlash(int pin) {
    #if defined(LED_GPIO_NUM)
    pinMode(pin, OUTPUT);
    digitalWrite(pin, LOW);
    #endif
}

#endif