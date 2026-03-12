#include "medgpt_config.h"
#ifdef MEDGPT_PULSE_OXIMETER_HEART_RATE_MONITOR

#include "PulseOximeterHeartRateMonitor.h"
#include "spo2_algorithm.h"

PulseOximeterHeartRateMonitor::PulseOximeterHeartRateMonitor(int sdaPin, int sclPin)
    : SensorNode(basename, sdaPin, 100),
      sdaPin(sdaPin),
      sclPin(sclPin),
      heartRate(0),
      validHeartRate(0),
      spo2(0),
      validSPO2(0),
      irValue(0),
      fingerPresent(false),
      bufferIndex(0),
      bufferReady(false) {
    // Initialize buffers
    for (uint8_t i = 0; i < BUFFER_LENGTH; i++) {
        irBuffer[i] = 0;
        redBuffer[i] = 0;
    }
}

bool PulseOximeterHeartRateMonitor::init() {
    Serial.println("PulseOximeterHeartRateMonitor: Initializing...");

    // Initialize I2C
    Wire.begin(sdaPin, sclPin);
    delay(100);

    // Initialize MAX30102 sensor
    if (!particleSensor.begin(Wire, I2C_SPEED_FAST)) {
        Serial.println("PulseOximeterHeartRateMonitor: MAX30102 not found!");
        return false;
    }

    // Configure sensor
    particleSensor.setup(LED_BRIGHTNESS, SAMPLE_AVERAGE, LED_MODE, 
                         SAMPLE_RATE, PULSE_WIDTH, ADC_RANGE);

    Serial.println("PulseOximeterHeartRateMonitor: Initialized successfully");
    Serial.println("PulseOximeterHeartRateMonitor: Place finger on sensor...");

    delay(1000);
    return true;
}

void PulseOximeterHeartRateMonitor::update() {
    updateTimestamp();

    // Check if finger is present
    irValue = particleSensor.getIR();
    fingerPresent = (irValue > FINGER_DETECT_THRESHOLD);

    if (!fingerPresent) {
        heartRate = 0;
        spo2 = 0;
        validHeartRate = 0;
        validSPO2 = 0;
        bufferReady = false;
        bufferIndex = 0;
        return;
    }

    // Fill buffers with samples
    if (!bufferReady) {
        fillBuffers();
    } else {
        // Shift buffer and add new sample
        for (uint8_t i = 0; i < BUFFER_LENGTH - 1; i++) {
            redBuffer[i] = redBuffer[i + 1];
            irBuffer[i] = irBuffer[i + 1];
        }

        // Get new sample
        if (particleSensor.available()) {
            redBuffer[BUFFER_LENGTH - 1] = particleSensor.getRed();
            irBuffer[BUFFER_LENGTH - 1] = particleSensor.getIR();
            particleSensor.nextSample();

            // Calculate metrics
            calculateMetrics();
            printResults();
        } else {
            particleSensor.check();
        }
    }
}

void PulseOximeterHeartRateMonitor::reset() {
    bufferIndex = 0;
    bufferReady = false;
    heartRate = 0;
    spo2 = 0;
    validHeartRate = 0;
    validSPO2 = 0;
    fingerPresent = false;

    for (uint8_t i = 0; i < BUFFER_LENGTH; i++) {
        irBuffer[i] = 0;
        redBuffer[i] = 0;
    }

    Serial.println("PulseOximeterHeartRateMonitor: Reset complete");
}

int PulseOximeterHeartRateMonitor::getRawValue() {
    return (int)irValue;
}

String PulseOximeterHeartRateMonitor::getType() const {
    return "PulseOximeterHeartRateMonitor";
}

bool PulseOximeterHeartRateMonitor::isFingerDetected() {
    return fingerPresent;
}

float PulseOximeterHeartRateMonitor::getHeartRate() {
    return validHeartRate ? (float)heartRate : 0.0f;
}

float PulseOximeterHeartRateMonitor::getSpO2() {
    return validSPO2 ? (float)spo2 : 0.0f;
}

bool PulseOximeterHeartRateMonitor::isHeartRateValid() {
    return validHeartRate != 0;
}

bool PulseOximeterHeartRateMonitor::isSpO2Valid() {
    return validSPO2 != 0;
}

uint32_t PulseOximeterHeartRateMonitor::getIRValue() {
    return irValue;
}

void PulseOximeterHeartRateMonitor::calibrate() {
    Serial.println("PulseOximeterHeartRateMonitor: Calibrating...");
    reset();
    delay(1000);
    Serial.println("PulseOximeterHeartRateMonitor: Calibration complete");
}

void PulseOximeterHeartRateMonitor::fillBuffers() {
    // Read samples to fill buffer
    redBuffer[bufferIndex] = particleSensor.getRed();
    irBuffer[bufferIndex] = particleSensor.getIR();
    
    bufferIndex++;

    // Print progress
    if (bufferIndex % 25 == 0) {
        Serial.print("PulseOximeterHeartRateMonitor: Filling buffer... ");
        Serial.print(bufferIndex);
        Serial.print("/");
        Serial.println(BUFFER_LENGTH);
    }

    if (bufferIndex >= BUFFER_LENGTH) {
        bufferReady = true;
        bufferIndex = 0;
        Serial.println("PulseOximeterHeartRateMonitor: Buffer filled, calculating...");
        calculateMetrics();
        delay(1000);
    }
}

void PulseOximeterHeartRateMonitor::calculateMetrics() {
    // Calculate heart rate and SpO2 using Maxim algorithm
    maxim_heart_rate_and_oxygen_saturation(
        irBuffer, BUFFER_LENGTH,
        redBuffer,
        &spo2, &validSPO2,
        &heartRate, &validHeartRate
    );
}

void PulseOximeterHeartRateMonitor::printResults() {
    Serial.print("PulseOximeterHeartRateMonitor: ");

    if (validHeartRate) {
        Serial.print("HR=");
        Serial.print(heartRate);
        Serial.print(" BPM");
    } else {
        Serial.print("HR=--");
    }

    Serial.print(" | ");

    if (validSPO2) {
        Serial.print("SpO2=");
        Serial.print(spo2);
        Serial.print(" %");
    } else {
        Serial.print("SpO2=--");
    }

    Serial.print(" | IR=");
    Serial.println(irValue);
}

#endif
