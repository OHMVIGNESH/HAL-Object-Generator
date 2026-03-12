#ifndef DHT22_H
#define DHT22_H

#include "SensorNode.h"
#include <DHT.h>

/**
 * @brief DHT22 Temperature and Humidity Sensor
 */
class DHT22 : public SensorNode {
public:
    static constexpr const char* basename = "dht22";

    // Constructor
    DHT22(int dataPin = 2);

    // Override base class methods
    bool init() override;
    void update() override;
    void reset() override;
    int getRawValue() override;
    String getType() const override;

    // DHT22-specific methods
    float readTemperature();
    float readHumidity();

private:
    DHT dht;
    int dataPin;
    unsigned long lastReadTime;
    float lastTemperature;
    float lastHumidity;
    
    static const unsigned long MIN_READ_INTERVAL = 2000;
};

#endif // DHT22_H