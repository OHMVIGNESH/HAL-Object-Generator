#include <medgpt.h>

NodeManager nodeManager;
ContactlessIRTemperatureSensor irTempSensor(8, 9);

void setup() {
  Serial.begin(115200);
  delay(1000);

  Serial.println("\n=== ContactlessIRTemperatureSensor Test ===");
  Serial.println("Initializing MLX90614 IR Temperature Sensor...");

  nodeManager.registerNode(&irTempSensor);

  if (nodeManager.initAll()) {
    Serial.println("✓ ContactlessIRTemperatureSensor initialized successfully");
  } else {
    Serial.println("✗ Initialization failed");
    return;
  }

  Serial.println("Starting temperature measurements...");
  Serial.println("SDA Pin: 8, SCL Pin: 9");
  Serial.println();
}

void loop() {
  nodeManager.updateAll();

  // Read ambient temperature
  float ambientC = irTempSensor.readAmbientTempC();
  float ambientF = irTempSensor.readAmbientTempF();
  
  Serial.println("--- Temperature Reading ---");
  Serial.print("Ambient Temperature: ");
  Serial.print(ambientC);
  Serial.print(" °C / ");
  Serial.print(ambientF);
  Serial.println(" °F");

  // Read object temperature
  float objectC = irTempSensor.readObjectTempC();
  float objectF = irTempSensor.readObjectTempF();
  
  Serial.print("Object Temperature:  ");
  Serial.print(objectC);
  Serial.print(" °C / ");
  Serial.print(objectF);
  Serial.println(" °F");

  // Read emissivity
  float emissivity = irTempSensor.readEmissivity();
  Serial.print("Emissivity:          ");
  Serial.println(emissivity);

  // Get raw value
  int rawValue = irTempSensor.getRawValue();
  Serial.print("Raw Value:           ");
  Serial.println(rawValue);

  Serial.println();
  delay(2000);
}