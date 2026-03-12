#include <medgpt.h>

NodeManager nodeManager;
spo2 spo2Sensor(5, 6);

void setup() {
  Serial.begin(115200);
  delay(1000);

  Serial.println("\n=== SPO2 Heart Rate & Oxygen Sensor Test ===");
  Serial.println("Initializing MAX30102...");

  nodeManager.registerNode(&spo2Sensor);

  if (nodeManager.initAll()) {
    Serial.println("✓ SPO2 sensor initialized successfully");
  } else {
    Serial.println("✗ Initialization failed");
    Serial.println("Check I2C connections (SDA=5, SCL=6)");
    return;
  }

  Serial.println("Place your finger on the sensor...");
  Serial.println("Starting measurements...");
}

void loop() {
  nodeManager.updateAll();

  // Check if finger is detected
  if (spo2Sensor.isFingerDetected()) {
    Serial.println("--- Finger Detected ---");
    
    // Display IR value (signal strength)
    Serial.print("IR Signal: ");
    Serial.println(spo2Sensor.getIRValue());

    // Display heart rate if valid
    if (spo2Sensor.isValidHeartRate()) {
      Serial.print("Heart Rate: ");
      Serial.print(spo2Sensor.getHeartRate());
      Serial.println(" BPM");
    } else {
      Serial.println("Heart Rate: Calculating...");
    }

    // Display SpO2 if valid
    if (spo2Sensor.isValidSpO2()) {
      Serial.print("SpO2: ");
      Serial.print(spo2Sensor.getSpO2());
      Serial.println(" %");
    } else {
      Serial.println("SpO2: Calculating...");
    }

    Serial.println("---");
  } else {
    Serial.println("No finger detected - place finger on sensor");
  }

  delay(2000);
}