#ifndef RFID_H
#define RFID_H

#include "Node.h"
#include <Wire.h>
#include <Adafruit_PN532.h>

/**
 * @brief NFC/RFID Contactless Card Reader using PN532 over I2C
 * Detects and decodes Mifare/NTAG card UIDs
 */
class rfid : public Node {
public:
    static constexpr const char* basename = "rfid";

    // Constructor
    rfid(int sdaPin = 5, int sclPin = 6, int irqPin = -1, int resetPin = -1);

    // Override base class methods
    bool init() override;
    void update() override;
    void reset() override;
    String getType() const override;

    // RFID-specific methods
    bool readCard();
    String getUidHex() const;
    String getUidDecimal() const;
    uint32_t getCardId() const;
    String getCardType() const;
    uint8_t getUidLength() const;
    bool isCardPresent() const;

private:
    // Pin configuration
    int sdaPin;
    int sclPin;
    int irqPin;
    int resetPin;

    // PN532 configuration
    static const uint8_t PN532_I2C_ADDRESS = 0x24;
    static const uint8_t UID_BUFFER_SIZE = 7;
    static const uint8_t CARDID_BYTES = 4;
    static const uint16_t READ_TIMEOUT_MS = 100;
    static const uint16_t INTER_READ_DELAY_MS = 1000;

    // PN532 object
    Adafruit_PN532 nfc;

    // Card data
    uint8_t uid[UID_BUFFER_SIZE];
    uint8_t uidLength;
    uint32_t cardId;
    bool cardPresent;
    unsigned long lastReadTime;

    // Helper methods
    void calculateCardId();
    void printUidToSerial() const;
};

#endif // RFID_H