#include <medgpt.h>

NodeManager nodeManager;
WiFiConnection wifiConnection("YourSSID", "YourPassword");

void setup() {
  Serial.begin(115200);
  delay(1000);

  Serial.println("\n=== WiFiConnection Test ===");
  Serial.println("Initializing...");

  nodeManager.registerNode(&wifiConnection);

  if (nodeManager.initAll()) {
    Serial.println("✓ WiFiConnection initialized successfully");
  } else {
    Serial.println("✗ Initialization failed");
    return;
  }

  Serial.println("Starting WiFi connection test...");
  Serial.print("Connecting to: ");
  Serial.println(wifiConnection.getSSID());
}

void loop() {
  nodeManager.updateAll();

  if (wifiConnection.isConnected()) {
    Serial.println("\n✓ WiFi Connected!");
    
    Serial.print("Local IP: ");
    Serial.println(wifiConnection.getLocalIP());
    
    Serial.print("MAC Address: ");
    Serial.println(wifiConnection.getMACAddress());
    
    Serial.print("Signal Strength (RSSI): ");
    Serial.print(wifiConnection.getSignalStrength());
    Serial.println(" dBm");
    
    Serial.print("Connection Quality: ");
    Serial.print(wifiConnection.getQuality());
    Serial.println("%");
    
    Serial.print("Mode: ");
    if (wifiConnection.isSTAMode()) {
      Serial.println("Station (STA)");
    } else if (wifiConnection.isAPMode()) {
      Serial.println("Access Point (AP)");
      Serial.print("Connected Clients: ");
      Serial.println(wifiConnection.getConnectedClients());
    }
    
  } else {
    Serial.println("✗ WiFi not connected. Attempting to connect...");
    wifiConnection.connect();
  }

  Serial.println("---");
  delay(5000);
}