#ifndef DISPLAY_H
#define DISPLAY_H

#include "ActuatorNode.h"
#include <Wire.h>
#include <Adafruit_GFX.h>
#include <Adafruit_SSD1306.h>

/**
 * @brief 128x32 monochrome OLED display driven by SSD1306 over I2C
 * Demonstrates graphics primitives, text, scrolling, bitmap, and animation
 */
class Display : public ActuatorNode {
public:
    static constexpr const char* basename = "display";

    // Constructor
    Display();

    // Override base class methods
    bool init() override;
    void update() override;
    void reset() override;
    void turnOn() override;
    void turnOff() override;
    String getType() const override;

    // Display-specific methods
    void drawPixelDemo();
    void testdrawline();
    void testdrawrect();
    void testfillrect();
    void testdrawcircle();
    void testfillcircle();
    void testdrawroundrect();
    void testfillroundrect();
    void testdrawtriangle();
    void testfilltriangle();
    void testdrawchar();
    void testdrawstyles();
    void testscrolltext();
    void testdrawbitmap();
    void testanimate(const uint8_t *bitmap, uint8_t w, uint8_t h);
    void clearScreen();
    void displayUpdate();

private:
    Adafruit_SSD1306 display;
    
    // Pin configuration
    static constexpr int OLED_RESET = -1;
    static constexpr uint8_t I2C_ADDRESS = 0x3C;
    
    // Display parameters
    static constexpr int SCREEN_WIDTH = 128;
    static constexpr int SCREEN_HEIGHT = 32;
    static constexpr int LOGO_WIDTH = 16;
    static constexpr int LOGO_HEIGHT = 16;
    static constexpr int NUM_FLAKES = 10;
    
    // Timing parameters
    static constexpr int SPLASH_DELAY_MS = 2000;
    static constexpr int PIXEL_DEMO_DELAY_MS = 2000;
    static constexpr int LINE_STEP_DELAY_MS = 1;
    static constexpr int LINE_PAUSE_DELAY_MS = 250;
    static constexpr int LINE_END_DELAY_MS = 2000;
    static constexpr int RECT_STEP_DELAY_MS = 1;
    static constexpr int RECT_END_DELAY_MS = 2000;
    static constexpr int CIRCLE_STEP_DELAY_MS = 1;
    static constexpr int CIRCLE_END_DELAY_MS = 2000;
    static constexpr int TRIANGLE_STEP_DELAY_MS = 1;
    static constexpr int TRIANGLE_END_DELAY_MS = 2000;
    static constexpr int CHAR_END_DELAY_MS = 2000;
    static constexpr int STYLES_END_DELAY_MS = 2000;
    static constexpr int SCROLL_INITIAL_DELAY_MS = 100;
    static constexpr int SCROLL_RUN_DELAY_MS = 2000;
    static constexpr int SCROLL_PAUSE_DELAY_MS = 1000;
    static constexpr int BITMAP_DISPLAY_DELAY_MS = 1000;
    static constexpr int INVERT_DELAY_MS = 1000;
    static constexpr int ANIMATE_FRAME_DELAY_MS = 200;
    static constexpr int ANIMATE_DELTA_Y_MIN = 1;
    static constexpr int ANIMATE_DELTA_Y_MAX = 6;
    
    // Logo bitmap (16x16)
    static const uint8_t logo_bmp[];
};

#endif // DISPLAY_H