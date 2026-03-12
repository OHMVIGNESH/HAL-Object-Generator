#include "medgpt_config.h"
#ifdef MEDGPT_SELFTEST

#include "SelfTest.h"
#include <HardwareSerial.h>

SelfTest::SelfTest(int pin)
    : ActuatorNode(basename, pin),
      display(SCREEN_WIDTH, SCREEN_HEIGHT, &Wire, OLED_RESET),
      testsComplete(false) {
    for (int i = 0; i < NUM_TESTS; i++) {
        results[i] = TEST_NONE;
    }
}

bool SelfTest::init() {
    Serial.begin(115200);
    delay(100);
    Serial.println("SelfTest: Factory self-test suite initializing...");

    // Configure boot button
    pinMode(BOOT_BUTTON, INPUT_PULLUP);

    // Initialize I2C
    Wire.begin(I2C_SDA, I2C_SCL);
    delay(100);

    // Query OTA partition
    const esp_partition_t* partition = esp_ota_get_running_partition();
    if (partition) {
        Serial.print("SelfTest: Running from partition: ");
        Serial.println(partition->label);
    }

    // Generate sine wave table for speaker test
    generateSineWaveTable();

    Serial.println("SelfTest: Initialization complete");
    return true;
}

void SelfTest::update() {
    updateTimestamp();
}

void SelfTest::reset() {
    for (int i = 0; i < NUM_TESTS; i++) {
        results[i] = TEST_NONE;
    }
    testsComplete = false;
}

void SelfTest::turnOn() {
    runAllTests();
}

void SelfTest::turnOff() {
    reset();
}

String SelfTest::getType() const {
    return "SelfTest";
}

void SelfTest::runAllTests() {
    Serial.println("\n========== FACTORY SELF-TEST START ==========\n");

    int testIndex = 0;
    results[testIndex++] = testOLED();
    results[testIndex++] = testI2CScan();
    results[testIndex++] = testMCP23017();
    results[testIndex++] = testRGBLED();
    results[testIndex++] = testPushButton();
    results[testIndex++] = testRelay();
    results[testIndex++] = testBMP180();
    results[testIndex++] = testMPU6050();
    results[testIndex++] = testMAX30102();
    results[testIndex++] = testMLX90614();
    results[testIndex++] = testDS1307();
    results[testIndex++] = testPN532();
    results[testIndex++] = testECG();
    results[testIndex++] = testGPS();
    results[testIndex++] = testMicrophone();
    results[testIndex++] = testSpeaker();
    results[testIndex++] = testSDCard();
    results[testIndex++] = testWiFi();
    results[testIndex++] = testBLE();

    showSummary();
    testsComplete = true;

    Serial.println("\n========== FACTORY SELF-TEST COMPLETE ==========\n");

    // Boot to user app
    bootToUserApp();
}

bool SelfTest::isTestComplete() const {
    return testsComplete;
}

SelfTest::TestResult SelfTest::testOLED() {
    Serial.print("Test 1/19: OLED Display... ");
    displayTestResult("OLED", TEST_NONE);

    if (!display.begin(SSD1306_SWITCHCAPVCC, OLED_I2C_ADDR)) {
        Serial.println("FAIL");
        return TEST_FAIL;
    }

    display.clearDisplay();
    display.setTextSize(1);
    display.setTextColor(SSD1306_WHITE);
    display.setCursor(0, 0);
    display.println("OLED OK");
    display.display();

    Serial.println("PASS");
    return TEST_PASS;
}

SelfTest::TestResult SelfTest::testI2CScan() {
    Serial.print("Test 2/19: I2C Bus Scan... ");
    displayTestResult("I2C Scan", TEST_NONE);

    int deviceCount = 0;
    for (uint8_t addr = 1; addr < 127; addr++) {
        Wire.beginTransmission(addr);
        if (Wire.endTransmission() == 0) {
            deviceCount++;
        }
    }

    if (deviceCount > 0) {
        Serial.print("PASS (");
        Serial.print(deviceCount);
        Serial.println(" devices found)");
        return TEST_PASS;
    }

    Serial.println("FAIL");
    return TEST_FAIL;
}

SelfTest::TestResult SelfTest::testMCP23017() {
    Serial.print("Test 3/19: MCP23017 GPIO Expander... ");
    displayTestResult("MCP23017", TEST_NONE);

    if (!mcp.begin_I2C(MCP_I2C_ADDR)) {
        Serial.println("FAIL");
        return TEST_FAIL;
    }

    Serial.println("PASS");
    return TEST_PASS;
}

SelfTest::TestResult SelfTest::testRGBLED() {
    Serial.print("Test 4/19: RGB LED... ");
    displayTestResult("RGB LED", TEST_NONE);

    mcp.pinMode(MCP_LED_R, OUTPUT);
    mcp.pinMode(MCP_LED_G, OUTPUT);
    mcp.pinMode(MCP_LED_B, OUTPUT);

    // Test Red
    mcp.digitalWrite(MCP_LED_R, LOW);
    mcp.digitalWrite(MCP_LED_G, HIGH);
    mcp.digitalWrite(MCP_LED_B, HIGH);
    delay(RGB_COLOR_DURATION_MS);

    // Test Green
    mcp.digitalWrite(MCP_LED_R, HIGH);
    mcp.digitalWrite(MCP_LED_G, LOW);
    mcp.digitalWrite(MCP_LED_B, HIGH);
    delay(RGB_COLOR_DURATION_MS);

    // Test Blue
    mcp.digitalWrite(MCP_LED_R, HIGH);
    mcp.digitalWrite(MCP_LED_G, HIGH);
    mcp.digitalWrite(MCP_LED_B, LOW);
    delay(RGB_COLOR_DURATION_MS);

    // Turn off
    mcp.digitalWrite(MCP_LED_R, HIGH);
    mcp.digitalWrite(MCP_LED_G, HIGH);
    mcp.digitalWrite(MCP_LED_B, HIGH);

    Serial.println("PASS");
    return TEST_PASS;
}

SelfTest::TestResult SelfTest::testPushButton() {
    Serial.print("Test 5/19: Push Button (press within 5s)... ");
    displayTestResult("Button", TEST_NONE);

    mcp.pinMode(MCP_BUTTON_PIN, INPUT_PULLUP);

    unsigned long startTime = millis();
    while (millis() - startTime < BUTTON_TIMEOUT_MS)