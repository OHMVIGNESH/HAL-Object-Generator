#include "medgpt_config.h"
#ifdef MEDGPT_DHT22

#include "DHT22.h"

DHT22::DHT22(int dataPin)
    : SensorNode(basename, dataPin, 100),
      dht(dataPin, DHT22),
      dataPin(dataPin),
      lastReadTime(0),
      lastTemperature(0.0),
      lastHumidity(0.0) {
}

bool DHT22::init() {
    Serial.println("DHT22: Initializing...");
    
    dht.begin();
    delay(2000);
    
    // Test read
    float temp = dht.readTemperature();
    float hum = dht.readHumidity();
    
    if (isnan(temp) || isnan(hum)) {
        Serial.println("DHT22: Initialization failed - sensor not responding");
        return false;
    }
    
    lastTemperature = temp;
    lastHumidity = hum;
    lastReadTime = millis();
    
    Serial.println("DHT22: Initialized successfully");
    Serial.print("DHT22: Temperature = ");
    Serial.print(temp);
    Serial.println(" °C");
    Serial.print("DHT22: Humidity = ");
    Serial.print(hum);
    Serial.println(" %");
    
    return true;
}

void DHT22::update() {
    unsigned long currentTime = millis();
    
    if (currentTime - lastReadTime >= MIN_READ_INTERVAL) {
        float temp = dht.readTemperature();
        float hum = dht.readHumidity();
        
        if (!isnan(temp) && !isnan(hum)) {
            lastTemperature = temp;
            lastHumidity = hum;
            lastReadTime = currentTime;
        }
    }
    
    updateTimestamp();
}

void DHT22::reset() {
    lastTemperature = 0.0;
    lastHumidity = 0.0;
    lastReadTime = 0;
}

int DHT22::getRawValue() {
    return (int)(lastTemperature * 10);
}

String DHT22::getType() const {
    return "DHT22";
}

float DHT22::readTemperature() {
    unsigned long currentTime = millis();
    
    if (currentTime - lastReadTime >= MIN_READ_INTERVAL) {
        float temp = dht.readTemperature();
        
        if (!isnan(temp)) {
            lastTemperature = temp;
            lastReadTime = currentTime;
        }
    }
    
    return lastTemperature;
}

float DHT22::readHumidity() {
    unsigned long currentTime = millis();
    
    if (currentTime - lastReadTime >= MIN_READ_INTERVAL) {
        float hum = dht.readHumidity();
        
        if (!isnan(hum)) {
            lastHumidity = hum;
            lastReadTime = currentTime;
        }
    }
    
    return lastHumidity;
}

#endif