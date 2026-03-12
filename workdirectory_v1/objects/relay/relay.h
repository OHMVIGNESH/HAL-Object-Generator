#ifndef RELAY_H
#define RELAY_H

#include "ActuatorNode.h"
#include <Adafruit_MCP23X17.h>

/**
 * @brief Relay Switch via I2C GPIO Expander
 * Controls a relay through MCP23017 I2C GPIO expander
 */
class relay : public ActuatorNode {
public:
    static constexpr const char* basename = "relay";

    // Constructor
    relay(int sdaPin, int sclPin, uint8_t mcpAddress, uint8_t relayPin);

    // Override base class methods
    bool init() override;
    void update() override;
    void reset() override;
    void turnOn() override;
    void turnOff() override;
    String getType() const override;

    // Relay-specific methods
    void toggle();
    bool getState() const;

private:
    Adafruit_MCP23X17 mcp;
    int sdaPin;
    int sclPin;
    uint8_t mcpAddress;
    uint8_t relayPin;
    bool relayState;
    unsigned long lastToggleTime;
    unsigned long onDuration;
    unsigned long offDuration;
};

#endif // RELAY_H