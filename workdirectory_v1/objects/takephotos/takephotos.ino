#include <medgpt.h>

NodeManager nodeManager;
takephotos cameraModule;

void setup() {
  Serial.begin(115200);
  delay(1000);

  Serial.println("\n=== takephotos Test ===");
  Serial.println("Initializing camera and SD card...");

  nodeManager.registerNode(&cameraModule);

  if (nodeManager.initAll()) {
    Serial.println("✓ takephotos initialized successfully");
  } else {
    Serial.println("✗ Initialization failed");
    Serial.println("Check camera and SD card connections");
    return;
  }

  Serial.println("Camera ready. Starting test sequence...");
  Serial.println("\nCommands available:");
  Serial.println("- Single photo capture test");
  Serial.println("- Multiple photo burst test");
  Serial.println("- Photo count display");
}

void loop() {
  nodeManager.updateAll();

  // Display current photo count
  Serial.print("\nCurrent photo count: ");
  Serial.println(cameraModule.getTotalPhotoCount());
  cameraModule.showPhotoCount();

  // Test 1: Capture single photo
  Serial.println("\n[Test 1] Capturing single photo...");
  if (cameraModule.capturePhoto()) {
    Serial.println("✓ Photo captured successfully");
  } else {
    Serial.println("✗ Photo capture failed");
  }
  delay(2000);

  // Test 2: Capture multiple photos
  Serial.println("\n[Test 2] Capturing 3 photos with 1 second delay...");
  if (cameraModule.captureMultiple(3, 1000)) {
    Serial.println("✓ All photos captured successfully");
  } else {
    Serial.println("✗ Multiple photo capture failed");
  }
  delay(2000);

  // Display final count
  Serial.print("\nTotal photos captured: ");
  Serial.println(cameraModule.getTotalPhotoCount());
  
  Serial.println("\n--- Waiting 5 seconds before next test cycle ---\n");
  delay(5000);
}