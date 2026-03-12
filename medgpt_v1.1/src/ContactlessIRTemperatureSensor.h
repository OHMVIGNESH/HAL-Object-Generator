#ifndef CONTACTLESS_IR_TEMPERATURE_SENSOR_H
#define CONTACTLESS_IR_TEMPERATURE_SENSOR_H

#include "SensorNode.h"
#include <Adafruit_MLX90614.h>

/**
 * @brief MLX90614 non-contact infrared temperature sensor
 * Reads ambient and object temperatures via I2C
 */
class ContactlessIRTemperatureSensor : public SensorNode {
public:
    static constexpr const char* basename = "contactless_ir_temp";

    // Constructor
    ContactlessIRTemperatureSensor(int sdaPin, int sclPin);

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
    int sdaPin;
    int sclPin;
    Adafruit_MLX90614 mlx;
    
    float lastAmbientTempC;
    float lastObjectTempC;
    float lastAmbientTempF;
    float lastObjectTempF;
    float emissivity;
    
    static constexpr uint8_t DEFAULT_I2C_ADDR = 0x5A;
    static constexpr int SAMPLE_INTERVAL_MS = 500;
};

#endif // CONTACTLESS_IR_TEMPERATURE_SENSOR_H