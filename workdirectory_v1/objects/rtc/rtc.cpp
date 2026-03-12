#include "medgpt_config.h"
#ifdef MEDGPT_RTC

#include "rtc.h"

rtc::rtc(int sdaPin, int sclPin)
    : SensorNode(basename, sdaPin, 1000), sdaPin(sdaPin), sclPin(sclPin) {
}

bool rtc::init() {
    Serial.begin(115200);
    Serial.println("RTC: Initializing Real-Time Clock Module...");
    
    // Initialize I2C with specified pins
    Wire.begin(sdaPin, sclPin);
    
    // Initialize RTC
    if (!rtcModule.begin()) {
        Serial.println("RTC: ERROR - Could not find DS1307 RTC module!");
        return false;
    }
    
    // Check if RTC is running, if not, set the time
    if (!rtcModule.isrunning()) {
        Serial.println("RTC: RTC is NOT running, setting time from compile time...");
        adjustTime();
    } else {
        Serial.println("RTC: RTC is already running");
    }
    
    Serial.println("RTC: Initialized successfully");
    return true;
}

void rtc::update() {
    currentDateTime = rtcModule.now();
    printDateTime();
    updateTimestamp();
}

void rtc::reset() {
    Serial.println("RTC: Resetting - adjusting time to compile time");
    adjustTime();
}

int rtc::getRawValue() {
    // Return Unix timestamp as raw value
    return currentDateTime.unixtime();
}

String rtc::getType() const {
    return "rtc";
}

DateTime rtc::getCurrentTime() {
    return rtcModule.now();
}

int rtc::getYear() {
    return currentDateTime.year();
}

int rtc::getMonth() {
    return currentDateTime.month();
}

int rtc::getDay() {
    return currentDateTime.day();
}

int rtc::getHour() {
    return currentDateTime.hour();
}

int rtc::getMinute() {
    return currentDateTime.minute();
}

int rtc::getSecond() {
    return currentDateTime.second();
}

String rtc::getDateString() {
    String dateStr = "";
    dateStr += String(currentDateTime.year());
    dateStr += "/";
    if (currentDateTime.month() < 10) dateStr += "0";
    dateStr += String(currentDateTime.month());
    dateStr += "/";
    if (currentDateTime.day() < 10) dateStr += "0";
    dateStr += String(currentDateTime.day());
    return dateStr;
}

String rtc::getTimeString() {
    String timeStr = "";
    if (currentDateTime.hour() < 10) timeStr += "0";
    timeStr += String(currentDateTime.hour());
    timeStr += ":";
    if (currentDateTime.minute() < 10) timeStr += "0";
    timeStr += String(currentDateTime.minute());
    timeStr += ":";
    if (currentDateTime.second() < 10) timeStr += "0";
    timeStr += String(currentDateTime.second());
    return timeStr;
}

String rtc::getDateTimeString() {
    return getDateString() + " " + getTimeString();
}

bool rtc::isRunning() {
    return rtcModule.isrunning();
}

void rtc::adjustTime() {
    rtcModule.adjust(DateTime(F(__DATE__), F(__TIME__)));
    Serial.println("RTC: Time adjusted to compile time");
}

void rtc::printDateTime() {
    Serial.print("RTC: ");
    Serial.print(getDateString());
    Serial.print(" ");
    Serial.println(getTimeString());
}

#endif