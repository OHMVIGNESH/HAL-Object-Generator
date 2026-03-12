#include <medgpt.h>

NodeManager nodeManager;
DHT22 dht22(2);

void setup() {
  Serial.begin(115200);
  delay(1000);

  Serial.println("\n=== DHT22 Temperature & Humidity Sensor Test ===");
  Serial.println("Initializing...");

  nodeManager.registerNode(&dht22);

  if (nodeManager.initAll()) {
    Serial.println("✓ DHT22 initialized successfully");
  } else {
    Serial.println("✗ Initialization failed");
    return;
  }

  Serial.println("Starting sensor readings...");
  Serial.println("Note: DHT22 requires 2 seconds between reads");
}

void loop() {
  nodeManager.updateAll();

  // Read temperature
  float temperature = dht22.readTemperature();
  Serial.print("Temperature: ");
  Serial.print(temperature);
  Serial.println(" °C");

  // Read humidity
  float humidity = dht22.readHumidity();
  Serial.print("Humidity: ");
  Serial.print(humidity);
  Serial.println(" %");

  // Get raw value
  int rawValue = dht22.getRawValue();
  Serial.print("Raw Value: ");
  Serial.println(rawValue);

  // Get sensor type
  Serial.print("Sensor Type: ");
  Serial.println(dht22.getType());

  Serial.println("---");

  delay(2000);
}