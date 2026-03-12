#ifndef PDM_MEMS_MICROPHONE_H
#define PDM_MEMS_MICROPHONE_H

#include "SensorNode.h"
#include <ESP_I2S.h>   // ✅ Correct: Arduino ESP32 I2S library (replaces driver/i2s.h)

/**
 * @brief PDM MEMS Microphone sensor with peak level detection via I2S interface
 */
class PDMMEMSMicrophone : public SensorNode {
public:
    static constexpr const char* basename = "pdm_mic";

    PDMMEMSMicrophone(int pdmClkPin = 42, int pdmDataPin = 41);

    bool init() override;
    void update() override;
    void reset() override;
    int getRawValue() override;
    String getType() const override;

    int getPeakLevel() const;
    int getScaledLevel() const;
    void printLevelBar();

private:
    int pdmClkPin;
    int pdmDataPin;
    int peakValue;
    int scaledLevel;

    I2SClass i2s;  // ✅ Use instance instead of global I2S object

    static const int SAMPLE_RATE     = 16000;
    static const int SAMPLE_COUNT    = 256;
    static const int PEAK_INPUT_MAX  = 20000;
    static const int BAR_MAX         = 40;
};

#endif // PDM_MEMS_MICROPHONE_H
