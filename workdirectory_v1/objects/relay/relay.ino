#include <medgpt.h>

NodeManager nodeManager;
relay relayComponent(5, 6, 0x21, 0);

void setup() {
  Serial.begin(115200);
  delay(1000);

  Serial.println("\n=== Relay Test ===");
  Serial.println("Initializing...");

  nodeManager.registerNode(&relayComponent);

  if (nodeManager.initAll()) {
    Serial.println("✓ Relay initialized successfully");
  } else {
    Serial.println("✗ Initialization failed");
    return;
  }

  Serial.println("Starting relay test...");
}

void loop() {
  nodeManager.updateAll();

  // Test turning relay ON
  Serial.println("Turning relay ON");
  relayComponent.turnOn();
  Serial.print("Relay state: ");
  Serial.println(relayComponent.getState() ? "ON" : "OFF");
  delay(2000);

  // Test turning relay OFF
  Serial.println("Turning relay OFF");
  relayComponent.turnOff();
  Serial.print("Relay state: ");
  Serial.println(relayComponent.getState() ? "ON" : "OFF");
  delay(2000);

  // Test toggle functionality
  Serial.println("Toggling relay");
  relayComponent.toggle();
  Serial.print("Relay state: ");
  Serial.println(relayComponent.getState() ? "ON" : "OFF");
  delay(2000);

  Serial.println("Toggling relay again");
  relayComponent.toggle();
  Serial.print("Relay state: ");
  Serial.println(relayComponent.getState() ? "ON" : "OFF");
  Serial.println("---");
  delay(2000);
}