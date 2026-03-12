#include <medgpt.h>

NodeManager nodeManager;
PDMMEMSMicrophone pdmMic(42, 41);

void setup() {
  Serial.begin(115200);
  delay(1000);

  Serial.println("\n=== PDM MEMS Microphone Test ===");
  Serial.println("Initializing...");
  Serial.println("PDM CLK Pin: 42");
  Serial.println("PDM DATA Pin: 41");

  nodeManager.registerNode(&pdmMic);

  if (nodeManager.initAll()) {
    Serial.println("✓ PDM Microphone initialized successfully");
  } else {
    Serial.println("✗ Initialization failed");
    return;
  }

  Serial.println("Starting audio level monitoring...");
  Serial.println("Speak or make sounds near the microphone");
  Serial.println();
}

void loop() {
  nodeManager.updateAll();

  // Get audio levels
  int rawValue = pdmMic.getRawValue();
  int peakLevel = pdmMic.getPeakLevel();
  int scaledLevel = pdmMic.getScaledLevel();

  // Print audio level information
  Serial.print("Raw Value: ");
  Serial.print(rawValue);
  Serial.print(" | Peak Level: ");
  Serial.print(peakLevel);
  Serial.print(" | Scaled (0-100): ");
  Serial.print(scaledLevel);
  Serial.print(" | ");

  // Print visual level bar
  pdmMic.printLevelBar();

  delay(100);
}