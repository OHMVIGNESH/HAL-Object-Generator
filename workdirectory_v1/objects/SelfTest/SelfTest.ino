#include <medgpt.h>

NodeManager nodeManager;
SelfTest selfTest(0);

void setup() {
  Serial.begin(115200);
  delay(1000);

  Serial.println("\n=== SelfTest Test ===");
  Serial.println("XIAO ESP32-S3 Factory Self-Test Suite");
  Serial.println("Initializing...");

  nodeManager.registerNode(&selfTest);

  if (nodeManager.initAll()) {
    Serial.println("✓ SelfTest initialized successfully");
  } else {
    Serial.println("✗ Initialization failed");
    return;
  }

  Serial.println("\n=== Starting Hardware Self-Test ===");
  Serial.println("This will test 19 hardware components");
  Serial.println("Results will be displayed on OLED and Serial Monitor\n");
}

void loop() {
  nodeManager.updateAll();

  // Check if tests are not yet complete, run them
  if (!selfTest.isTestComplete()) {
    Serial.println("Running all hardware tests...");
    Serial.println("Please wait for test completion...\n");
    
    selfTest.runAllTests();
    
    Serial.println("\n=== Test Suite Complete ===");
    Serial.println("Check OLED display for detailed results");
    Serial.println("Test summary should now be displayed\n");
    
    delay(2000);
  } else {
    Serial.println("All tests completed. Results displayed on OLED.");
    Serial.println("Reset device to run tests again.");
    delay(5000);
  }
}