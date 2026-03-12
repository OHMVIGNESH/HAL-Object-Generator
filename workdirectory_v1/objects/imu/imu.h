#ifndef IMU_H
#define IMU_H

#include "SensorNode.h"
#include <Adafruit_MPU6050.h>
#include <Adafruit_Sensor.h>
#include <Wire.h>

/**
 * @brief 6-Axis IMU (Accelerometer & Gyroscope) using MPU6050 over I2C
 */
class imu : public SensorNode {
public:
    static constexpr const char* basename = "imu";

    // Constructor
    imu(uint8_t i2cAddr = 0x69);

    // Override base class methods
    bool init() override;
    void update() override;
    void reset() override;
    int getRawValue() override;
    String getType() const override;

    // IMU-specific getter methods
    float getAccelerationX() const;
    float getAccelerationY() const;
    float getAccelerationZ() const;
    float getGyroX() const;
    float getGyroY() const;
    float getGyroZ() const;
    float getTemperature() const;

private:
    Adafruit_MPU6050 mpu;
    uint8_t i2cAddress;
    
    sensors_event_t a;
    sensors_event_t g;
    sensors_event_t temp;
    
    static constexpr int SERIAL_BAUD_RATE = 115200;
    static constexpr int ACCELEROMETER_RANGE_G = 8;
    static constexpr int GYRO_RANGE_DEG = 500;
    static constexpr int FILTER_BANDWIDTH_HZ = 21;
    static constexpr int STARTUP_DELAY_MS = 100;
};

#endif // IMU_H