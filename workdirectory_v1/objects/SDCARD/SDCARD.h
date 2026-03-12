#ifndef SDCARD_H
#define SDCARD_H

#include "Node.h"
#include <FS.h>
#include <SD.h>
#include <SPI.h>

/**
 * @brief SD Card File Storage using SPI interface with full file and directory operations
 */
class SDCARD : public Node {
public:
    static constexpr const char* basename = "sdcard";

    // Constructor
    SDCARD(int csPin = 21);

    // Override base class methods
    bool init() override;
    void update() override;
    void reset() override;
    String getType() const override;

    // SD Card information methods
    uint8_t getCardType();
    uint64_t getCardSize();
    uint64_t getTotalBytes();
    uint64_t getUsedBytes();

    // Directory operations
    void listDir(const char* dirname, uint8_t levels);
    bool createDir(const char* path);
    bool removeDir(const char* path);

    // File operations
    String readFile(const char* path);
    bool writeFile(const char* path, const char* message);
    bool appendFile(const char* path, const char* message);
    bool deleteFile(const char* path);
    bool renameFile(const char* path1, const char* path2);

    // File I/O test
    void testFileIO(const char* path);

private:
    int csPin;
    bool isInitialized;

    // Helper method for list directory
    void listDirImpl(fs::FS &fs, const char* dirname, uint8_t levels);
};

#endif // SDCARD_H