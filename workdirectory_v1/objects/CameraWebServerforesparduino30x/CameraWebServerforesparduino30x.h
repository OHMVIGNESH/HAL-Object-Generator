#ifndef CAMERAWEBSERVERFORESPARDUINO30X_H
#define CAMERAWEBSERVERFORESPARDUINO30X_H

#include "Node.h"
#include "esp_camera.h"
#include <WiFi.h>

/**
 * @brief WiFi Camera Web Server for XIAO ESP32-S3
 * 
 * Camera streaming server using esp_camera with WiFi, supporting UXGA/JPEG 
 * capture via PSRAM and an HTTP web server interface
 */
class CameraWebServerforesparduino30x : public Node {
public:
    static constexpr const char* basename = "camera_web_server";

    // Constructor
    CameraWebServerforesparduino30x(const char* ssid, const char* password);

    // Override base class methods
    bool init() override;
    void update() override;
    void reset() override;
    String getType() const override;

    // Camera-specific methods
    bool startServer();
    void stopServer();
    bool isConnected() const;
    String getIPAddress() const;
    void setFrameSize(framesize_t size);
    void setJpegQuality(int quality);
    void setBrightness(int brightness);
    void setSaturation(int saturation);
    void setVFlip(bool enable);

private:
    // WiFi credentials
    const char* wifiSSID;
    const char* wifiPassword;

    // Camera configuration
    camera_config_t cameraConfig;
    sensor_t* cameraSensor;

    // Pin definitions
    int pinD0;
    int pinD1;
    int pinD2;
    int pinD3;
    int pinD4;
    int pinD5;
    int pinD6;
    int pinD7;
    int pinXCLK;
    int pinPCLK;
    int pinVSYNC;
    int pinHREF;
    int pinSCCBSDA;
    int pinSCCBSCL;
    int pinPWDN;
    int pinRESET;
    int pinLedFlash;

    // Configuration parameters
    int xclkFreqHz;
    int jpegQuality;
    int fbCount;
    framesize_t frameSize;

    // State
    bool serverStarted;

    // Helper methods
    void configureCameraPins();
    void configureCameraSettings();
    bool initializeCamera();
    bool connectToWiFi();
    void setupLedFlash(int pin);
    void startCameraServer();
};

#endif // CAMERAWEBSERVERFORESPARDUINO30X_H