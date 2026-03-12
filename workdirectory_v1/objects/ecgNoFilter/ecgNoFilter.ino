#include <medgpt.h>

NodeManager nodeManager;
ecgNoFilter ecgSensor(4);

void setup() {
  Serial.begin(115200);
  delay(1000);

  Serial.println("\n=== ecgNoFilter Test ===");
  Serial.println("Initializing AD8232 ECG sensor...");

  nodeManager.registerNode(&ecgSensor);

  if (nodeManager.initAll()) {
    Serial.println("✓ ECG sensor initialized successfully");
    Serial.print("Sample Rate: ");
    Serial.print(ecgSensor.getSampleRate());
    Serial.println(" Hz");
  } else {
    Serial.println("✗ Initialization failed");
    return;
  }

  Serial.println("Starting ECG monitoring...");
  Serial.println("Reading ECG waveform data at 200 Hz");
  Serial.println("---");
}

void loop() {
  nodeManager.updateAll();

  // Read and display ECG value
  int rawValue = ecgSensor.getRawValue();
  int ecgValue = ecgSensor.getEcgValue();

  Serial.print("ECG Raw: ");
  Serial.print(rawValue);
  Serial.print(" | ECG Value: ");
  Serial.println(ecgValue);

  // Small delay to match approximate sample rate for serial output
  // (actual sampling is handled internally at 200 Hz)
  delay(50);
}