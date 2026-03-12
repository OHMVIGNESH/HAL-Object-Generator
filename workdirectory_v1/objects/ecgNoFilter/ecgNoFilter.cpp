#include "medgpt_config.h"
#ifdef MEDGPT_ECGNOFILTER

#include "ecgNoFilter.h"

ecgNoFilter::ecgNoFilter(int ecgPin)
    : SensorNode(basename, ecgPin, 100), ecgValue(0) {
}

bool ecgNoFilter::init() {
    Serial.begin(SERIAL_BAUD_RATE);
    delay(1000);
    Serial.println("=== ECG AD8232 Test ===");
    Serial.println("Use Serial Plotter for waveform");
    delay(2000);
    
    // Configure analog pin (no pinMode needed for analog read on ESP32)
    pinMode(pin, INPUT);
    
    Serial.print("ecgNoFilter: Initialized on pin ");
    Serial.println(pin);
    Serial.print("ecgNoFilter: Sample rate ~");
    Serial.print(SAMPLE_RATE_HZ);
    Serial.println(" Hz");
    
    return true;
}

void ecgNoFilter::update() {
    ecgValue = analogRead(pin);
    Serial.println(ecgValue);
    delay(SAMPLE_DELAY_MS);
    updateTimestamp();
}

void ecgNoFilter::reset() {
    ecgValue = 0;
    Serial.println("ecgNoFilter: Reset");
}

int ecgNoFilter::getRawValue() {
    return ecgValue;
}

String ecgNoFilter::getType() const {
    return "ecgNoFilter";
}

int ecgNoFilter::getEcgValue() const {
    return ecgValue;
}

float ecgNoFilter::getSampleRate() const {
    return SAMPLE_RATE_HZ;
}

#endif