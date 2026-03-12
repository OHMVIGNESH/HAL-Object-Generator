#include <medgpt.h>

NodeManager nodeManager;
bpm180 bmp180Sensor(5, 6);

void setup() {
  Serial.begin(115200);
  delay(1000);

  Serial.println("\n=== BMP180 Sensor Test ===");
  Serial.println("Initializing...");

  nodeManager.registerNode(&bmp180Sensor);

  if (nodeManager.initAll()) {
    Serial.println("✓ BMP180 initialized successfully");
  } else {
    Serial.println("✗ Initialization failed");
    return;
  }

  Serial.println("Starting sensor readings...");
}

void loop() {
  nodeManager.updateAll();

  // Read temperature
  float temperature = bmp180Sensor.readTemperature();
  Serial.print("Temperature: ");
  Serial.print(temperature);
  Serial.println(" °C");

  // Read pressure in Pascals
  int32_t pressure = bmp180Sensor.readPressure();
  Serial.print("Pressure: ");
  Serial.print(pressure);
  Serial.println(" Pa");

  // Read pressure in hPa
  float pressureHPa = bmp180Sensor.readPressureHPa();
  Serial.print("Pressure: ");
  Serial.print(pressureHPa);
  Serial.println(" hPa");

  // Read altitude
  float altitude = bmp180Sensor.readAltitude();
  Serial.print("Altitude: ");
  Serial.print(altitude);
  Serial.println(" m");

  // Read real altitude
  float realAltitude = bmp180Sensor.readRealAltitude();
  Serial.print("Real Altitude: ");
  Serial.print(realAltitude);
  Serial.println(" m");

  Serial.println("---");

  delay(2000);
}