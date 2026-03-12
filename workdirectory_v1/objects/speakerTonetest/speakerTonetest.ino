#include <medgpt.h>

NodeManager nodeManager;
speakerTonetest speaker(D0, D1, D2);

void setup() {
  Serial.begin(115200);
  delay(1000);

  Serial.println("\n=== speakerTonetest Test ===");
  Serial.println("Initializing I2S speaker with MAX98357A...");

  nodeManager.registerNode(&speaker);

  if (nodeManager.initAll()) {
    Serial.println("✓ Speaker initialized successfully");
  } else {
    Serial.println("✗ Initialization failed");
    return;
  }

  Serial.println("Starting tone test...");
  speaker.printHelp();
}

void loop() {
  nodeManager.updateAll();

  // Test different musical notes
  Serial.println("\nPlaying C4 (261 Hz)");
  speaker.setPresetC4();
  speaker.playTone();
  delay(1000);

  Serial.println("Playing E4 (329 Hz)");
  speaker.setPresetE4();
  speaker.playTone();
  delay(1000);

  Serial.println("Playing G4 (392 Hz)");
  speaker.setPresetG4();
  speaker.playTone();
  delay(1000);

  Serial.println("Playing C5 (523 Hz)");
  speaker.setPresetC5();
  speaker.playTone();
  delay(1000);

  // Test volume control
  Serial.println("\nTesting volume control at 440 Hz");
  speaker.setFrequency(440);
  
  Serial.println("Volume: 30%");
  speaker.setVolume(30);
  speaker.playTone();
  delay(1000);

  Serial.println("Volume: 60%");
  speaker.setVolume(60);
  speaker.playTone();
  delay(1000);

  Serial.println("Volume: 100%");
  speaker.setVolume(100);
  speaker.playTone();
  delay(1000);

  Serial.print("Current frequency: ");
  Serial.print(speaker.getCurrentFrequency());
  Serial.println(" Hz");
  Serial.print("Current volume: ");
  Serial.print(speaker.getCurrentVolume());
  Serial.println("%");
  Serial.println("---");

  delay(2000);
}