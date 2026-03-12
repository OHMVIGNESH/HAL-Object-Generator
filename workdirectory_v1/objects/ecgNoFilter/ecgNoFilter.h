#ifndef ECGNOFILTER_H
#define ECGNOFILTER_H

#include "SensorNode.h"

/**
 * @brief AD8232 ECG sensor reader for heart monitoring
 * 
 * Reads ECG waveform data via analog GPIO at ~200 Hz sample rate
 * Designed for XIAO ESP32-S3
 */
class ecgNoFilter : public SensorNode {
public:
    static constexpr const char* basename = "ecg";

    // Constructor
    ecgNoFilter(int ecgPin = 4);

    // Override base class methods
    bool init() override;
    void update() override;
    void reset() override;
    int getRawValue() override;
    String getType() const override;

    // ECG-specific methods
    int getEcgValue() const;
    float getSampleRate() const;

private:
    int ecgValue;
    static constexpr int SAMPLE_DELAY_MS = 5;
    static constexpr int SAMPLE_RATE_HZ = 200;
    static constexpr int SERIAL_BAUD_RATE = 115200;
};

#endif // ECGNOFILTER_H