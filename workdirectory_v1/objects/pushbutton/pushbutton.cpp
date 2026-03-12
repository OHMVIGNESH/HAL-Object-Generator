#include "medgpt_config.h"
#ifdef MEDGPT_PUSHBUTTON

#include "pushbutton.h"

pushbutton::pushbutton(int sdaPin, int sclPin, uint8_t mcpAddress, int buttonPin)
    : ActuatorNode(basename, buttonPin),
      i2cSDA(sdaPin),
      i2cSCL(sclPin),
      mcpAddr(mcpAddress),
      buttonPinNum(buttonPin),
      lastButtonState(RELEASED_STATE),
      pollInterval(300),
      lastPollTime(0) {
}

bool pushbutton::init() {
    Serial.begin(115200);
    Serial.println("pushbutton: Initializing...");
    
    // Initialize I2C
    Wire.begin(i2cSDA, i2cSCL);
    Serial.print("pushbutton: I2C initialized on SDA=");
    Serial.print(i2cSDA);
    Serial.print(", SCL=");
    Serial.println(i2cSCL);
    
    // Initialize MCP23017
    if (!mcp.begin_I2C(mcpAddr)) {
        Serial.println("pushbutton: ERROR - MCP23017 not found!");
        return false;
    }
    Serial.print("pushbutton: MCP23017 initialized at address 0x");
    Serial.println(mcpAddr, HEX);
    
    // Configure button pin as input with pullup
    mcp.pinMode(buttonPinNum, INPUT_PULLUP);
    Serial.print("pushbutton: Button configured on GPA");
    Serial.println(buttonPinNum);
    
    // Read initial state
    lastButtonState = mcp.digitalRead(buttonPinNum);
    
    Serial.println("pushbutton: Initialized successfully");
    return true;
}

void pushbutton::update() {
    updateTimestamp();
    
    unsigned long currentTime = millis();
    if (currentTime - lastPollTime >= pollInterval) {
        lastPollTime = currentTime;
        
        int currentState = mcp.digitalRead(buttonPinNum);
        
        if (currentState != lastButtonState) {
            if (currentState == PRESSED_STATE) {
                Serial.println("PRESSED");
            } else {
                Serial.println("RELEASED");
            }
            lastButtonState = currentState;
        }
    }
}

void pushbutton::reset() {
    lastButtonState = mcp.digitalRead(buttonPinNum);
    lastPollTime = 0;
    Serial.println("pushbutton: Reset");
}

void pushbutton::turnOn() {
    // For a button input, turnOn could be used to enable monitoring
    Serial.println("pushbutton: Monitoring enabled");
}

void pushbutton::turnOff() {
    // For a button input, turnOff could be used to disable monitoring
    Serial.println("pushbutton: Monitoring disabled");
}

String pushbutton::getType() const {
    return "pushbutton";
}

bool pushbutton::isPressed() const {
    return (lastButtonState == PRESSED_STATE);
}

bool pushbutton::isReleased() const {
    return (lastButtonState == RELEASED_STATE);
}

int pushbutton::getButtonState() const {
    return lastButtonState;
}

#endif