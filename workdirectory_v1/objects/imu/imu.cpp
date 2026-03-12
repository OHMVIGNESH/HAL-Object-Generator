#include "medgpt_config.h"
#ifdef MEDGPT_IMU

#include "imu.h"

imu::imu(uint8_t i2cAddr)
    : SensorNode(basename, i2cAddr, 500), i2cAddress(i2cAddr) {
}

bool imu::init() {
    Serial.println("IMU: Initializing MPU6050...");
    
    if (!mpu.begin(i2cAddress)) {
        Serial.println("IMU: Failed to find MPU6050 chip");
        return false;
    }
    
    Serial.println("IMU: MPU6050 found!");
    
    // Configure accelerometer range
    mpu.setAccelerometerRange(MPU6050_RANGE_8_G);
    Serial.print("IMU: Accelerometer range set to: ±");
    Serial.print(ACCELEROMETER_RANGE_G);
    Serial.println(" G");
    
    // Configure gyroscope range
    mpu.setGyroRange(MPU6050_RANGE_500_DEG);
    Serial.print("IMU: Gyroscope range set to: ±");
    Serial.print(GYRO_RANGE_DEG);
    Serial.println(" deg/s");
    
    // Configure filter bandwidth
    mpu.setFilterBandwidth(MPU6050_BAND_21_HZ);
    Serial.print("IMU: Filter bandwidth set to: ");
    Serial.print(FILTER_BANDWIDTH_HZ);
    Serial.println(" Hz");
    
    delay(STARTUP_DELAY_MS);
    
    Serial.println("IMU: Initialized successfully");
    return true;
}

void imu::update() {
    updateTimestamp();
    
    // Get new sensor events
    mpu.getEvent(&a, &g, &temp);
}

void imu::reset() {
    Serial.println("IMU: Resetting sensor...");
    init();
}

int imu::getRawValue() {
    // Return temperature as integer raw value (scaled by 10 for precision)
    return static_cast<int>(temp.temperature * 10);
}

String imu::getType() const {
    return "imu";
}

float imu::getAccelerationX() const {
    return a.acceleration.x;
}

float imu::getAccelerationY() const {
    return a.acceleration.y;
}

float imu::getAccelerationZ() const {
    return a.acceleration.z;
}

float imu::getGyroX() const {
    return g.gyro.x;
}

float imu::getGyroY() const {
    return g.gyro.y;
}

float imu::getGyroZ() const {
    return g.gyro.z;
}

float imu::getTemperature() const {
    return temp.temperature;
}

#endif