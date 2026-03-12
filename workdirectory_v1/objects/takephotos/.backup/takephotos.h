#ifndef TAKEPHOTOS_H
#define TAKEPHOTOS_H

#include "Node.h"
#include "esp_camera.h"
#include "FS.h"
#include "SD.h"
#include "SPI.h"

/**
 * @brief XIAO ESP32S3 camera module capturing JPEG photos to SD card via serial commands
 */
class takephotos : public Node {
public:
    static constexpr const char* basename = "takephotos";

    // Constructor
    takephotos();

    // Override base class methods
    bool init() override;
    void update() override;
    void reset() override;
    String getType() const override;

    // Photo capture methods
    bool capturePhoto();
    bool captureMultiple(int count, int delayMs);
    int getTotalPhotoCount() const;
    void showPhotoCount();

private:
    // Camera configuration
    camera_config_t config;
    
    // SD card configuration
    static const int SD_CS_PIN = 21;
    
    // Photo management
    int photoCount;
    
    // Helper methods
    bool initCamera();
    bool initSDCard();
    bool writeFile(fs::FS &fs, const char *path, uint8_t *data, size_t len);
    String generateFileName();
    
    // Command processing
    void processSerialCommand(String cmd);
};

#endif // TAKEPHOTOS_H