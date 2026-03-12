#ifndef ACTUATOR_NODE_H
#define ACTUATOR_NODE_H

#include "Node.h"

/**
 * @brief Base class for all actuator nodes (output devices)
 * 
 * Actuators control physical devices and provide output to the world.
 * They inherit from Node and add actuator-specific functionality.
 */
class ActuatorNode : public Node {
protected:
    int pin;
    bool state;

public:
    ActuatorNode(const String& nodeName, int actuatorPin);
    virtual ~ActuatorNode();

    String getType() const override { return "Actuator"; }

    // State management
    virtual void setState(bool newState);
    bool getState() const { return state; }
    
    // Control methods - to be implemented by specific actuators
    virtual void turnOn() = 0;
    virtual void turnOff() = 0;
    
    int getPin() const { return pin; }
};

#endif // ACTUATOR_NODE_H
