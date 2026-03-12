#include <medgpt.h>

NodeManager nodeManager;
imu imuSensor(0x69);

void setup() {
  Serial.begin(115200);
  delay(1000);

  Serial.println("\n=== IMU (MPU6050) Test ===");
  Serial.println("Initializing...");

  nodeManager.registerNode(&imuSensor);

  if (nodeManager.initAll()) {
    Serial.println("✓ IMU initialized successfully");
  } else {
    Serial.println("✗ Initialization failed");
    return;
  }

  Serial.println("Starting test...");
  Serial.println("Reading accelerometer, gyroscope, and temperature data...\n");
}

void loop() {
  nodeManager.updateAll();

  // Display acceleration data (m/s^2)
  Serial.println("--- Accelerometer (m/s^2) ---");
  Serial.print("X: ");
  Serial.print(imuSensor.getAccelerationX(), 2);
  Serial.print(" | Y: ");
  Serial.print(imuSensor.getAccelerationY(), 2);
  Serial.print(" | Z: ");
  Serial.println(imuSensor.getAccelerationZ(), 2);

  // Display gyroscope data (rad/s)
  Serial.println("--- Gyroscope (rad/s) ---");
  Serial.print("X: ");
  Serial.print(imuSensor.getGyroX(), 2);
  Serial.print(" | Y: ");
  Serial.print(imuSensor.getGyroY(), 2);
  Serial.print(" | Z: ");
  Serial.println(imuSensor.getGyroZ(), 2);

  // Display temperature
  Serial.print("--- Temperature: ");
  Serial.print(imuSensor.getTemperature(), 1);
  Serial.println(" °C ---");

  // Display raw value
  Serial.print("Raw Value: ");
  Serial.println(imuSensor.getRawValue());

  Serial.println("========================================\n");

  delay(1000);
}