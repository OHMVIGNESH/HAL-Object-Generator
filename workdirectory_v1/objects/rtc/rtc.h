#ifndef RTC_H
#define RTC_H

#include "SensorNode.h"
#include <Wire.h>
#include <RTClib.h>

/**
 * @brief Real-Time Clock Module using DS1307 over I2C
 * Reads date and time from RTC with automatic time-set if not running
 */
class rtc : public SensorNode {
public:
    static constexpr const char* basename = "rtc";

    // Constructor
    rtc(int sdaPin = 5, int sclPin = 6);

    // Override base class methods
    bool init() override;
    void update() override;
    void reset() override;
    int getRawValue() override;
    String getType() const override;

    // RTC-specific methods
    DateTime getCurrentTime();
    int getYear();
    int getMonth();
    int getDay();
    int getHour();
    int getMinute();
    int getSecond();
    String getDateString();
    String getTimeString();
    String getDateTimeString();
    bool isRunning();

private:
    RTC_DS1307 rtcModule;
    int sdaPin;
    int sclPin;
    DateTime currentDateTime;
    
    void adjustTime();
    void printDateTime();
};

#endif // RTC_H