#include "medgpt_config.h"
#ifdef MEDGPT_TAKEPHOTOS

#include "takephotos.h"
#include "camera_pins.h"

takephotos::takephotos()
    : Node(basename), photoCount(0) {
}

bool takephotos::init() {
    Serial.begin(115200);
    Serial.println("takephotos: Initializing...");
    
    // Initialize camera
    if (!initCamera()) {
        Serial.println("takephotos: Camera initialization failed!");
        return false;
    }
    
    // Initialize SD card
    if (!initSDCard()) {
        Serial.println("takephotos: SD card initialization failed!");
        return false;
    }
    
    Serial.println("takephotos: Initialized successfully");
    Serial.println("Commands: 'c' (single), '5' (5 photos), '10' (10 photos), 'b' (burst), 's' (status), or number 1-100");
    return true;
}

bool takephotos::initCamera() {
    // Configure camera pins
    config.pin_d0 = Y2_GPIO_NUM;
    config.pin_d1 = Y3_GPIO_NUM;
    config.pin_d2 = Y4_GPIO_NUM;
    config.pin_d3 = Y5_GPIO_NUM;
    config.pin_d4 = Y6_GPIO_NUM;
    config.pin_d5 = Y7_GPIO_NUM;
    config.pin_d6 = Y8_GPIO_NUM;
    config.pin_d7 = Y9_GPIO_NUM;
    config.pin_xclk = XCLK_GPIO_NUM;
    config.pin_pclk = PCLK_GPIO_NUM;
    config.pin_vsync = VSYNC_GPIO_NUM;
    config.pin_href = HREF_GPIO_NUM;
    config.pin_sscb_sda = SIOD_GPIO_NUM;
    config.pin_sscb_scl = SIOC_GPIO_NUM;
    config.pin_pwdn = PWDN_GPIO_NUM;
    config.pin_reset = RESET_GPIO_NUM;
    
    // Configure camera settings
    config.ledc_channel = LEDC_CHANNEL_0;
    config.ledc_timer = LEDC_TIMER_0;
    config.xclk_freq_hz = 20000000;
    config.pixel_format = PIXFORMAT_JPEG;
    config.frame_size = FRAMESIZE_UXGA;
    config.grab_mode = CAMERA_GRAB_WHEN_EMPTY;
    
    // Check for PSRAM and adjust settings
    if (psramFound()) {
        Serial.println("takephotos: PSRAM found, using optimized settings");
        config.jpeg_quality = 10;
        config.fb_count = 2;
        config.fb_location = CAMERA_FB_IN_PSRAM;
    } else {
        Serial.println("takephotos: No PSRAM, using default settings");
        config.jpeg_quality = 12;
        config.fb_count = 1;
        config.fb_location = CAMERA_FB_IN_DRAM;
    }
    
    // Initialize camera
    esp_err_t err = esp_camera_init(&config);
    if (err != ESP_OK) {
        Serial.printf("takephotos: Camera init failed with error 0x%x\n", err);
        return false;
    }
    
    Serial.println("takephotos: Camera initialized");
    return true;
}

bool takephotos::initSDCard() {
    if (!SD.begin(SD_CS_PIN)) {
        Serial.println("takephotos: SD card mount failed");
        return false;
    }
    
    uint8_t cardType = SD.cardType();
    if (cardType == CARD_NONE) {
        Serial.println("takephotos: No SD card attached");
        return false;
    }
    
    Serial.print("takephotos: SD Card Type: ");
    if (cardType == CARD_MMC) {
        Serial.println("MMC");
    } else if (cardType == CARD_SD) {
        Serial.println("SDSC");
    } else if (cardType == CARD_SDHC) {
        Serial.println("SDHC");
    } else {
        Serial.println("UNKNOWN");
    }
    
    uint64_t cardSize = SD.cardSize() / (1024 * 1024);
    Serial.printf("takephotos: SD Card Size: %lluMB\n", cardSize);
    
    return true;
}

void takephotos::update() {
    updateTimestamp();
    
    // Check for serial commands
    if (Serial.available() > 0) {
        String cmd = Serial.readStringUntil('\n');
        cmd.trim();
        
        if (cmd.length() > 0) {
            processSerialCommand(cmd);
        }
    }
}

void takephotos::processSerialCommand(String cmd) {
    // Single capture
    if (cmd == "c") {
        Serial.println("takephotos: Capturing single photo...");
        capturePhoto();
    }
    // Five photos
    else if (cmd == "5") {
        Serial.println("takephotos: Capturing 5 photos...");
        captureMultiple(5, 1000);
    }
    // Ten photos
    else if (cmd == "10") {
        Serial.println("takephotos: Capturing 10 photos...");
        captureMultiple(10, 1000);
    }
    // Burst mode (10 photos, 200ms delay)
    else if (cmd == "b") {
        Serial.println("takephotos: Burst mode - 10 photos...");
        captureMultiple(10, 200);
    }
    // Show photo count
    else if (cmd == "s") {
        showPhotoCount();
    }
    // Custom count (1-100)
    else {
        int num = cmd.toInt();
        if (num >= 1 && num <= 100) {
            Serial.printf("takephotos: Capturing %d photos...\n", num);
            captureMultiple(num, 1000);
        } else {
            Serial.println("takephotos: Unknown command or invalid number (use 1-100)");
        }
    }
}

void takephotos::reset() {
    photoCount = 0;
    Serial.println("takephotos: Photo count reset");
}

String takephotos::getType() const {
    return "takephotos";
}

bool takephotos::capturePhoto() {
    // Capture frame
    camera_fb_t *fb = esp_camera_fb_get();
    if (!fb) {
        Serial.println("takephotos: Camera capture failed");
        return false;
    }
    
    // Generate filename
    String fileName = generateFileName();
    
    // Write to SD card
    bool success = writeFile(SD, fileName.c_str(), fb->buf, fb->len);
    
    // Return frame buffer
    esp_camera_fb_return(fb);
    
    if (success) {
        photoCount++;
        Serial.printf("takephotos: Photo saved: %s (Total: %d)\n", fileName.c_str(), photoCount);
        return true;
    } else {
        Serial.println("takephotos: Failed to save photo");
        return false;
    }
}

bool takephotos::captureMultiple(int count, int delayMs) {
    int successCount = 0;
    
    for (int i = 0; i < count; i++) {
        Serial.printf("takephotos: Capturing photo %d/%d...\n", i + 1, count);
        
        if (capturePhoto()) {
            successCount++;
        }
        
        if (i < count - 1) {
            delay(delayMs);
        }
    }
    
    Serial.printf("takephotos: Capture complete. Success: %d/%d\n", successCount, count);
    return successCount == count;
}

int takephotos::getTotalPhotoCount() const {
    return photoCount;
}

void takephotos::showPhotoCount() {
    Serial.printf("takephotos: Total photos captured: %d\n", photoCount);
}

bool takephotos::writeFile(fs::FS &fs, const char *path, uint8_t *data, size_t len) {
    File file = fs.open(path, FILE_WRITE);
    if (!file) {
        Serial.printf("takephotos: Failed to open file for writing: %s\n", path);
        return false;
    }
    
    size_t written = file.write(data, len);
    file.close();
    
    return (written == len);
}

String takephotos::generateFileName() {
    char buffer[32];
    snprintf(buffer, sizeof(buffer), "/photo_%04d.jpg", photoCount + 1);
    return String(buffer);
}

#endif