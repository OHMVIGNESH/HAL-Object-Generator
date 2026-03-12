#include <medgpt.h>

NodeManager nodeManager;
PulseOximeterHeartRateMonitor pulseOximeter(5, 6);

void setup() {
  Serial.begin(115200);
  delay(1000);

  Serial.println("\n=== PulseOximeterHeartRateMonitor Test ===");
  Serial.println("Initializing MAX30102 sensor...");

  nodeManager.registerNode(&pulseOximeter);

  if (nodeManager.initAll()) {
    Serial.println("✓ Pulse Oximeter initialized successfully");
  } else {
    Serial.println("✗ Initialization failed");
    Serial.println("Check I2C connections (SDA=5, SCL=6)");
    return;
  }

  Serial.println("Place your finger on the sensor...");
  Serial.println("Starting measurements...\n");
}

void loop() {
  nodeManager.updateAll();

  // Check if finger is detected
  if (pulseOximeter.isFingerDetected()) {
    Serial.println("Finger detected!");
    
    // Get IR value (raw sensor data)
    uint32_t irValue = pulseOximeter.getIRValue();
    Serial.print("IR Value: ");
    Serial.println(irValue);

    // Get heart rate
    if (pulseOximeter.isHeartRateValid()) {
      float heartRate = pulseOximeter.getHeartRate();
      Serial.print("Heart Rate: ");
      Serial.print(heartRate);
      Serial.println(" BPM");
    } else {
      Serial.println("Heart Rate: Calculating...");
    }

    // Get SpO2 (blood oxygen saturation)
    if (pulseOximeter.isSpO2Valid()) {
      float spo2 = pulseOximeter.getSpO2();
      Serial.print("SpO2: ");
      Serial.print(spo2);
      Serial.println(" %");
    } else {
      Serial.println("SpO2: Calculating...");
    }

    Serial.println("---");
  } else {
    Serial.println("No finger detected. Please place finger on sensor.");
    Serial.println("---");
  }

  delay(2000);
}