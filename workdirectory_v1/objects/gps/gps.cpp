#include "medgpt_config.h"
#ifdef MEDGPT_GPS

#include "gps.h"

gps::gps()
    : Node(basename),
      display(SCREEN_WIDTH, SCREEN_HEIGHT, &Wire, OLED_RESET),
      displayMode(0),
      lastDisplaySwitch(0) {
}

bool gps::init() {
    Serial.begin(SERIAL_BAUD_RATE);
    Serial.println("GPS: Initializing...");

    // Initialize I2C
    Wire.begin(SDA_PIN, SCL_PIN);

    // Initialize OLED display
    if (!display.begin(SSD1306_SWITCHCAPVCC, SCREEN_ADDRESS)) {
        Serial.println("GPS: SSD1306 allocation failed");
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

    // Initialize GPS Serial
    Serial1.begin(GPS_BAUD_RATE, SERIAL_8N1, GPS_RX, GPS_TX);

    Serial.println("GPS: Initialized successfully");
    delay(1000);

    return true;
}

void gps::update() {
    updateTimestamp();

    // Read and encode GPS data
    getGPSData();

    // Update GPS variables
    updateGPSVariables();

    // Cycle display mode every DISPLAY_SWITCH_INTERVAL milliseconds
    if (millis() - lastDisplaySwitch >= DISPLAY_SWITCH_INTERVAL) {
        displayMode = (displayMode + 1) % DISPLAY_MODES;
        lastDisplaySwitch = millis();
    }

    // Update display
    updateDisplay();
}

void gps::reset() {
    displayMode = 0;
    lastDisplaySwitch = 0;
    display.clearDisplay();
    display.display();
    Serial.println("GPS: Reset");
}

String gps::getType() const {
    return "gps";
}

double gps::getLatitude() const {
    return gpsParser.location.lat();
}

double gps::getLongitude() const {
    return gpsParser.location.lng();
}

double gps::getAltitude() const {
    return gpsParser.altitude.meters();
}

double gps::getSpeed() const {
    return gpsParser.speed.kmph();
}

int gps::getSatellites() const {
    return gpsParser.satellites.value();
}

int gps::getHour() const {
    return gpsParser.time.hour();
}

int gps::getMinute() const {
    return gpsParser.time.minute();
}

int gps::getSecond() const {
    return gpsParser.time.second();
}

bool gps::isLocationValid() const {
    return gpsParser.location.isValid();
}

bool gps::isDateTimeValid() const {
    return gpsParser.time.isValid();
}

void gps::cycleDisplayMode() {
    displayMode = (displayMode + 1) % DISPLAY_MODES;
    lastDisplaySwitch = millis();
}

void gps::getGPSData() {
    unsigned long start = millis();
    while (Serial1.available() > 0 && (millis() - start < MAX_WAIT_TIME)) {
        char c = Serial1.read();
        gpsParser.encode(c);
    }
}

void gps::updateGPSVariables() {
    // GPS data is already parsed by TinyGPSPlus
    // This method can be used for additional processing if needed
    if (gpsParser.location.isUpdated()) {
        // Location has been updated
    }
    if (gpsParser.time.isUpdated()) {
        // Time has been updated
    }
}

void gps::updateDisplay() {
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
        default:
            displayLocationInfo();
            break;
    }
}

void gps::displayLocationInfo() {
    display.clearDisplay();
    display.setTextSize(1);
    display.setCursor(0, 0);
    display.println("LOCATION");
    display.println();

    if (gpsParser.location.isValid()) {
        display.print("Lat: ");
        display.println(gpsParser.location.lat(), LOCATION_DECIMAL_PLACES);
        display.print("Lng: ");
        display.println(gpsParser.location.lng(), LOCATION_DECIMAL_PLACES);
        display.print("Alt: ");
        display.print(gpsParser.altitude.meters(), ALTITUDE_DECIMAL_PLACES);
        display.println(" m");
        display.print("Speed: ");
        display.print(gpsParser.speed.kmph(), SPEED_DECIMAL_PLACES);
        display.println(" km/h");
    } else {
        display.println("No GPS fix");
        display.println("Searching...");
    }

    display.display();
}

void gps::displayTimeInfo() {
    display.clearDisplay();
    display.setTextSize(1);
    display.setCursor(0, 0);
    display.println("DATE & TIME");
    display.println();

    if (gpsParser.time.isValid() && gpsParser.date.isValid()) {
        // Display date
        display.print("Date: ");
        if (gpsParser.date.day() < 10) display.print("0");
        display.print(gpsParser.date.day());
        display.print("/");
        if (gpsParser.date.month() < 10) display.print("0");
        display.print(gpsParser.date.month());
        display.print("/");
        display.println(gpsParser.date.year());

        // Display time
        display.setTextSize(2);
        display.print(" ");
        if (gpsParser.time.hour() < 10) display.print("0");
        display.print(gpsParser.time.hour());
        display.print(":");
        if (gpsParser.time.minute() < 10) display.print("0");
        display.print(gpsParser.time.minute());
        display.print(":");
        if (gpsParser.time.second() < 10) display.print("0");
        display.println(gpsParser.time.second());

        display.setTextSize(1);
        display.println();
        display.println("     UTC");
    } else {
        display.println("No time data");
    }

    display.display();
}

void gps::displayStatsInfo() {
    display.clearDisplay();
    display.setTextSize(1);
    display.setCursor(0, 0);
    display.println("SATELLITE STATS");
    display.println();

    display.print("Satellites: ");
    if (gpsParser.satellites.isValid()) {
        display.println(gpsParser.satellites.value());
    } else {
        display.println("N/A");
    }

    display.print("HDOP: ");
    if (gpsParser.hdop.isValid()) {
        display.println(gpsParser.hdop.hdop(), HDOP_DECIMAL_PLACES);
    } else {
        display.println("N/A");
    }

    display.print("Chars: ");
    display.println(gpsParser.charsProcessed());

    display.print("Sentences: ");
    display.println(gpsParser.sentencesWithFix());

    display.print("Failed: ");
    display.println(gpsParser.failedChecksum());

    // Check if fix is recent
    if (gpsParser.location.isValid() && gpsParser.location.age() < RECENT_FIX_THRESHOLD_MS) {
        display.println();
        display.println("Fix: ACTIVE");
    }

    display.display();
}

#endif