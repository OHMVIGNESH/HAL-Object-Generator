#include <medgpt.h>

NodeManager nodeManager;
Display display;

void setup() {
  Serial.begin(115200);
  delay(1000);

  Serial.println("\n=== Display Test ===");
  Serial.println("Initializing SSD1306 OLED Display...");

  nodeManager.registerNode(&display);

  if (nodeManager.initAll()) {
    Serial.println("✓ Display initialized successfully");
  } else {
    Serial.println("✗ Display initialization failed");
    return;
  }

  Serial.println("Starting display test demonstrations...");
}

void loop() {
  nodeManager.updateAll();

  // Test 1: Draw pixel demo
  Serial.println("\n--- Test 1: Pixel Demo ---");
  display.drawPixelDemo();
  delay(2000);

  // Test 2: Draw lines
  Serial.println("\n--- Test 2: Line Drawing ---");
  display.testdrawline();
  delay(2000);

  // Test 3: Draw rectangles
  Serial.println("\n--- Test 3: Rectangle Drawing ---");
  display.testdrawrect();
  delay(1000);
  display.testfillrect();
  delay(2000);

  // Test 4: Draw circles
  Serial.println("\n--- Test 4: Circle Drawing ---");
  display.testdrawcircle();
  delay(1000);
  display.testfillcircle();
  delay(2000);

  // Test 5: Draw triangles
  Serial.println("\n--- Test 5: Triangle Drawing ---");
  display.testdrawtriangle();
  delay(1000);
  display.testfilltriangle();
  delay(2000);

  // Test 6: Draw text characters
  Serial.println("\n--- Test 6: Character Drawing ---");
  display.testdrawchar();
  delay(2000);

  // Test 7: Text styles
  Serial.println("\n--- Test 7: Text Styles ---");
  display.testdrawstyles();
  delay(2000);

  // Test 8: Scrolling text
  Serial.println("\n--- Test 8: Scrolling Text ---");
  display.testscrolltext();
  delay(2000);

  // Test 9: Bitmap display
  Serial.println("\n--- Test 9: Bitmap Display ---");
  display.testdrawbitmap();
  delay(2000);

  // Test 10: Clear and turn off/on
  Serial.println("\n--- Test 10: Turn Off/On ---");
  display.turnOff();
  Serial.println("Display turned OFF");
  delay(2000);
  
  display.turnOn();
  Serial.println("Display turned ON");
  delay(1000);

  Serial.println("\n=== Test cycle complete, restarting... ===\n");
  delay(2000);
}