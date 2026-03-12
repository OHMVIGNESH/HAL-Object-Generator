#include <medgpt.h>

NodeManager nodeManager;
rgb rgbLed(5, 6, 0x21, 13, 14, 15);

void setup() {
  Serial.begin(115200);
  delay(1000);

  Serial.println("\n=== RGB LED Test ===");
  Serial.println("Initializing...");

  nodeManager.registerNode(&rgbLed);

  if (nodeManager.initAll()) {
    Serial.println("✓ RGB LED initialized successfully");
  } else {
    Serial.println("✗ Initialization failed");
    return;
  }

  Serial.println("Starting test...");
}

void loop() {
  nodeManager.updateAll();

  // Test individual colors
  Serial.println("Setting color to RED");
  rgbLed.setRed();
  Serial.print("Current color: ");
  Serial.println(rgbLed.getCurrentColor());
  delay(2000);

  Serial.println("Setting color to GREEN");
  rgbLed.setGreen();
  Serial.print("Current color: ");
  Serial.println(rgbLed.getCurrentColor());
  delay(2000);

  Serial.println("Setting color to BLUE");
  rgbLed.setBlue();
  Serial.print("Current color: ");
  Serial.println(rgbLed.getCurrentColor());
  delay(2000);

  Serial.println("Turning OFF");
  rgbLed.turnOff();
  Serial.print("Current color: ");
  Serial.println(rgbLed.getCurrentColor());
  delay(2000);

  // Test color cycling
  Serial.println("--- Cycling through colors ---");
  for (int i = 0; i < 4; i++) {
    rgbLed.cycleColors();
    Serial.print("Cycled to: ");
    Serial.println(rgbLed.getCurrentColor());
    delay(1500);
  }

  Serial.println("---");
  delay(1000);
}