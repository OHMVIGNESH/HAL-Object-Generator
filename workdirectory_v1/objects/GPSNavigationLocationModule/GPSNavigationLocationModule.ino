#include <medgpt.h>

NodeManager nodeManager;
GPSNavigationLocationModule gpsModule(5, 6, 7, 8, -1, 0x3C);

void setup() {
  Serial.begin(115200);
  delay(1000);

  Serial.println("\n=== GPS Navigation & Location Module Test ===");
  Serial.println("Initializing GPS and OLED display...");

  nodeManager.registerNode(&gpsModule);

  if (nodeManager.initAll()) {
    Serial.println("✓ GPS Module initialized successfully");
  } else {
    Serial.println("✗ Initialization failed");
    return;
  }

  Serial.println("Waiting for GPS signal...");
  Serial.println("This may take a few minutes outdoors");
  Serial.println("---");
}

void loop() {
  nodeManager.updateAll();

  // Display current GPS status
  Serial.println("\n=== GPS Status ===");
  
  if (gpsModule.isLocationValid()) {
    Serial.println("✓ GPS Fix Acquired");
    
    Serial.print("Latitude: ");
    Serial.println(gpsModule.getLatitude(), 6);
    
    Serial.print("Longitude: ");
    Serial.println(gpsModule.getLongitude(), 6);
    
    Serial.print("Altitude: ");
    Serial.print(gpsModule.getAltitude());
    Serial.println(" m");
    
    Serial.print("Speed: ");
    Serial.print(gpsModule.getSpeed());
    Serial.println(" km/h");
  } else {
    Serial.println("⊗ Searching for satellites...");
  }
  
  Serial.print("Satellites: ");
  Serial.println(gpsModule.getSatellites());
  
  Serial.println("---");
  
  delay(2000);
}