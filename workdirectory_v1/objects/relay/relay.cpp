#include "medgpt_config.h"
#ifdef MEDGPT_RELAY

#include "relay.h"
#include <Wire.h>

relay::relay(int sdaPin, int sclPin, uint8_t mcpAddress, uint8_t relayPin)
    : ActuatorNode(basename, relayPin), 
      sdaPin(sdaPin), 
      sclPin(sclPin), 
      mcpAddress(mcpAddress), 
      relayPin(relayPin),
      relayState(false),
      lastToggleTime(0),
      onDuration(1000),
      offDuration(1000) {
}

bool relay::init() {
    Serial.begin(115200);
    Serial.println("Relay: Initializing...");
    
    // Initialize I2C
    Wire.begin(sdaPin, sclPin);
    Serial.println("Relay: I2C initialized");
    
    // Initialize MCP23017
    if (!mcp.begin_I2C(mcpAddress)) {
        Serial.println("Relay: Failed to initialize MCP23017");
        return false;
    }
    Serial.println("Relay: MCP23017 initialized");
    
    // Configure relay pin as output
    mcp.pinMode(relayPin, OUTPUT);
    mcp.digitalWrite(relayPin, LOW);
    relayState = false;
    
    Serial.println("Relay: Initialized successfully");
    return true;
}

void relay::update() {
    updateTimestamp();
    
    // Auto-toggle relay at configured intervals
    unsigned long currentTime = millis();
    
    if (relayState) {
        // Relay is ON, check if it's time to turn OFF
        if (currentTime - lastToggleTime >= onDuration) {
            turnOff();
            lastToggleTime = currentTime;
        }
    } else {
        // Relay is OFF, check if it's time to turn ON
        if (currentTime - lastToggleTime >= offDuration) {
            turnOn();
            lastToggleTime = currentTime;
        }
    }
}

void relay::reset() {
    turnOff();
    lastToggleTime = 0;
}

void relay::turnOn() {
    mcp.digitalWrite(relayPin, HIGH);
    relayState = true;
    Serial.println("Relay: Turned ON");
}

void relay::turnOff() {
    mcp.digitalWrite(relayPin, LOW);
    relayState = false;
    Serial.println("Relay: Turned OFF");
}

String relay::getType() const {
    return "relay";
}

void relay::toggle() {
    if (relayState) {
        turnOff();
    } else {
        turnOn();
    }
}

bool relay::getState() const {
    return relayState;
}

#endif