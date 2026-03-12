#include "medgpt_config.h"
#ifdef MEDGPT_RGB

#include "rgb.h"

rgb::rgb(int sdaPin, int sclPin, uint8_t mcpAddress, int rPin, int gPin, int bPin)
    : ActuatorNode(basename, sdaPin),
      i2cSdaPin(sdaPin),
      i2cSclPin(sclPin),
      mcpAddr(mcpAddress),
      ledRPin(rPin),
      ledGPin(gPin),
      ledBPin(bPin),
      lastColorChange(0),
      currentColorState(0),
      colorCycleDelay(1000) {
}

bool rgb::init() {
    Serial.println("RGB LED: Initializing...");
    
    // Initialize I2C bus
    Wire.begin(i2cSdaPin, i2cSclPin);
    Serial.print("RGB LED: I2C initialized on SDA=");
    Serial.print(i2cSdaPin);
    Serial.print(", SCL=");
    Serial.println(i2cSclPin);
    
    // Initialize MCP23017
    if (!mcp.begin_I2C(mcpAddr)) {
        Serial.println("RGB LED: Failed to initialize MCP23017!");
        return false;
    }
    Serial.print("RGB LED: MCP23017 initialized at address 0x");
    Serial.println(mcpAddr, HEX);
    
    // Configure LED pins as outputs
    mcp.pinMode(ledRPin, OUTPUT);
    mcp.pinMode(ledGPin, OUTPUT);
    mcp.pinMode(ledBPin, OUTPUT);
    Serial.print("RGB LED: Configured pins - R=");
    Serial.print(ledRPin);
    Serial.print(", G=");
    Serial.print(ledGPin);
    Serial.print(", B=");
    Serial.println(ledBPin);
    
    // Turn off all LEDs initially
    turnOff();
    
    Serial.println("RGB LED: Initialized successfully");
    return true;
}

void rgb::update() {
    updateTimestamp();
    
    // Auto-cycle colors every colorCycleDelay milliseconds
    if (millis() - lastColorChange >= colorCycleDelay) {
        cycleColors();
        lastColorChange = millis();
    }
}

void rgb::reset() {
    currentColorState = 0;
    lastColorChange = millis();
    turnOff();
}

void rgb::turnOn() {
    setRed();
    currentColorState = 0;
}

void rgb::turnOff() {
    setColor(false, false, false);
    Serial.println("RGB LED: All Off");
}

String rgb::getType() const {
    return "rgb";
}

void rgb::setRed() {
    setColor(true, false, false);
    Serial.println("RGB LED: Red");
}

void rgb::setGreen() {
    setColor(false, true, false);
    Serial.println("RGB LED: Green");
}

void rgb::setBlue() {
    setColor(false, false, true);
    Serial.println("RGB LED: Blue");
}

void rgb::setColor(bool r, bool g, bool b) {
    mcp.digitalWrite(ledRPin, r ? HIGH : LOW);
    mcp.digitalWrite(ledGPin, g ? HIGH : LOW);
    mcp.digitalWrite(ledBPin, b ? HIGH : LOW);
}

void rgb::cycleColors() {
    switch (currentColorState) {
        case 0:
            setRed();
            break;
        case 1:
            setGreen();
            break;
        case 2:
            setBlue();
            break;
        case 3:
            turnOff();
            break;
    }
    
    currentColorState = (currentColorState + 1) % 4;
}

String rgb::getCurrentColor() const {
    switch (currentColorState) {
        case 0: return "Off (Next: Red)";
        case 1: return "Red (Next: Green)";
        case 2: return "Green (Next: Blue)";
        case 3: return "Blue (Next: Off)";
        default: return "Unknown";
    }
}

#endif