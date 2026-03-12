#include "medgpt_config.h"
#ifdef MEDGPT_DISPLAY

#include "Display.h"

// Logo bitmap definition (16x16)
const uint8_t Display::logo_bmp[] = {
    0b00000000, 0b11000000,
    0b00000001, 0b11000000,
    0b00000001, 0b11000000,
    0b00000011, 0b11100000,
    0b11110011, 0b11100000,
    0b11111110, 0b11111000,
    0b01111110, 0b11111111,
    0b00110011, 0b10011111,
    0b00011111, 0b11111100,
    0b00001101, 0b01110000,
    0b00011011, 0b10100000,
    0b00111111, 0b11100000,
    0b00111111, 0b11110000,
    0b01111100, 0b11110000,
    0b01110000, 0b01110000,
    0b00000000, 0b00110000
};

Display::Display()
    : ActuatorNode(basename, -1),
      display(SCREEN_WIDTH, SCREEN_HEIGHT, &Wire, OLED_RESET) {
}

bool Display::init() {
    Serial.println("Display: Initializing OLED...");
    
    // Initialize display with I2C address
    if (!display.begin(SSD1306_SWITCHCAPVCC, I2C_ADDRESS)) {
        Serial.println("Display: SSD1306 allocation failed");
        return false;
    }
    
    Serial.println("Display: Initialized successfully");
    
    // Show initial display buffer contents (Adafruit splash screen)
    display.display();
    delay(SPLASH_DELAY_MS);
    
    // Clear the buffer
    display.clearDisplay();
    
    // Draw a single pixel
    display.drawPixel(10, 10, SSD1306_WHITE);
    display.display();
    delay(PIXEL_DEMO_DELAY_MS);
    
    // Run all test functions
    testdrawline();
    testdrawrect();
    testfillrect();
    testdrawcircle();
    testfillcircle();
    testdrawroundrect();
    testfillroundrect();
    testdrawtriangle();
    testfilltriangle();
    testdrawchar();
    testdrawstyles();
    testscrolltext();
    testdrawbitmap();
    
    // Invert and restore display
    display.invertDisplay(true);
    delay(INVERT_DELAY_MS);
    display.invertDisplay(false);
    delay(INVERT_DELAY_MS);
    
    // Test animation
    testanimate(logo_bmp, LOGO_WIDTH, LOGO_HEIGHT);
    
    return true;
}

void Display::update() {
    updateTimestamp();
}

void Display::reset() {
    display.clearDisplay();
    display.display();
}

void Display::turnOn() {
    display.ssd1306_command(SSD1306_DISPLAYON);
}

void Display::turnOff() {
    display.ssd1306_command(SSD1306_DISPLAYOFF);
}

String Display::getType() const {
    return "Display";
}

void Display::clearScreen() {
    display.clearDisplay();
}

void Display::displayUpdate() {
    display.display();
}

void Display::testdrawline() {
    display.clearDisplay();
    
    for (int16_t i = 0; i < SCREEN_WIDTH; i += 4) {
        display.drawLine(0, 0, i, SCREEN_HEIGHT - 1, SSD1306_WHITE);
        display.display();
        delay(LINE_STEP_DELAY_MS);
    }
    for (int16_t i = 0; i < SCREEN_HEIGHT; i += 4) {
        display.drawLine(0, 0, SCREEN_WIDTH - 1, i, SSD1306_WHITE);
        display.display();
        delay(LINE_STEP_DELAY_MS);
    }
    delay(LINE_PAUSE_DELAY_MS);
    
    display.clearDisplay();
    
    for (int16_t i = 0; i < SCREEN_WIDTH; i += 4) {
        display.drawLine(0, SCREEN_HEIGHT - 1, i, 0, SSD1306_WHITE);
        display.display();
        delay(LINE_STEP_DELAY_MS);
    }
    for (int16_t i = SCREEN_HEIGHT - 1; i >= 0; i -= 4) {
        display.drawLine(0, SCREEN_HEIGHT - 1, SCREEN_WIDTH - 1, i, SSD1306_WHITE);
        display.display();
        delay(LINE_STEP_DELAY_MS);
    }
    delay(LINE_PAUSE_DELAY_MS);
    
    display.clearDisplay();
    
    for (int16_t i = SCREEN_WIDTH - 1; i >= 0; i -= 4) {
        display.drawLine(SCREEN_WIDTH - 1, SCREEN_HEIGHT - 1, i, 0, SSD1306_WHITE);
        display.display();
        delay(LINE_STEP_DELAY_MS);
    }
    for (int16_t i = SCREEN_HEIGHT - 1; i >= 0; i -= 4) {
        display.drawLine(SCREEN_WIDTH - 1, SCREEN_HEIGHT - 1, 0, i, SSD1306_WHITE);
        display.display();
        delay(LINE_STEP_DELAY_MS);
    }
    delay(LINE_PAUSE_DELAY_MS);
    
    display.clearDisplay();
    
    for (int16_t i = 0; i < SCREEN_HEIGHT; i += 4) {
        display.drawLine(SCREEN_WIDTH - 1, 0, 0, i, SSD1306_WHITE);
        display.display();
        delay(LINE_STEP_DELAY_MS);
    }
    for (int16_t i = 0; i < SCREEN_WIDTH; i += 4) {
        display.drawLine(SCREEN_WIDTH - 1, 0, i, SCREEN_HEIGHT - 1, SSD1306_WHITE);
        display.display();
        delay(LINE_STEP_DELAY_MS);
    }
    
    delay(LINE_END_DELAY_MS);
}

void Display::testdrawrect() {
    display.clearDisplay();
    
    for (int16_t i = 0; i < SCREEN_HEIGHT / 2; i += 2) {
        display.drawRect(i, i, SCREEN_WIDTH - 2 * i, SCREEN_HEIGHT - 2 * i, SSD1306_WHITE);
        display.display();
        delay(RECT_STEP_DELAY_MS);
    }
    
    delay(RECT_END_DELAY_MS);
}

void Display::testfillrect() {
    display.clearDisplay();
    
    for (int16_t i = 0; i < SCREEN_HEIGHT / 2; i += 3) {
        display.fillRect(i, i, SCREEN_WIDTH - i * 2, SCREEN_HEIGHT - i * 2, SSD1306_INVERSE);
        display.display();
        delay(RECT_STEP_DELAY_MS);
    }
    
    delay(RECT_END_DELAY_MS);
}

void Display::testdrawcircle() {
    display.clearDisplay();
    
    for (int16_t i = 0; i < max(SCREEN_WIDTH, SCREEN_HEIGHT) / 2; i += 2) {
        display.drawCircle(SCREEN_WIDTH / 2, SCREEN_HEIGHT / 2, i, SSD1306_WHITE);
        display.display();
        delay(CIRCLE_STEP_DELAY_MS);
    }
    
    delay(CIRCLE_END_DELAY_MS);
}

void Display::testfillcircle() {
    display.clearDisplay();
    
    for (int16_t i = max(SCREEN_WIDTH, SCREEN_HEIGHT) / 2; i > 0; i -= 3) {
        display.fillCircle(SCREEN_WIDTH / 2, SCREEN_HEIGHT / 2, i, SSD1306_INVERSE);
        display.display();
        delay(CIRCLE_STEP_DELAY_MS);
    }
    
    delay(CIRCLE_END_DELAY_MS);
}

void Display::testdrawroundrect() {
    display.clearDisplay();
    
    for (int16_t i = 0; i < SCREEN_HEIGHT / 2 - 2; i += 2) {
        display.drawRoundRect(i, i, SCREEN_WIDTH - 2 * i, SCREEN_HEIGHT - 2 * i,
                            SCREEN_HEIGHT / 4, SSD1306_WHITE);
        display.display();
        delay(RECT_STEP_DELAY_MS);
    }
    
    delay(RECT_END_DELAY_MS);
}

void Display::testfillroundrect() {
    display.clearDisplay();
    
    for (int16_t i = 0; i < SCREEN_HEIGHT / 2 - 2; i += 2) {
        display.fillRoundRect(i, i, SCREEN_WIDTH - 2 * i, SCREEN_HEIGHT - 2 * i,
                            SCREEN_HEIGHT / 4, SSD1306_INVERSE);
        display.display();
        delay(RECT_STEP_DELAY_MS);
    }
    
    delay(RECT_END_DELAY_MS);
}

void Display::testdrawtriangle() {
    display.clearDisplay();
    
    for (int16_t i = 0; i < max(SCREEN_WIDTH, SCREEN_HEIGHT) / 2; i += 5) {
        display.drawTriangle(
            SCREEN_WIDTH / 2, SCREEN_HEIGHT / 2 - i,
            SCREEN_WIDTH / 2 - i, SCREEN_HEIGHT / 2 + i,
            SCREEN_WIDTH / 2 + i, SCREEN_HEIGHT / 2 + i, SSD1306_WHITE);
        display.display();
        delay(TRIANGLE_STEP_DELAY_MS);
    }
    
    delay(TRIANGLE_END_DELAY_MS);
}

void Display::testfilltriangle() {
    display.clearDisplay();
    
    for (int16_t i = max(SCREEN_WIDTH, SCREEN_HEIGHT) / 2; i > 0; i -= 5) {
        display.fillTriangle(
            SCREEN_WIDTH / 2, SCREEN_HEIGHT / 2 - i,
            SCREEN_WIDTH / 2 - i, SCREEN_HEIGHT / 2 + i,
            SCREEN_WIDTH / 2 + i, SCREEN_HEIGHT / 2 + i, SSD1306_INVERSE);
        display.display();
        delay(TRIANGLE_STEP_DELAY_MS);
    }
    
    delay(TRIANGLE_END_DELAY_MS);
}

void Display::testdrawchar() {
    display.clearDisplay();
    
    display.setTextSize(1);
    display.setTextColor(SSD1306_WHITE);
    display.setCursor(0, 0);
    
    for (uint8_t i = 0; i < 168; i++) {
        if (i == '\n') display.write(' ');
        else display.write(i);
    }
    
    display.display();