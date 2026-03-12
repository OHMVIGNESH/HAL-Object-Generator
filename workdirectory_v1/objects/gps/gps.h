#ifndef GPS_H
#define GPS_H

#include "Node.h"
#include <Wire.h>
#include <Adafruit_GFX.h>
#include <Adafruit_SSD1306.h>
#include <TinyGPSPlus.h>

/**
 * @brief GPS Navigation & Location Module using NEO-6M and SSD1306 OLED
 */
class gps : public Node {
public:
    static constexpr const char* basename = "gps";

    // Constructor
    gps();

    // Override base class methods
    bool init() override;
    void update() override;
    void reset() override;
    String getType() const override;

    // GPS-specific methods
    double getLatitude() const;
    double getLongitude() const;
    double getAltitude() const;
    double getSpeed() const;
    int getSatellites() const;
    int getHour() const;
    int getMinute() const;
    int getSecond() const;
    bool isLocationValid() const;
    bool isDateTimeValid() const;
    void cycleDisplayMode();

private:
    // Pin definitions
    static const int SDA_PIN = 5;
    static const int SCL_PIN = 6;
    static const int OLED_RESET = -1;
    static const int GPS_RX = 7;
    static const int GPS_TX = 8;

    // Display configuration
    static const int SCREEN_WIDTH = 128;
    static const int SCREEN_HEIGHT = 64;
    static const uint8_t SCREEN_ADDRESS = 0x3C;

    // GPS configuration
    static const int GPS_BAUD_RATE = 9600;
    static const int SERIAL_BAUD_RATE = 115200;

    // Display timing
    static const unsigned long DISPLAY_SWITCH_INTERVAL = 3000;
    static const unsigned long MAX_WAIT_TIME = 1000;
    static const int DISPLAY_MODES = 3;

    // Precision settings
    static const int LOCATION_DECIMAL_PLACES = 6;
    static const int ALTITUDE_DECIMAL_PLACES = 1;
    static const int SPEED_DECIMAL_PLACES = 1;
    static const int HDOP_DECIMAL_PLACES = 1;
    static const unsigned long RECENT_FIX_THRESHOLD_MS = 60000;

    // Hardware objects
    Adafruit_SSD1306 display;
    TinyGPSPlus gpsParser;

    // Display state
    int displayMode;
    unsigned long lastDisplaySwitch;

    // Helper methods
    void getGPSData();
    void updateGPSVariables();
    void updateDisplay();
    void displayLocationInfo();
    void displayTimeInfo();
    void displayStatsInfo();
};

#endif // GPS_H