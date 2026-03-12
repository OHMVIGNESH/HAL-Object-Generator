#include <medgpt.h>

NodeManager nodeManager;
SDCARD sdcard(21);

void setup() {
  Serial.begin(115200);
  delay(1000);

  Serial.println("\n=== SDCARD Test ===");
  Serial.println("Initializing SD Card...");

  nodeManager.registerNode(&sdcard);

  if (nodeManager.initAll()) {
    Serial.println("✓ SD Card initialized successfully");
  } else {
    Serial.println("✗ SD Card initialization failed");
    Serial.println("Please check:");
    Serial.println("  - SD card is inserted");
    Serial.println("  - Connections are correct (CS pin 21)");
    Serial.println("  - SD card is formatted");
    return;
  }

  // Display SD Card information
  Serial.println("\n--- SD Card Information ---");
  Serial.print("Card Type: ");
  uint8_t cardType = sdcard.getCardType();
  if (cardType == CARD_NONE) {
    Serial.println("No SD card");
  } else if (cardType == CARD_MMC) {
    Serial.println("MMC");
  } else if (cardType == CARD_SD) {
    Serial.println("SDSC");
  } else if (cardType == CARD_SDHC) {
    Serial.println("SDHC");
  } else {
    Serial.println("Unknown");
  }

  Serial.print("Card Size: ");
  Serial.print(sdcard.getCardSize() / (1024 * 1024));
  Serial.println(" MB");

  Serial.print("Total Space: ");
  Serial.print(sdcard.getTotalBytes() / (1024 * 1024));
  Serial.println(" MB");

  Serial.print("Used Space: ");
  Serial.print(sdcard.getUsedBytes() / (1024 * 1024));
  Serial.println(" MB");

  Serial.println("\nStarting test...");
}

void loop() {
  nodeManager.updateAll();

  // Test directory operations
  Serial.println("\n--- Directory Operations ---");
  Serial.println("Creating directory /testdir");
  if (sdcard.createDir("/testdir")) {
    Serial.println("✓ Directory created");
  } else {
    Serial.println("✗ Directory creation failed");
  }

  delay(500);

  // Test file write operation
  Serial.println("\n--- File Write Operation ---");
  Serial.println("Writing to /testdir/hello.txt");
  if (sdcard.writeFile("/testdir/hello.txt", "Hello from ESP32-S3!")) {
    Serial.println("✓ File written successfully");
  } else {
    Serial.println("✗ File write failed");
  }

  delay(500);

  // Test file append operation
  Serial.println("\n--- File Append Operation ---");
  Serial.println("Appending to /testdir/hello.txt");
  if (sdcard.appendFile("/testdir/hello.txt", "\nThis is appended text.")) {
    Serial.println("✓ Text appended successfully");
  } else {
    Serial.println("✗ File append failed");
  }

  delay(500);

  // Test file read operation
  Serial.println("\n--- File Read Operation ---");
  Serial.println("Reading /testdir/hello.txt");
  String content = sdcard.readFile("/testdir/hello.txt");
  if (content.length() > 0) {
    Serial.println("✓ File content:");
    Serial.println(content);
  } else {
    Serial.println("✗ File read failed or empty");
  }

  delay(1000);

  // List directory contents
  Serial.println("\n--- Directory Listing ---");
  Serial.println("Listing root directory:");
  sdcard.listDir("/", 2);

  delay(2000);

  // Test file rename
  Serial.println("\n--- File Rename Operation ---");
  Serial.println("Renaming /testdir/hello.txt to /testdir/renamed.txt");
  if (sdcard.renameFile("/testdir/hello.txt", "/testdir/renamed.txt")) {
    Serial.println("✓ File renamed successfully");
  } else {
    Serial.println("✗ File rename failed");
  }

  delay(1000);

  // Test file deletion
  Serial.println("\n--- File Delete Operation ---");
  Serial.println("Deleting /testdir/renamed.txt");
  if (sdcard.deleteFile("/testdir/renamed.txt")) {
    Serial.println("✓ File deleted successfully");
  } else {
    Serial.println("✗ File delete failed");
  }

  delay(1000);

  // Test directory removal
  Serial.println("\n--- Directory Remove Operation ---");
  Serial.println("Removing directory /testdir");
  if (sdcard.removeDir("/testdir")) {
    Serial.println("✓ Directory removed successfully");
  } else {
    Serial.println("✗ Directory removal failed");
  }

  Serial.println("\n========================================");
  Serial.println("Test cycle complete. Waiting 5 seconds...");
  Serial.println("========================================\n");

  delay(5000);
}