#include <medgpt.h>

NodeManager nodeManager;
I2SAudioSpeakerAmplifier speaker(7, 6, 5);

void setup() {
  Serial.begin(115200);
  delay(1000);

  Serial.println("\n=== I2SAudioSpeakerAmplifier Test ===");
  Serial.println("Initializing...");

  nodeManager.registerNode(&speaker);

  if (nodeManager.initAll()) {
    Serial.println("✓ I2SAudioSpeakerAmplifier initialized successfully");
  } else {
    Serial.println("✗ Initialization failed");
    return;
  }

  Serial.println("Starting audio test...");
  speaker.printHelp();
}

void loop() {
  nodeManager.updateAll();

  // Test preset tones
  Serial.println("\nPlaying preset C4 (261 Hz)");
  speaker.setPresetC4();
  speaker.playTone();
  Serial.print("Current frequency: ");
  Serial.print(speaker.getFrequency());
  Serial.println(" Hz");
  delay(2000);

  Serial.println("\nPlaying preset E4 (329 Hz)");
  speaker.setPresetE4();
  speaker.playTone();
  Serial.print("Current frequency: ");
  Serial.print(speaker.getFrequency());
  Serial.println(" Hz");
  delay(2000);

  Serial.println("\nPlaying preset G4 (392 Hz)");
  speaker.setPresetG4();
  speaker.playTone();
  Serial.print("Current frequency: ");
  Serial.print(speaker.getFrequency());
  Serial.println(" Hz");
  delay(2000);

  Serial.println("\nPlaying preset A5 (880 Hz)");
  speaker.setPresetA5();
  speaker.playTone();
  Serial.print("Current frequency: ");
  Serial.print(speaker.getFrequency());
  Serial.println(" Hz");
  delay(2000);

  // Test volume changes
  Serial.println("\nTesting volume control at 440 Hz");
  speaker.setFrequency(440);
  
  Serial.println("Volume: 50%");
  speaker.setVolume(50);
  speaker.playTone();
  Serial.print("Current volume: ");
  Serial.print(speaker.getVolume());
  Serial.println("%");
  delay(1500);

  Serial.println("Volume: 100%");
  speaker.setVolume(100);
  speaker.playTone();
  Serial.print("Current volume: ");
  Serial.print(speaker.getVolume());
  Serial.println("%");
  delay(1500);

  Serial.println("---");
  delay(2000);
}