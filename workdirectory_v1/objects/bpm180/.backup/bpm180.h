#ifndef BPM180_H
#define BPM180_H

#include "SensorNode.h"
#include <Adafruit_BMP085.h>
#include <Wire.h>

/**
 * @brief Barometric Pressure & Temperature Sensor using BMP180 via I2C
 */
class bpm180 : public SensorNode {
public:
    static constexpr const char* basename = "bmp180";

    // Constructor
    bpm180(int sdaPin = 5, int sclPin = 6);

    // Override base class methods
    bool init() override;
    void update() override;
    void reset() override;
    int getRawValue() override;
    String getType() const override;

    // BMP180-specific methods
    float readTemperature();
    int32_t readPressure();
    float readPressureHPa();
    float readAltitude();
    float readRealAltitude();

private:
    Adafruit_BMP085 bmp;
    int sdaPin;
    int sclPin;
    
    float temperature;
    int32_t pressure;
    float altitude;
    float realAltitude;
    
    static constexpr int DEFAULT_I2C_ADDR = 0x77;
    static constexpr int SERIAL_BAUD_RATE = 115200;
    static constexpr int STARTUP_DELAY_MS = 1000;
    static constexpr int LOOP_INTERVAL_MS = 2000;
    static constexpr int SEA_LEVEL_PRESSURE_PA = 101325;
    static constexpr float PRESSURE_HPA_DIVISOR = 100.0;
};

#endif // BPM180_H