#ifndef TEMP_H
#define TEMP_H

#include "SensorNode.h"
#include <Adafruit_MLX90614.h>
#include <Wire.h>

/**
 * @brief Contactless IR Temperature Sensor using MLX90614 over I2C
 */
class temp : public SensorNode {
public:
    static constexpr const char* basename = "temp";

    // Constructor
    temp(int sdaPin, int sclPin);

    // Override base class methods
    bool init() override;
    void update() override;
    void reset() override;
    int getRawValue() override;
    String getType() const override;

    // Temperature reading methods
    float readAmbientTempC();
    float readObjectTempC();
    float readAmbientTempF();
    float readObjectTempF();
    float readEmissivity();

private:
    Adafruit_MLX90614 mlx;
    int pinSDA;
    int pinSCL;
    float lastAmbientC;
    float lastObjectC;
    float emissivity;
    unsigned long lastReadTime;
    static const unsigned long SAMPLE_INTERVAL_MS = 500;
};

#endif // TEMP_H