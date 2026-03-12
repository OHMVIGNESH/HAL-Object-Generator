#include "medgpt_config.h"
#ifdef MEDGPT_RFID

#include "rfid.h"

rfid::rfid(int sdaPin, int sclPin, int irqPin, int resetPin)
    : Node(basename),
      sdaPin(sdaPin),
      sclPin(sclPin),
      irqPin(irqPin),
      resetPin(resetPin),
      nfc(irqPin, resetPin),
      uidLength(0),
      cardId(0),
      cardPresent(false),
      lastReadTime(0) {
    memset(uid, 0, UID_BUFFER_SIZE);
}

bool rfid::init() {
    Serial.println("rfid: Initializing NFC/RFID Reader...");
    
    // Initialize I2C
    Wire.begin(sdaPin, sclPin);
    delay(100);
    
    // Initialize PN532
    nfc.begin();
    delay(100);
    
    // Check firmware version
    uint32_t versiondata = nfc.getFirmwareVersion();
    if (!versiondata) {
        Serial.println("rfid: ERROR - PN532 not found!");
        return false;
    }
    
    // Print firmware version
    Serial.print("rfid: Found PN532 with firmware version: ");
    Serial.print((versiondata >> 24) & 0xFF, DEC);
    Serial.print(".");
    Serial.println((versiondata >> 16) & 0xFF, DEC);
    
    // Configure SAM (Security Access Module)
    nfc.SAMConfig();
    
    Serial.println("rfid: Initialized successfully");
    Serial.println("rfid: Waiting for card...");
    
    return true;
}

void rfid::update() {
    updateTimestamp();
    
    // Throttle read attempts
    unsigned long currentTime = millis();
    if (currentTime - lastReadTime < INTER_READ_DELAY_MS) {
        return;
    }
    
    lastReadTime = currentTime;
    
    // Try to read a card
    readCard();
}

void rfid::reset() {
    memset(uid, 0, UID_BUFFER_SIZE);
    uidLength = 0;
    cardId = 0;
    cardPresent = false;
    lastReadTime = 0;
    Serial.println("rfid: Reset complete");
}

String rfid::getType() const {
    return "rfid";
}

bool rfid::readCard() {
    uint8_t success = nfc.readPassiveTargetID(PN532_MIFARE_ISO14443A, uid, &uidLength, READ_TIMEOUT_MS);
    
    if (success) {
        cardPresent = true;
        calculateCardId();
        
        Serial.println("\nrfid: Card detected!");
        printUidToSerial();
        
        return true;
    } else {
        cardPresent = false;
        return false;
    }
}

String rfid::getUidHex() const {
    if (!cardPresent || uidLength == 0) {
        return "";
    }
    
    String hexString = "";
    for (uint8_t i = 0; i < uidLength; i++) {
        if (uid[i] < 0x10) {
            hexString += "0";
        }
        hexString += String(uid[i], HEX);
        if (i < uidLength - 1) {
            hexString += ":";
        }
    }
    hexString.toUpperCase();
    return hexString;
}

String rfid::getUidDecimal() const {
    if (!cardPresent) {
        return "";
    }
    return String(cardId);
}

uint32_t rfid::getCardId() const {
    return cardId;
}

String rfid::getCardType() const {
    if (!cardPresent) {
        return "None";
    }
    
    if (uidLength == 4) {
        return "Mifare Classic";
    } else if (uidLength == 7) {
        return "Mifare Ultralight/NTAG";
    } else {
        return "Unknown";
    }
}

uint8_t rfid::getUidLength() const {
    return uidLength;
}

bool rfid::isCardPresent() const {
    return cardPresent;
}

void rfid::calculateCardId() {
    cardId = 0;
    uint8_t bytes = (uidLength < CARDID_BYTES) ? uidLength : CARDID_BYTES;
    
    for (uint8_t i = 0; i < bytes; i++) {
        cardId <<= 8;
        cardId |= uid[i];
    }
}

void rfid::printUidToSerial() const {
    Serial.print("rfid: Card Type: ");
    Serial.println(getCardType());
    
    Serial.print("rfid: UID (HEX): ");
    for (uint8_t i = 0; i < uidLength; i++) {
        if (uid[i] < 0x10) {
            Serial.print("0");
        }
        Serial.print(uid[i], HEX);
        if (i < uidLength - 1) {
            Serial.print(":");
        }
    }
    Serial.println();
    
    Serial.print("rfid: Card ID (DEC): ");
    Serial.println(cardId);
}

#endif