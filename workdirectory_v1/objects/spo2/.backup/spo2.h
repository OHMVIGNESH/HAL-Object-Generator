#ifndef SPO2_H
#define SPO2_H

#include "SensorNode.h"
#include <Wire.h>
#include <MAX30105.h>
#include "spo2_algorithm.h"

/**
 * @brief MAX30102 Pulse Oximeter & Heart Rate Monitor
 * Measures SpO2 and heart rate via I2C optical sensor
 */
class spo2 : public SensorNode {
public:
    static constexpr const char* basename = "spo2";

    // Constructor
    spo2(int sdaPin = 5, int sclPin = 6);

    // Override base class methods
    bool init() override;
    void update() override;
    void reset() override;
    int getRawValue() override;
    String getType() const override;

    // Sensor-specific methods
    float getHeartRate() const;
    float getSpO2() const;
    bool isValidHeartRate() const;
    bool isValidSpO2() const;
    bool isFingerDetected() const;
    uint32_t getIRValue() const;

private:
    // Pin configuration
    int sdaPin;
    int sclPin;
    static const uint8_t SENSOR_I2C_ADDR = 0x57;

    // Hardware object
    MAX30105 particleSensor;

    // Configuration constants
    static const uint32_t BUFFER_LENGTH = 100;
    static const uint8_t LED_BRIGHTNESS = 60;
    static const uint8_t SAMPLE_AVERAGE = 4;
    static const uint8_t LED_MODE = 2;
    static const uint16_t SAMPLE_RATE = 100;
    static const uint16_t PULSE_WIDTH = 411;
    static const uint16_t ADC_RANGE = 4096;
    static const uint32_t FINGER_DETECT_THRESHOLD = 50000;
    static const uint16_t NO_FINGER_DELAY = 1000;

    // Data buffers
    uint32_t irBuffer[100];
    uint32_t redBuffer[100];
    
    // Measurement variables
    int32_t spo2Value;
    int8_t validSPO2;
    int32_t heartRate;
    int8_t validHeartRate;
    uint32_t irValue;
    
    // Helper methods
    void collectSamples();
    void calculateMetrics();
};

#endif // SPO2_H