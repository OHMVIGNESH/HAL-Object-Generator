#include <medgpt.h>

NodeManager nodeManager;
temp tempSensor(5, 6);

void setup() {
  Serial.begin(115200);
  delay(1000);

  Serial.println("\n=== MLX90614 IR Temperature Sensor Test ===");
  Serial.println("Initializing...");

  nodeManager.registerNode(&tempSensor);

  if (nodeManager.initAll()) {
    Serial.println("✓ Temperature sensor initialized successfully");
  } else {
    Serial.println("✗ Initialization failed");
    return;
  }

  Serial.println("Starting temperature readings...");
  Serial.println("---");
}

void loop() {
  nodeManager.updateAll();

  // Read ambient temperature
  float ambientC = tempSensor.readAmbientTempC();
  float ambientF = tempSensor.readAmbientTempF();
  
  Serial.print("Ambient Temperature: ");
  Serial.print(ambientC);
  Serial.print(" °C / ");
  Serial.print(ambientF);
  Serial.println(" °F");

  // Read object temperature
  float objectC = tempSensor.readObjectTempC();
  float objectF = tempSensor.readObjectTempF();
  
  Serial.print("Object Temperature:  ");
  Serial.print(objectC);
  Serial.print(" °C / ");
  Serial.print(objectF);
  Serial.println(" °F");

  // Read emissivity setting
  float emissivity = tempSensor.readEmissivity();
  Serial.print("Emissivity: ");
  Serial.println(emissivity);

  // Show raw value
  int rawValue = tempSensor.getRawValue();
  Serial.print("Raw Value: ");
  Serial.println(rawValue);

  Serial.println("---");
  delay(2000);
}