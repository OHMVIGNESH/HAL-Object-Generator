#include "medgpt_config.h"
#ifdef MEDGPT_TEMP

#include "temp.h"

temp::temp(int sdaPin, int sclPin)
    : SensorNode(basename, sdaPin, 100),
      pinSDA(sdaPin),
      pinSCL(sclPin),
      lastAmbientC(0.0),
      lastObjectC(0.0),
      emissivity(0.0),
      lastReadTime(0) {
}

bool temp::init() {
    Serial.begin(9600);
    while (!Serial);
    
    Serial.println("temp: Initializing MLX90614 IR Temperature Sensor...");
    
    // Initialize I2C with specified pins
    Wire.begin(pinSDA, pinSCL);
    
    // Initialize MLX90614 sensor
    if (!mlx.begin()) {
        Serial.println("temp: Failed to initialize MLX90614 sensor!");
        return false;
    }
    
    // Read and display emissivity
    emissivity = mlx.readEmissivity();
    Serial.print("temp: Emissivity = ");
    Serial.println(emissivity);
    
    Serial.println("temp: Initialized successfully");
    return true;
}

void temp::update() {
    unsigned long currentTime = millis();
    
    // Check if it's time to read the sensor
    if (currentTime - lastReadTime >= SAMPLE_INTERVAL_MS) {
        lastAmbientC = mlx.readAmbientTempC();
        lastObjectC = mlx.readObjectTempC();
        lastReadTime = currentTime;
        
        updateTimestamp();
    }
}

void temp::reset() {
    lastAmbientC = 0.0;
    lastObjectC = 0.0;
    lastReadTime = 0;
    Serial.println("temp: Reset");
}

int temp::getRawValue() {
    // Return object temperature in degrees Celsius as integer
    return static_cast<int>(lastObjectC);
}

String temp::getType() const {
    return "temp";
}

float temp::readAmbientTempC() {
    return mlx.readAmbientTempC();
}

float temp::readObjectTempC() {
    return mlx.readObjectTempC();
}

float temp::readAmbientTempF() {
    return mlx.readAmbientTempF();
}

float temp::readObjectTempF() {
    return mlx.readObjectTempF();
}

float temp::readEmissivity() {
    return mlx.readEmissivity();
}

#endif