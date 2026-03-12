#include "medgpt_config.h"
#ifdef MEDGPT_SDCARD

#include "SDCARD.h"

SDCARD::SDCARD(int csPin)
    : Node(basename), csPin(csPin), isInitialized(false) {
}

bool SDCARD::init() {
    Serial.begin(115200);
    Serial.println("SDCARD: Initializing SD card...");

    if (!SD.begin(csPin)) {
        Serial.println("SDCARD: Card Mount Failed");
        isInitialized = false;
        return false;
    }

    uint8_t cardType = SD.cardType();
    if (cardType == CARD_NONE) {
        Serial.println("SDCARD: No SD card attached");
        isInitialized = false;
        return false;
    }

    Serial.print("SDCARD: SD Card Type: ");
    if (cardType == CARD_MMC) {
        Serial.println("MMC");
    } else if (cardType == CARD_SD) {
        Serial.println("SDSC");
    } else if (cardType == CARD_SDHC) {
        Serial.println("SDHC");
    } else {
        Serial.println("UNKNOWN");
    }

    uint64_t cardSize = SD.cardSize() / (1024 * 1024);
    Serial.printf("SDCARD: SD Card Size: %lluMB\n", cardSize);

    // Initial setup operations
    listDir("/", 0);
    createDir("/mydir");
    removeDir("/mydir");
    listDir("/", 2);
    writeFile("/hello.txt", "Hello ");
    appendFile("/hello.txt", "World!\n");
    readFile("/hello.txt");
    deleteFile("/foo.txt");
    renameFile("/hello.txt", "/foo.txt");
    readFile("/foo.txt");
    testFileIO("/test.txt");

    Serial.printf("SDCARD: Total space: %lluMB\n", SD.totalBytes() / (1024 * 1024));
    Serial.printf("SDCARD: Used space: %lluMB\n", SD.usedBytes() / (1024 * 1024));

    isInitialized = true;
    Serial.println("SDCARD: Initialized successfully");
    return true;
}

void SDCARD::update() {
    updateTimestamp();
}

void SDCARD::reset() {
    Serial.println("SDCARD: Resetting...");
    SD.end();
    isInitialized = false;
    init();
}

String SDCARD::getType() const {
    return "SDCARD";
}

uint8_t SDCARD::getCardType() {
    return SD.cardType();
}

uint64_t SDCARD::getCardSize() {
    return SD.cardSize();
}

uint64_t SDCARD::getTotalBytes() {
    return SD.totalBytes();
}

uint64_t SDCARD::getUsedBytes() {
    return SD.usedBytes();
}

void SDCARD::listDir(const char* dirname, uint8_t levels) {
    listDirImpl(SD, dirname, levels);
}

void SDCARD::listDirImpl(fs::FS &fs, const char* dirname, uint8_t levels) {
    Serial.printf("SDCARD: Listing directory: %s\n", dirname);

    File root = fs.open(dirname);
    if (!root) {
        Serial.println("SDCARD: Failed to open directory");
        return;
    }
    if (!root.isDirectory()) {
        Serial.println("SDCARD: Not a directory");
        return;
    }

    File file = root.openNextFile();
    while (file) {
        if (file.isDirectory()) {
            Serial.print("  DIR : ");
            Serial.println(file.name());
            if (levels) {
                listDirImpl(fs, file.path(), levels - 1);
            }
        } else {
            Serial.print("  FILE: ");
            Serial.print(file.name());
            Serial.print("  SIZE: ");
            Serial.println(file.size());
        }
        file = root.openNextFile();
    }
}

bool SDCARD::createDir(const char* path) {
    Serial.printf("SDCARD: Creating Dir: %s\n", path);
    if (SD.mkdir(path)) {
        Serial.println("SDCARD: Dir created");
        return true;
    } else {
        Serial.println("SDCARD: mkdir failed");
        return false;
    }
}

bool SDCARD::removeDir(const char* path) {
    Serial.printf("SDCARD: Removing Dir: %s\n", path);
    if (SD.rmdir(path)) {
        Serial.println("SDCARD: Dir removed");
        return true;
    } else {
        Serial.println("SDCARD: rmdir failed");
        return false;
    }
}

String SDCARD::readFile(const char* path) {
    Serial.printf("SDCARD: Reading file: %s\n", path);

    File file = SD.open(path);
    if (!file) {
        Serial.println("SDCARD: Failed to open file for reading");
        return "";
    }

    String content = "";
    Serial.print("SDCARD: Read from file: ");
    while (file.available()) {
        char c = file.read();
        Serial.write(c);
        content += c;
    }
    Serial.println();
    file.close();
    return content;
}

bool SDCARD::writeFile(const char* path, const char* message) {
    Serial.printf("SDCARD: Writing file: %s\n", path);

    File file = SD.open(path, FILE_WRITE);
    if (!file) {
        Serial.println("SDCARD: Failed to open file for writing");
        return false;
    }
    if (file.print(message)) {
        Serial.println("SDCARD: File written");
        file.close();
        return true;
    } else {
        Serial.println("SDCARD: Write failed");
        file.close();
        return false;
    }
}

bool SDCARD::appendFile(const char* path, const char* message) {
    Serial.printf("SDCARD: Appending to file: %s\n", path);

    File file = SD.open(path, FILE_APPEND);
    if (!file) {
        Serial.println("SDCARD: Failed to open file for appending");
        return false;
    }
    if (file.print(message)) {
        Serial.println("SDCARD: Message appended");
        file.close();
        return true;
    } else {
        Serial.println("SDCARD: Append failed");
        file.close();
        return false;
    }
}

bool SDCARD::deleteFile(const char* path) {
    Serial.printf("SDCARD: Deleting file: %s\n", path);
    if (SD.remove(path)) {
        Serial.println("SDCARD: File deleted");
        return true;
    } else {
        Serial.println("SDCARD: Delete failed");
        return false;
    }
}

bool SDCARD::renameFile(const char* path1, const char* path2) {
    Serial.printf("SDCARD: Renaming file %s to %s\n", path1, path2);
    if (SD.rename(path1, path2)) {
        Serial.println("SDCARD: File renamed");
        return true;
    } else {
        Serial.println("SDCARD: Rename failed");
        return false;
    }
}

void SDCARD::testFileIO(const char* path) {
    Serial.printf("SDCARD: Testing file I/O with %s\n", path);

    File file = SD.open(path, FILE_WRITE);
    if (!file) {
        Serial.println("SDCARD: Failed to open file for writing");
        return;
    }

    size_t i;
    unsigned long start = millis();
    uint8_t buf[512];
    for (i = 0; i < 512; i++) {
        buf[i] = i % 256;
    }

    size_t totalWritten = 0;
    for (i = 0; i < 2048; i++) {
        totalWritten += file.write(buf, 512);
    }
    unsigned long end = millis() - start;
    Serial.printf("SDCARD: %u bytes written in %lu ms\n", totalWritten, end);
    file.close();

    file = SD.open(path);
    if (!file) {
        Serial.println("SDCARD: Failed to open file for reading");
        return;
    }

    start = millis();
    size_t totalRead = 0;
    while (file.available()) {
        size_t len = file.read(buf, 512);
        totalRead += len;
    }
    end = millis() - start;
    Serial.printf("SDCARD: %u bytes read in %lu ms\n", totalRead, end);
    file.close();
}

#endif