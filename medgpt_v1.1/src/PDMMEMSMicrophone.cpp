#include "medgpt_config.h"
#ifdef MEDGPT_PDM_MEMS_MICROPHONE

#include "PDMMEMSMicrophone.h"

PDMMEMSMicrophone::PDMMEMSMicrophone(int pdmClkPin, int pdmDataPin)
    : SensorNode(basename, pdmClkPin, 100),
      pdmClkPin(pdmClkPin),
      pdmDataPin(pdmDataPin),
      peakValue(0),
      scaledLevel(0) {
}

bool PDMMEMSMicrophone::init() {
    Serial.println("PDMMEMSMicrophone: Initializing...");

    // ✅ Set PDM pins using the instance
    i2s.setPinsPdmRx(pdmClkPin, pdmDataPin);

    // ✅ Correct mode constant for Arduino ESP32 I2S library
    if (!i2s.begin(I2S_MODE_PDM_RX, SAMPLE_RATE, I2S_DATA_BIT_WIDTH_16BIT, I2S_SLOT_MODE_MONO)) {
        Serial.println("PDMMEMSMicrophone: Failed to initialize I2S");
        return false;
    }

    Serial.println("PDMMEMSMicrophone: Initialized successfully");
    return true;
}

void PDMMEMSMicrophone::update() {
    updateTimestamp();

    peakValue = 0;

    for (int i = 0; i < SAMPLE_COUNT; i++) {
        // ✅ Read from instance, not global I2S
        int sample = i2s.read();
        int absSample = abs(sample);

        if (absSample > peakValue) {
            peakValue = absSample;
        }
    }

    scaledLevel = map(peakValue, 0, PEAK_INPUT_MAX, 0, BAR_MAX);
    scaledLevel = constrain(scaledLevel, 0, BAR_MAX);

    Serial.print("Peak: ");
    Serial.print(peakValue);
    Serial.print(" | Level: ");
    printLevelBar();
    Serial.println();
}

void PDMMEMSMicrophone::reset() {
    peakValue = 0;
    scaledLevel = 0;
    Serial.println("PDMMEMSMicrophone: Reset");
}

int PDMMEMSMicrophone::getRawValue() {
    return peakValue;
}

String PDMMEMSMicrophone::getType() const {
    return "PDMMEMSMicrophone";
}

int PDMMEMSMicrophone::getPeakLevel() const {
    return peakValue;
}

int PDMMEMSMicrophone::getScaledLevel() const {
    return scaledLevel;
}

void PDMMEMSMicrophone::printLevelBar() {
    for (int i = 0; i < scaledLevel; i++) {
        Serial.print("|");
    }
}

#endif
