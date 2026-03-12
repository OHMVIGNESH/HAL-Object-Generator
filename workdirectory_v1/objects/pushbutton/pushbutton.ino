#include <medgpt.h>

NodeManager nodeManager;
pushbutton pushButton(5, 6, 0x21, 1);

void setup() {
  Serial.begin(115200);
  delay(1000);

  Serial.println("\n=== pushbutton Test ===");
  Serial.println("Initializing...");

  nodeManager.registerNode(&pushButton);

  if (nodeManager.initAll()) {
    Serial.println("✓ pushbutton initialized successfully");
  } else {
    Serial.println("✗ Initialization failed");
    return;
  }

  Serial.println("Starting test...");
  Serial.println("Press the button to see state changes");
}

void loop() {
  nodeManager.updateAll();

  // Read and display button state
  int currentState = pushButton.getButtonState();
  
  if (pushButton.isPressed()) {
    Serial.println("Button is PRESSED");
    Serial.print("Button State: ");
    Serial.println(currentState);
  }
  
  if (pushButton.isReleased()) {
    Serial.println("Button is RELEASED");
    Serial.print("Button State: ");
    Serial.println(currentState);
  }

  // Display type information
  Serial.print("Component Type: ");
  Serial.println(pushButton.getType());
  
  Serial.println("---");
  delay(1000);
}