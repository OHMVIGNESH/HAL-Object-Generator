#include <medgpt.h>

NodeManager nodeManager;
MIC mic;

void setup() {
  Serial.begin(115200);
  delay(1000);

  Serial.println("\n=== MIC Test ===");
  Serial.println("Initializing PDM microphone...");

  nodeManager.registerNode(&mic);

  if (nodeManager.initAll()) {
    Serial.println("✓ MIC initialized successfully");
  } else {
    Serial.println("✗ Initialization failed");
    return;
  }

  Serial.println("Starting audio level monitoring...");
  Serial.println("Speak into the microphone to see audio levels");
  Serial.println();
}

void loop() {
  nodeManager.updateAll();

  // Get and display current peak level
  int32_t peakLevel = mic.getPeakLevel();
  
  Serial.print("Peak Level: ");
  Serial.print(peakLevel);
  Serial.print(" | ");
  
  // Display visual bar representation
  mic.printLevelBar();
  
  // Clear peak for next reading
  mic.clearPeak();
  
  delay(100);
}