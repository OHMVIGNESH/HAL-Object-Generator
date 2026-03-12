#ifndef SELFTEST_H
#define SELFTEST_H

#include "ActuatorNode.h"
#include <Wire.h>
#include <SPI.h>
#include <FS.h>
#include <SD.h>
#include <WiFi.h>
#include <driver/i2s.h>
#include <esp_ota_ops.h>
#include <esp_partition.h>
#include <esp_system.h>
#include <BLEDevice.h>
#include <BLEScan.h>
#include <BLEAdvertisedDevice.h>
#include <Adafruit_GFX.h>
#include <Adafruit_SSD1306.h>
#include <Adafruit_MCP23X17.h>
#include <Adafruit_BMP085.h>
#include <Adafruit_MPU6050.h>
#include <Adafruit_Sensor.h>
#include <Adafruit_MLX90614.h>
#include <Adafruit_PN532.h>
#include <RTClib.h>
#include <MAX30105.h>
#include <TinyGPSPlus.h>

/**
 * @brief XIAO ESP32-S3 factory partition self-test suite
 * Runs 19 hardware tests and displays results on OLED
 */
class SelfTest : public ActuatorNode {
public:
    static constexpr const char* basename = "selftest";

    enum TestResult {
        TEST_NONE = 0,
        TEST_PASS = 1,
        TEST_FAIL = 2,
        TEST_SKIP = 3
    };

    // Constructor
    SelfTest(int pin = 0);

    // Override base class methods
    bool init() override;
    void update() override;
    void reset() override;
    void turnOn() override;
    void turnOff() override;
    String getType() const override;

    // Test execution methods
    void runAllTests();
    bool isTestComplete() const;

private:
    // Pin definitions
    static const int I2C_SDA = 5;
    static const int I2C_SCL = 6;
    static const int BOOT_BUTTON = 0;
    static const int ECG_PIN = 4;
    static const int SD_CS_PIN = 21;
    static const int MIC_CLK_PIN = 42;
    static const int MIC_DATA_PIN = 41;
    static const int SPK_LRC_PIN = 0;  // D0
    static const int SPK_BCLK_PIN = 1; // D1
    static const int SPK_DOUT_PIN = 2; // D2
    static const int GPS_RX_PIN = 7;   // D7
    static const int GPS_TX_PIN = 6;   // D6
    static const int MCP_RELAY_PIN = 0;
    static const int MCP_BUTTON_PIN = 1;
    static const int MCP_LED_R = 13;
    static const int MCP_LED_G = 14;
    static const int MCP_LED_B = 15;

    // I2C addresses
    static const uint8_t OLED_I2C_ADDR = 0x3C;
    static const uint8_t MCP_I2C_ADDR = 0x21;
    static const uint8_t BMP180_I2C_ADDR = 0x77;
    static const uint8_t MPU6050_I2C_ADDR = 0x69;
    static const uint8_t MAX30102_I2C_ADDR = 0x57;
    static const uint8_t PN532_I2C_ADDR = 0x24;

    // Test constants
    static const int NUM_TESTS = 19;
    static const int SCREEN_WIDTH = 128;
    static const int SCREEN_HEIGHT = 32;
    static const int OLED_RESET = -1;

    // Timing constants
    static const int BOOT_DEBOUNCE_MS = 50;
    static const int RGB_COLOR_DURATION_MS = 800;
    static const int RELAY_ON_DURATION_MS = 1000;
    static const int RELAY_OFF_DURATION_MS = 500;
    static const int BUTTON_TIMEOUT_MS = 5000;
    static const int BUTTON_POLL_INTERVAL_MS = 50;
    static const int ECG_SAMPLE_COUNT = 200;
    static const int ECG_SAMPLE_INTERVAL_MS = 5;
    static const int ECG_AVG_MIN_VALID = 10;
    static const int ECG_AVG_MAX_VALID = 4080;
    static const int GPS_LISTEN_DURATION_MS = 5000;
    static const int GPS_MIN_CHARS = 10;
    static const int GPS_BAUD = 9600;
    static const int MIC_SAMPLE_RATE_HZ = 16000;
    static const int MIC_LISTEN_DURATION_MS = 3000;
    static const int MIC_DMA_BUF_COUNT = 8;
    static const int MIC_DMA_BUF_LEN = 256;
    static const int MIC_PEAK_THRESHOLD = 100;
    static const int SPEAKER_SAMPLE_RATE_HZ = 16000;
    static const int SPEAKER_DMA_BUF_COUNT = 8;
    static const int SPEAKER_DMA_BUF_LEN = 64;
    static const int SPEAKER_TONE_PLAY_BLOCKS = 50;
    static const int SPEAKER_TONE_VOLUME_PCT = 70;
    static const int SPEAKER_INTER_TONE_DELAY_MS = 100;
    static const int WIFI_SCAN_DISPLAY_MAX = 10;
    static const int BLE_SCAN_DURATION_S = 5;
    static const int BLE_SCAN_DISPLAY_MAX = 10;
    static const int BLE_SCAN_INTERVAL = 100;
    static const int BLE_SCAN_WINDOW = 99;
    static const uint32_t MAX30102_IR_FINGER_THRESHOLD = 50000;
    static const int BMP180_TEMP_MIN = -40;
    static const int BMP180_TEMP_MAX = 85;
    static const int MLX90614_AMBIENT_MIN = -20;
    static const int MLX90614_AMBIENT_MAX = 60;
    static const int RTC_YEAR_MIN_VALID = 2024;
    static const int SINE_WAVE_TABLE_SIZE = 256;
    static const int OLED_BOOT_TO_USER_DELAY_MS = 1500;
    static const int SUMMARY_TESTS_PER_PAGE = 6;

    // Hardware objects
    Adafruit_SSD1306 display;
    Adafruit_MCP23X17 mcp;
    Adafruit_BMP085 bmp;
    Adafruit_MPU6050 mpu;
    Adafruit_MLX90614 mlx;
    Adafruit_PN532 nfc;
    RTC_DS1307 rtc;
    MAX30105 pox;
    TinyGPSPlus gps;

    // Test results
    TestResult results[NUM_TESTS];
    bool testsComplete;
    int16_t sineWaveTable[SINE_WAVE_TABLE_SIZE];

    // Individual test methods
    TestResult testOLED();
    TestResult testI2CScan();
    TestResult testMCP23017();
    TestResult testRGBLED();
    TestResult testPushButton();
    TestResult testRelay();
    TestResult testBMP180();
    TestResult testMPU6050();
    TestResult testMAX30102();
    TestResult testMLX90614();
    TestResult testDS1307();
    TestResult testPN532();
    TestResult testECG();
    TestResult testGPS();
    TestResult testMicrophone();
    TestResult testSpeaker();
    TestResult testSDCard();
    TestResult testWiFi();
    TestResult testBLE();

    // Display and utility methods
    void showSummary();
    void displayTestResult(const char* testName, TestResult result);
    void bootToUserApp();
    void generateSineWaveTable();
    const char* resultToString(TestResult result);
};

#endif // SELFTEST_H