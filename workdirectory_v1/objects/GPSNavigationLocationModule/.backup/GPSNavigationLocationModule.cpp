#include "medgpt_config.h"
#ifdef MEDGPT_GPS_NAVIGATION_LOCATION_MODULE

#include "GPSNavigationLocationModule.h"

GPSNavigationLocationModule::GPSNavigationLocationModule()
    : Node(basename),
      sdaPin(5),
      sclPin(6),
      gpsRxPin(7),
      gpsTxPin(8),
      oledReset(-1),
      screenAddress(0x3C),
      screenWidth(128),
      screenHeight(64),
      gpsBaudRate(9600),
      serialBaudRate(115200),
      displaySwitchInterval(3000),
      maxWaitTime(1000),
      displayModes(3),
      display(screenWidth, screenHeight, &Wire, oledReset),
      displayMode(0),
      lastDisplaySwitch(0),
      latitude(0.0),
      longitude(0.0),
      altitude(0.0),
      speedKmh(0.0),
      satelliteCount(0),
      locationValid(false),
      hour(0),
      minute(0),
      second(0),
      day(0),
      month(0),
      year(0) {
}

bool GPSNavigationLocationModule::init() {
    Serial.println("GPSNavigationLocationModule: Initializing...");
    
    // Initialize Serial
    Serial.begin(serialBaudRate);
    delay(100);
    
    // Initialize I2C
    Wire.begin(sdaPin, sclPin);
    delay(100);
    
    // Initialize OLED display
    if (!display.begin(SSD1306_SWITCHCAPVCC, screenAddress)) {
        Serial.println("GPSNavigationLocationModule: SSD1306 allocation failed");
        return false;
    }
    
    display.setRotation(0);
    display.clearDisplay();
    display.setTextColor(SSD1306_WHITE);
    display.setTextSize(1);
    display.setCursor(0, 0);
    display.println("GPS Module");
    display.println("Initializing...");
    display.display();
    
    // Initialize GPS Serial (D7 = RX, D6 = TX on XIAO ESP32-S3)
    Serial1.begin(gpsBaudRate, SERIAL_8N1, D7, D6);
    delay(100);
    
    Serial.println("GPSNavigationLocationModule: Initialized successfully");
    
    delay(1000);
    return true;
}

void GPSNavigationLocationModule::update() {
    updateTimestamp();
    
    // Read GPS data
    getGPSData();
    
    // Update GPS variables
    updateGPSVariables();
    
    // Check if it's time to switch display mode
    if (millis() - lastDisplaySwitch > displaySwitchInterval) {
        displayMode = (displayMode + 1) % displayModes;
        lastDisplaySwitch = millis();
    }
    
    // Update display based on current mode
    updateDisplay();
}

void GPSNavigationLocationModule::reset() {
    displayMode = 0;
    lastDisplaySwitch = 0;
    latitude = 0.0;
    longitude = 0.0;
    altitude = 0.0;
    speedKmh = 0.0;
    satelliteCount = 0;
    locationValid = false;
    
    display.clearDisplay();
    display.setCursor(0, 0);
    display.println("GPS Reset");
    display.display();
}

String GPSNavigationLocationModule::getType() const {
    return "GPSNavigationLocationModule";
}

void GPSNavigationLocationModule::getGPSData() {
    unsigned long startTime = millis();
    
    while (Serial1.available() > 0 && (millis() - startTime < maxWaitTime)) {
        char c = Serial1.read();
        gps.encode(c);
    }
}

void GPSNavigationLocationModule::updateGPSVariables() {
    if (gps.location.isValid()) {
        latitude = gps.location.lat();
        longitude = gps.location.lng();
        locationValid = true;
    } else {
        locationValid = false;
    }
    
    if (gps.altitude.isValid()) {
        altitude = gps.altitude.meters();
    }
    
    if (gps.speed.isValid()) {
        speedKmh = gps.speed.kmph();
    }
    
    if (gps.satellites.isValid()) {
        satelliteCount = gps.satellites.value();
    }
    
    if (gps.time.isValid()) {
        hour = gps.time.hour();
        minute = gps.time.minute();
        second = gps.time.second();
    }
    
    if (gps.date.isValid()) {
        day = gps.date.day();
        month = gps.date.month();
        year = gps.date.year();
    }
}

void GPSNavigationLocationModule::updateDisplay() {
    switch (displayMode) {
        case 0:
            displayLocationInfo();
            break;
        case 1:
            displayTimeInfo();
            break;
        case 2:
            displayStatsInfo();
            break;
    }
}

void GPSNavigationLocationModule::displayLocationInfo() {
    display.clearDisplay();
    display.setTextSize(1);
    display.setCursor(0, 0);
    display.println("=== LOCATION ===");
    
    if (locationValid) {
        display.print("Lat: ");
        display.println(latitude, 6);
        display.print("Lon: ");
        display.println(longitude, 6);
        display.print("Alt: ");
        display.print(altitude, 1);
        display.println(" m");
        display.print("Speed: ");
        display.print(speedKmh, 1);
        display.println(" km/h");
    } else {
        display.println("");
        display.println("No GPS Fix");
        display.println("");
        display.print("Sats: ");
        display.println(satelliteCount);
    }
    
    display.display();
}

void GPSNavigationLocationModule::displayTimeInfo() {
    display.clearDisplay();
    display.setTextSize(1);
    display.setCursor(0, 0);
    display.println("==== TIME ====");
    display.println("");
    
    if (gps.time.isValid() && gps.date.isValid()) {
        display.setTextSize(2);
        display.print(hour < 10 ? "0" : "");
        display.print(hour);
        display.print(":");
        display.print(minute < 10 ? "0" : "");
        display.print(minute);
        display.print(":");
        display.print(second < 10 ? "0" : "");
        display.println(second);
        
        display.setTextSize(1);
        display.println("");
        display.print(day);
        display.print("/");
        display.print(month);
        display.print("/");
        display.println(year);
    } else {
        display.setTextSize(1);
        display.println("No Time Data");
    }
    
    display.display();
}

void GPSNavigationLocationModule::displayStatsInfo() {
    display.clearDisplay();
    display.setTextSize(1);
    display.setCursor(0, 0);
    display.println("==== STATS ====");
    display.println("");
    
    display.print("Satellites: ");
    display.println(satelliteCount);
    display.println("");
    
    display.print("Chars: ");
    display.println(gps.charsProcessed());
    
    display.print("Sentences: ");
    display.println(gps.sentencesWithFix());
    
    display.print("Failed: ");
    display.println(gps.failedChecksum());
    
    display.display();
}

double GPSNavigationLocationModule::getLatitude() const {
    return latitude;
}

double GPSNavigationLocationModule::getLongitude() const {
    return longitude;
}

float GPSNavigationLocationModule::getAltitude() const {
    return altitude;
}

float GPSNavigationLocationModule::getSpeed() const {
    return speedKmh;
}

int GPSNavigationLocationModule::getSatellites() const {
    return satelliteCount;
}

bool GPSNavigationLocationModule::isLocationValid() const {
    return locationValid;
}

#endif