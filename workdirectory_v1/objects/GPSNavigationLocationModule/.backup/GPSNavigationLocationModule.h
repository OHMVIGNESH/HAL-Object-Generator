#ifndef GPS_NAVIGATION_LOCATION_MODULE_H
#define GPS_NAVIGATION_LOCATION_MODULE_H

#include "Node.h"
#include <Wire.h>
#include <Adafruit_GFX.h>
#include <Adafruit_SSD1306.h>
#include <TinyGPSPlus.h>

/**
 * @brief NEO-6M GPS module with TinyGPSPlus parsing and SSD1306 OLED display
 * 
 * Displays location, time, and satellite stats on XIAO ESP32-S3
 */
class GPSNavigationLocationModule : public Node {
public:
    static constexpr const char* basename = "gps_nav";

    // Constructor
    GPSNavigationLocationModule();

    // Override base class methods
    bool init() override;
    void update() override;
    void reset() override;
    String getType() const override;

    // GPS-specific methods
    void getGPSData();
    void updateGPSVariables();
    void updateDisplay();
    void displayLocationInfo();
    void displayTimeInfo();
    void displayStatsInfo();
    
    // Getters
    double getLatitude() const;
    double getLongitude() const;
    float getAltitude() const;
    float getSpeed() const;
    int getSatellites() const;
    bool isLocationValid() const;

private:
    // Pin definitions
    int sdaPin;
    int sclPin;
    int gpsRxPin;
    int gpsTxPin;
    int oledReset;
    uint8_t screenAddress;

    // Display dimensions
    int screenWidth;
    int screenHeight;

    // Configuration
    int gpsBaudRate;
    int serialBaudRate;
    unsigned long displaySwitchInterval;
    unsigned long maxWaitTime;
    int displayModes;

    // Objects
    Adafruit_SSD1306 display;
    TinyGPSPlus gps;

    // State variables
    int displayMode;
    unsigned long lastDisplaySwitch;
    double latitude;
    double longitude;
    float altitude;
    float speedKmh;
    int satelliteCount;
    bool locationValid;
    int hour;
    int minute;
    int second;
    int day;
    int month;
    int year;
};

#endif // GPS_NAVIGATION_LOCATION_MODULE_H