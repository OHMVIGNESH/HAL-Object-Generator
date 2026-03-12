#include "medgpt_config.h"
#ifdef MEDGPT_SPO2

#include "spo2.h"

spo2::spo2(int sdaPin, int sclPin)
    : SensorNode(basename, sdaPin, 100),
      sdaPin(sdaPin),
      sclPin(sclPin),
      spo2Value(0),
      validSPO2(0),
      heartRate(0),
      validHeartRate(0),
      irValue(0) {
    // Initialize buffers
    for (int i = 0; i < BUFFER_LENGTH; i++) {
        irBuffer[i] = 0;
        redBuffer[i] = 0;
    }
}

bool spo2::init() {
    Serial.println("spo2: Initializing MAX30102 sensor...");
    
    // Initialize I2C with custom pins
    Wire.begin(sdaPin, sclPin);
    
    // Initialize sensor
    if (!particleSensor.begin(Wire, I2C_SPEED_FAST)) {
        Serial.println("spo2: MAX30102 sensor not found!");
        return false;
    }
    
    // Configure sensor
    particleSensor.setup(LED_BRIGHTNESS, SAMPLE_AVERAGE, LED_MODE, 
                         SAMPLE_RATE, PULSE_WIDTH, ADC_RANGE);
    
    Serial.println("spo2: Initialized successfully");
    Serial.println("spo2: Place finger on sensor...");
    
    delay(1000);
    
    return true;
}

void spo2::update() {
    updateTimestamp();
    
    // Read IR value to check for finger presence
    irValue = particleSensor.getIR();
    
    // Check if finger is detected
    if (irValue < FINGER_DETECT_THRESHOLD) {
        // No finger detected
        validSPO2 = 0;
        validHeartRate = 0;
        return;
    }
    
    // Finger detected - collect samples and calculate metrics
    collectSamples();
    calculateMetrics();
}

void spo2::reset() {
    spo2Value = 0;
    validSPO2 = 0;
    heartRate = 0;
    validHeartRate = 0;
    irValue = 0;
    
    // Clear buffers
    for (int i = 0; i < BUFFER_LENGTH; i++) {
        irBuffer[i] = 0;
        redBuffer[i] = 0;
    }
}

int spo2::getRawValue() {
    return static_cast<int>(irValue);
}

String spo2::getType() const {
    return "spo2";
}

float spo2::getHeartRate() const {
    return static_cast<float>(heartRate);
}

float spo2::getSpO2() const {
    return static_cast<float>(spo2Value);
}

bool spo2::isValidHeartRate() const {
    return validHeartRate == 1;
}

bool spo2::isValidSpO2() const {
    return validSPO2 == 1;
}

bool spo2::isFingerDetected() const {
    return irValue >= FINGER_DETECT_THRESHOLD;
}

uint32_t spo2::getIRValue() const {
    return irValue;
}

void spo2::collectSamples() {
    // Collect first set of samples
    for (uint8_t i = 0; i < BUFFER_LENGTH; i++) {
        while (!particleSensor.available()) {
            particleSensor.check();
        }
        
        redBuffer[i] = particleSensor.getRed();
        irBuffer[i] = particleSensor.getIR();
        particleSensor.nextSample();
        
        // Print progress every 25 samples
        if (i % 25 == 0) {
            Serial.print("spo2: Collecting sample ");
            Serial.print(i);
            Serial.print("/");
            Serial.println(BUFFER_LENGTH);
        }
    }
}

void spo2::calculateMetrics() {
    // Calculate heart rate and SpO2
    maxim_heart_rate_and_oxygen_saturation(
        irBuffer, 
        BUFFER_LENGTH, 
        redBuffer, 
        &spo2Value, 
        &validSPO2, 
        &heartRate, 
        &validHeartRate
    );
    
    // Print results
    if (validHeartRate) {
        Serial.print("spo2: Heart Rate = ");
        Serial.print(heartRate);
        Serial.println(" bpm");
    }
    
    if (validSPO2) {
        Serial.print("spo2: SpO2 = ");
        Serial.print(spo2Value);
        Serial.println(" %");
    }
    
    Serial.print("spo2: IR Value = ");
    Serial.println(irValue);
    
    // Shift buffer for continuous monitoring
    for (uint8_t i = 25; i < BUFFER_LENGTH; i++) {
        redBuffer[i - 25] = redBuffer[i];
        irBuffer[i - 25] = irBuffer[i];
    }
    
    // Read new samples
    for (uint8_t i = 75; i < BUFFER_LENGTH; i++) {
        while (!particleSensor.available()) {
            particleSensor.check();
        }
        
        redBuffer[i] = particleSensor.getRed();
        irBuffer[i] = particleSensor.getIR();
        particleSensor.nextSample();
    }
}

#endif