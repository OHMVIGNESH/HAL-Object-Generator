#ifndef RGB_H
#define RGB_H

#include "ActuatorNode.h"
#include <Adafruit_MCP23X17.h>
#include <Wire.h>

/**
 * @brief RGB LED control via MCP23017 I2C GPIO Expander
 * Cycles through Red, Green, Blue, and Off states
 */
class rgb : public ActuatorNode {
public:
    static constexpr const char* basename = "rgb";

    // Constructor
    rgb(int sdaPin, int sclPin, uint8_t mcpAddress, int rPin, int gPin, int bPin);

    // Override base class methods
    bool init() override;
    void update() override;
    void reset() override;
    void turnOn() override;
    void turnOff() override;
    String getType() const override;

    // RGB-specific methods
    void setRed();
    void setGreen();
    void setBlue();
    void setColor(bool r, bool g, bool b);
    void cycleColors();
    String getCurrentColor() const;

private:
    Adafruit_MCP23X17 mcp;
    
    int i2cSdaPin;
    int i2cSclPin;
    uint8_t mcpAddr;
    int ledRPin;
    int ledGPin;
    int ledBPin;
    
    unsigned long lastColorChange;
    int currentColorState;
    unsigned long colorCycleDelay;
};

#endif // RGB_H