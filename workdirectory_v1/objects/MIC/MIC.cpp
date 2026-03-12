#include "medgpt_config.h"
#ifdef MEDGPT_MIC

#include "MIC.h"

MIC::MIC()
    : Node(basename), currentPeak(0), sampleCounter(0) {
}

bool MIC::init() {
    Serial.println("MIC: Initializing PDM MEMS Microphone...");
    
    // Initialize Serial for visualization
    Serial.begin(115200);
    
    // Configure PDM pins
    I2S.setPinsPdmRx(PIN_PDM_CLK, PIN_PDM_DATA);
    
    // Start I2S in PDM RX mode
    if (!I2S.begin(I2S_MODE_PDM_RX, SAMPLE_RATE_HZ, I2S_DATA_BIT_WIDTH_16BIT, I2S_SLOT_MODE_MONO)) {
        Serial.println("MIC: Failed to initialize I2S!");
        return false;
    }
    
    Serial.println("MIC: Initialized successfully");
    return true;
}

void MIC::update() {
    updateTimestamp();
    
    // Read samples and detect peak
    int32_t runningPeak = 0;
    
    for (int i = 0; i < SAMPLE_COUNT; i++) {
        int32_t sample = I2S.read();
        int32_t absSample = abs(sample);
        
        if (absSample > runningPeak) {
            runningPeak = absSample;
        }
    }
    
    currentPeak = runningPeak;
    
    // Calculate bar level
    int level = map(currentPeak, 0, PEAK_INPUT_MAX, 0, BAR_MAX);
    level = constrain(level, 0, BAR_MAX);
    
    // Print peak value
    Serial.print("Peak: ");
    Serial.print(currentPeak);
    Serial.print(" | ");
    
    // Print bar visualization
    for (int i = 0; i < level; i++) {
        Serial.print("|");
    }
    Serial.println();
}

void MIC::reset() {
    Serial.println("MIC: Resetting...");
    currentPeak = 0;
    sampleCounter = 0;
}

String MIC::getType() const {
    return "MIC";
}

int32_t MIC::getPeakLevel() const {
    return currentPeak;
}

void MIC::printLevelBar() {
    int level = map(currentPeak, 0, PEAK_INPUT_MAX, 0, BAR_MAX);
    level = constrain(level, 0, BAR_MAX);
    
    for (int i = 0; i < level; i++) {
        Serial.print("|");
    }
    Serial.println();
}

void MIC::clearPeak() {
    currentPeak = 0;
}

#endif