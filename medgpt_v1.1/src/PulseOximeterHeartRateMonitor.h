#ifndef PULSE_OXIMETER_HEART_RATE_MONITOR_H
#define PULSE_OXIMETER_HEART_RATE_MONITOR_H

#include "SensorNode.h"
#include <Wire.h>
#include <MAX30105.h>
#include "heartRate.h"

/**
 * @brief MAX30102 pulse oximeter measuring SpO2 and heart rate via I2C
 */
class PulseOximeterHeartRateMonitor : public SensorNode {
public:
    static constexpr const char* basename = "pulse_oximeter";

    // Constructor
    PulseOximeterHeartRateMonitor(int sdaPin = 5, int sclPin = 6);

    // Override base class methods
    bool init() override;
    void update() override;
    void reset() override;
    int getRawValue() override;
    String getType() const override;

    // Sensor-specific methods
    bool isFingerDetected();
    float getHeartRate();
    float getSpO2();
    bool isHeartRateValid();
    bool isSpO2Valid();
    uint32_t getIRValue();
    void calibrate();

private:
    // Pin configuration
    int sdaPin;
    int sclPin;

    // MAX30105 sensor object
    MAX30105 particleSensor;

    // Configuration constants
    static const uint8_t BUFFER_LENGTH = 100;
    static const uint8_t LED_BRIGHTNESS = 60;
    static const uint8_t SAMPLE_AVERAGE = 4;
    static const uint8_t LED_MODE = 2;
    static const uint16_t SAMPLE_RATE = 100;
    static const uint16_t PULSE_WIDTH = 411;
    static const uint16_t ADC_RANGE = 4096;
    static const uint32_t FINGER_DETECT_THRESHOLD = 50000;

    // Measurement buffers
    uint32_t irBuffer[100];
    uint32_t redBuffer[100];

    // Measurement results
    int32_t heartRate;
    int8_t validHeartRate;
    int32_t spo2;
    int8_t validSPO2;
    uint32_t irValue;

    // State management
    bool fingerPresent;
    uint8_t bufferIndex;
    bool bufferReady;

    // Helper methods
    void fillBuffers();
    void calculateMetrics();
    void printResults();
};

#endif // PULSE_OXIMETER_HEART_RATE_MONITOR_H