#ifndef PUSHBUTTON_H
#define PUSHBUTTON_H

#include "ActuatorNode.h"
#include <Adafruit_MCP23X17.h>
#include <Wire.h>

/**
 * @brief Push button input read through MCP23017 I2C GPIO expander on GPA1
 */
class pushbutton : public ActuatorNode {
public:
    static constexpr const char* basename = "pushbutton";

    // Constructor
    pushbutton(int sdaPin, int sclPin, uint8_t mcpAddress, int buttonPin);

    // Override base class methods
    bool init() override;
    void update() override;
    void reset() override;
    void turnOn() override;
    void turnOff() override;
    String getType() const override;

    // Button-specific methods
    bool isPressed() const;
    bool isReleased() const;
    int getButtonState() const;

private:
    Adafruit_MCP23X17 mcp;
    int i2cSDA;
    int i2cSCL;
    uint8_t mcpAddr;
    int buttonPinNum;
    int lastButtonState;
    unsigned long pollInterval;
    unsigned long lastPollTime;
    static constexpr int PRESSED_STATE = 0;
    static constexpr int RELEASED_STATE = 1;
};

#endif // PUSHBUTTON_H