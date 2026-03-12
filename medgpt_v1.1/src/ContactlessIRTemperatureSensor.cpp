#include "medgpt_config.h"
#ifdef MEDGPT_CONTACTLESS_IR_TEMPERATURE_SENSOR

#include "ContactlessIRTemperatureSensor.h"
#include <Wire.h>

ContactlessIRTemperatureSensor::ContactlessIRTemperatureSensor(int sdaPin, int sclPin)
    : SensorNode(basename, sdaPin, SAMPLE_INTERVAL_MS),
      sdaPin(sdaPin),
      sclPin(sclPin),
      lastAmbientTempC(0.0),
      lastObjectTempC(0.0),
      lastAmbientTempF(0.0),
      lastObjectTempF(0.0),
      emissivity(0.0) {
}

bool ContactlessIRTemperatureSensor::init() {
    Serial.println("ContactlessIRTemperatureSensor: Initializing...");
    
    // Initialize I2C with specified pins
    Wire.begin(sdaPin, sclPin);
    
    // Initialize MLX90614 sensor
    if (!mlx.begin()) {
        Serial.println("ContactlessIRTemperatureSensor: Failed to initialize MLX90614!");
        return false;
    }
    
    // Read and store emissivity
    emissivity = mlx.readEmissivity();
    Serial.print("ContactlessIRTemperatureSensor: Emissivity = ");
    Serial.println(emissivity);
    
    Serial.println("ContactlessIRTemperatureSensor: Initialized successfully");
    return true;
}

void ContactlessIRTemperatureSensor::update() {
    updateTimestamp();
    
    // Read all temperature values
    lastAmbientTempC = mlx.readAmbientTempC();
    lastObjectTempC = mlx.readObjectTempC();
    lastAmbientTempF = mlx.readAmbientTempF();
    lastObjectTempF = mlx.readObjectTempF();
    
    // Print results to serial
    Serial.print("Ambient: ");
    Serial.print(lastAmbientTempC);
    Serial.print("°C / ");
    Serial.print(lastAmbientTempF);
    Serial.print("°F | Object: ");
    Serial.print(lastObjectTempC);
    Serial.print("°C / ");
    Serial.print(lastObjectTempF);
    Serial.println("°F");
}

void ContactlessIRTemperatureSensor::reset() {
    lastAmbientTempC = 0.0;
    lastObjectTempC = 0.0;
    lastAmbientTempF = 0.0;
    lastObjectTempF = 0.0;
    Serial.println("ContactlessIRTemperatureSensor: Reset");
}

int ContactlessIRTemperatureSensor::getRawValue() {
    // Return object temperature in Celsius as integer (scaled by 10 for precision)
    return static_cast<int>(lastObjectTempC * 10);
}

String ContactlessIRTemperatureSensor::getType() const {
    return "ContactlessIRTemperatureSensor";
}

float ContactlessIRTemperatureSensor::readAmbientTempC() {
    lastAmbientTempC = mlx.readAmbientTempC();
    return lastAmbientTempC;
}

float ContactlessIRTemperatureSensor::readObjectTempC() {
    lastObjectTempC = mlx.readObjectTempC();
    return lastObjectTempC;
}

float ContactlessIRTemperatureSensor::readAmbientTempF() {
    lastAmbientTempF = mlx.readAmbientTempF();
    return lastAmbientTempF;
}

float ContactlessIRTemperatureSensor::readObjectTempF() {
    lastObjectTempF = mlx.readObjectTempF();
    return lastObjectTempF;
}

float ContactlessIRTemperatureSensor::readEmissivity() {
    emissivity = mlx.readEmissivity();
    return emissivity;
}

#endif
