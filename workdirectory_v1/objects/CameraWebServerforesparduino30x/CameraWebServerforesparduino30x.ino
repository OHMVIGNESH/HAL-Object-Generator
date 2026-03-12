#include <medgpt.h>

NodeManager nodeManager;

// WiFi credentials - CHANGE THESE TO YOUR NETWORK
const char* ssid = "YOUR_WIFI_SSID";
const char* password = "YOUR_WIFI_PASSWORD";

CameraWebServerforesparduino30x cameraServer(ssid, password);

void setup() {
  Serial.begin(115200);
  delay(1000);

  Serial.println("\n=== CameraWebServerforesparduino30x Test ===");
  Serial.println("WiFi Camera Web Server for XIAO ESP32-S3");
  Serial.println("Initializing...");

  nodeManager.registerNode(&cameraServer);

  if (nodeManager.initAll()) {
    Serial.println("✓ Camera Web Server initialized successfully");
  } else {
    Serial.println("✗ Initialization failed");
    Serial.println("Check camera connections and WiFi credentials");
    return;
  }

  // Configure camera settings
  Serial.println("Configuring camera settings...");
  cameraServer.setFrameSize(FRAMESIZE_SVGA);  // 800x600
  cameraServer.setJpegQuality(10);  // 0-63, lower is higher quality
  cameraServer.setBrightness(0);  // -2 to 2
  cameraServer.setSaturation(0);  // -2 to 2
  cameraServer.setVFlip(false);  // Set true if image is upside down

  // Start the web server
  Serial.println("Starting camera server...");
  if (cameraServer.startServer()) {
    Serial.println("✓ Camera server started successfully");
    Serial.print("Camera ready! Use 'http://");
    Serial.print(cameraServer.getIPAddress());
    Serial.println("' to connect");
  } else {
    Serial.println("✗ Failed to start camera server");
    return;
  }

  Serial.println("=== Setup Complete ===");
  Serial.println("Camera is streaming and ready to use");
}

void loop() {
  nodeManager.updateAll();

  // Check connection status
  static unsigned long lastCheck = 0;
  if (millis() - lastCheck > 10000) {  // Check every 10 seconds
    lastCheck = millis();
    
    if (cameraServer.isConnected()) {
      Serial.println("✓ WiFi connected");
      Serial.print("IP Address: ");
      Serial.println(cameraServer.getIPAddress());
      Serial.println("Camera server is running and accessible");
    } else {
      Serial.println("✗ WiFi disconnected - attempting to reconnect");
    }
    
    Serial.println("---");
  }

  // Demonstrate camera adjustments every 30 seconds
  static unsigned long lastAdjust = 0;
  static int adjustStep = 0;
  if (millis() - lastAdjust > 30000) {
    lastAdjust = millis();
    
    switch (adjustStep) {
      case 0:
        Serial.println("Adjusting brightness to +1");
        cameraServer.setBrightness(1);
        break;
      case 1:
        Serial.println("Adjusting saturation to +1");
        cameraServer.setSaturation(1);
        break;
      case 2:
        Serial.println("Resetting brightness and saturation to 0");
        cameraServer.setBrightness(0);
        cameraServer.setSaturation(0);
        break;
    }
    
    adjustStep = (adjustStep + 1) % 3;
  }

  delay(100);  // Small delay to prevent overwhelming the serial output
}