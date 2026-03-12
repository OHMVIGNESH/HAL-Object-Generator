#include <medgpt.h>

NodeManager nodeManager;
gps gpsModule(5, 6, -1, 7, 8);

void setup() {
  Serial.begin(115200);
  delay(1000);

  Serial.println("\n=== GPS Navigation Module Test ===");
  Serial.println("Initializing GPS with NEO-6M and SSD1306 OLED...");

  nodeManager.registerNode(&gpsModule);

  if (nodeManager.initAll()) {
    Serial.println("✓ GPS module initialized successfully");
    Serial.println("✓ OLED display ready");
    Serial.println("Waiting for GPS fix (this may take a few minutes outdoors)...");
  } else {
    Serial.println("✗ Initialization failed");
    return;
  }

  Serial.println("Starting GPS test...");
  Serial.println("---");
}

void loop() {
  nodeManager.updateAll();

  // Display GPS location information
  if (gpsModule.isLocationValid()) {
    Serial.println("GPS Fix Acquired!");
    Serial.print("Latitude: ");
    Serial.println(gpsModule.getLatitude(), 6);
    Serial.print("Longitude: ");
    Serial.println(gpsModule.getLongitude(), 6);
    Serial.print("Altitude: ");
    Serial.print(gpsModule.getAltitude(), 1);
    Serial.println(" m");
    Serial.print("Speed: ");
    Serial.print(gpsModule.getSpeed(), 1);
    Serial.println(" km/h");
    Serial.print("Satellites: ");
    Serial.println(gpsModule.getSatellites());
  } else {
    Serial.println("Waiting for GPS fix...");
    Serial.print("Satellites visible: ");
    Serial.println(gpsModule.getSatellites());
  }

  // Display time information
  if (gpsModule.isDateTimeValid()) {
    Serial.print("GPS Time: ");
    Serial.print(gpsModule.getHour());
    Serial.print(":");
    Serial.print(gpsModule.getMinute());
    Serial.print(":");
    Serial.println(gpsModule.getSecond());
  }

  Serial.println("---");
  
  // Cycle display mode every 5 seconds
  static unsigned long lastModeSwitch = 0;
  if (millis() - lastModeSwitch > 5000) {
    gpsModule.cycleDisplayMode();
    Serial.println("Display mode cycled");
    lastModeSwitch = millis();
  }

  delay(2000);
}