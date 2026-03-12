#include "medgpt_config.h"
#ifdef MEDGPT_BPM180

#include "bpm180.h"

bpm180::bpm180(int sdaPin, int sclPin)
    : SensorNode(basename, sdaPin, LOOP_INTERVAL_MS),
      sdaPin(sdaPin),
      sclPin(sclPin),
      temperature(0.0),
      pressure(0),
      altitude(0.0),
      realAltitude(0.0) {
}

bool bpm180::init() {
    Serial.begin(SERIAL_BAUD_RATE);
    Serial.println("bpm180: Initializing BMP180 sensor...");
    
    delay(STARTUP_DELAY_MS);
    
    Wire.begin(sdaPin, sclPin);
    
    if (!bmp.begin()) {
        Serial.println("bpm180: Failed to initialize BMP180 sensor!");
        return false;
    }
    
    Serial.println("bpm180: BMP180 sensor initialized successfully");
    return true;
}

void bpm180::update() {
    temperature = bmp.readTemperature();
    pressure = bmp.readPressure();
    altitude = bmp.readAltitude();
    realAltitude = bmp.readAltitude(SEA_LEVEL_PRESSURE_PA);
    
    Serial.print("Temperature: ");
    Serial.print(temperature);
    Serial.println(" °C");
    
    Serial.print("Pressure: ");
    Serial.print(pressure);
    Serial.print(" Pa (");
    Serial.print(pressure / PRESSURE_HPA_DIVISOR);
    Serial.println(" hPa)");
    
    Serial.print("Altitude (default): ");
    Serial.print(altitude);
    Serial.println(" m");
    
    Serial.print("Altitude (sea level): ");
    Serial.print(realAltitude);
    Serial.println(" m");
    
    Serial.println("---");
    
    updateTimestamp();
}

void bpm180::reset() {
    temperature = 0.0;
    pressure = 0;
    altitude = 0.0;
    realAltitude = 0.0;
    Serial.println("bpm180: Sensor data reset");
}

int bpm180::getRawValue() {
    return static_cast<int>(pressure);
}

String bpm180::getType() const {
    return "bpm180";
}

float bpm180::readTemperature() {
    return temperature;
}

int32_t bpm180::readPressure() {
    return pressure;
}

float bpm180::readPressureHPa() {
    return pressure / PRESSURE_HPA_DIVISOR;
}

float bpm180::readAltitude() {
    return altitude;
}

float bpm180::readRealAltitude() {
    return realAltitude;
}

#endif