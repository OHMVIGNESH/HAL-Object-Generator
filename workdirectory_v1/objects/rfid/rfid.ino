#include <medgpt.h>

NodeManager nodeManager;
rfid rfidReader(5, 6, -1, -1);

void setup() {
  Serial.begin(115200);
  delay(1000);

  Serial.println("\n=== RFID PN532 Test ===");
  Serial.println("Initializing...");

  nodeManager.registerNode(&rfidReader);

  if (nodeManager.initAll()) {
    Serial.println("✓ RFID initialized successfully");
  } else {
    Serial.println("✗ Initialization failed");
    return;
  }

  Serial.println("Ready to read cards. Please present a card...");
}

void loop() {
  nodeManager.updateAll();

  // Check if a card is present
  if (rfidReader.isCardPresent()) {
    Serial.println("\n--- Card Detected ---");
    
    // Display UID in hex format
    Serial.print("UID (Hex): ");
    Serial.println(rfidReader.getUidHex());
    
    // Display UID in decimal format
    Serial.print("UID (Decimal): ");
    Serial.println(rfidReader.getUidDecimal());
    
    // Display Card ID
    Serial.print("Card ID: ");
    Serial.println(rfidReader.getCardId());
    
    // Display card type
    Serial.print("Card Type: ");
    Serial.println(rfidReader.getCardType());
    
    // Display UID length
    Serial.print("UID Length: ");
    Serial.print(rfidReader.getUidLength());
    Serial.println(" bytes");
    
    Serial.println("---------------------\n");
    
    delay(2000);
  } else {
    Serial.print(".");
    delay(500);
  }
}