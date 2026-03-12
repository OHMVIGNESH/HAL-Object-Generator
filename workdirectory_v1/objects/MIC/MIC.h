#ifndef MIC_H
#define MIC_H

#include "Node.h"
#include <ESP_I2S.h>

/**
 * @brief PDM MEMS Microphone with peak level visualization
 * 
 * Uses ESP32-S3 I2S interface in PDM mode to read audio samples
 * and detect peak levels for visualization over Serial.
 */
class MIC : public Node {
public:
    static constexpr const char* basename = "mic";

    // Constructor
    MIC();

    // Override base class methods
    bool init() override;
    void update() override;
    void reset() override;
    String getType() const override;

    // Microphone-specific methods
    int32_t getPeakLevel() const;
    void printLevelBar();
    void clearPeak();

private:
    static const int PIN_PDM_CLK = 42;
    static const int PIN_PDM_DATA = 41;
    static const int SAMPLE_COUNT = 256;
    static const int SAMPLE_RATE_HZ = 16000;
    static const int PEAK_INPUT_MAX = 20000;
    static const int BAR_MAX = 40;

    I2SClass I2S;
    int32_t currentPeak;
    int sampleCounter;
};

#endif // MIC_H