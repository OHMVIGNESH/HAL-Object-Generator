#ifndef SENSOR_NODE_H
#define SENSOR_NODE_H

#include "Node.h"

/**
 * @brief Base class for all sensor nodes (input devices)
 * 
 * Sensors read data from the physical world and provide it to the application.
 * They inherit from Node and add sensor-specific functionality.
 */
class SensorNode : public Node {
protected:
    int pin;
    unsigned long readInterval;
    unsigned long lastReadTime;

public:
    SensorNode(const String& nodeName, int sensorPin, unsigned long interval = 100);
    virtual ~SensorNode();

    String getType() const override { return "Sensor"; }

    // Check if it's time to read the sensor (prevents blocking)
    bool shouldRead();
    
    // Getters
    int getPin() const { return pin; }
    void setReadInterval(unsigned long interval) { readInterval = interval; }
    unsigned long getReadInterval() const { return readInterval; }
    
    // Pure virtual methods for sensor-specific data access
    virtual int getRawValue() = 0;
};

#endif // SENSOR_NODE_H
