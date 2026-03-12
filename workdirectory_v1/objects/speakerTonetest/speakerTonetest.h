#ifndef SPEAKERTONETEST_H
#define SPEAKERTONETEST_H

#include "Node.h"
#include <driver/i2s.h>

/**
 * @brief ESP32 sine-wave tone generator driving a MAX98357A I2S class-D amplifier
 *        with serial-controlled frequency and volume
 */
class speakerTonetest : public Node {
public:
    static constexpr const char* basename = "speakertonetest";

    // Constructor
    speakerTonetest(int lrcPin, int bclkPin, int doutPin);

    // Override base class methods
    bool init() override;
    void update() override;
    void reset() override;
    String getType() const override;

    // Audio control methods
    void playTone();
    void setFrequency(int frequency);
    void setVolume(int volumePercent);
    void printHelp();
    
    // Preset tone methods
    void setPresetC4();  // 261 Hz
    void setPresetE4();  // 329 Hz
    void setPresetG4();  // 392 Hz
    void setPresetC5();  // 523 Hz
    void setPresetA5();  // 880 Hz

    // Getters
    int getCurrentFrequency() const;
    int getCurrentVolume() const;

private:
    // Pin configuration
    int i2sLrcPin;
    int i2sBclkPin;
    int i2sDoutPin;

    // I2S configuration constants
    static constexpr i2s_port_t I2S_PORT = I2S_NUM_0;
    static constexpr int SAMPLE_RATE = 16000;
    static constexpr int DMA_BUF_COUNT = 8;
    static constexpr int DMA_BUF_LEN = 64;
    static constexpr int BITS_PER_SAMPLE = 16;
    static constexpr int SINE_WAVE_TABLE_SIZE = 256;
    static constexpr int TONE_BUFFER_FRAMES = 128;
    static constexpr int I2S_WRITE_TIMEOUT_MS = 10;

    // Audio parameters
    static constexpr int DEFAULT_FREQUENCY_HZ = 440;
    static constexpr int DEFAULT_VOLUME_PERCENT = 80;
    static constexpr int MIN_FREQUENCY_HZ = 1;
    static constexpr int MAX_FREQUENCY_HZ = 19999;
    static constexpr int MIN_VOLUME_PERCENT = 0;
    static constexpr int MAX_VOLUME_PERCENT = 100;

    // Current audio state
    int currentFrequency;
    int currentVolume;
    
    // Sine wave lookup table
    int16_t sineTable[SINE_WAVE_TABLE_SIZE];
    
    // Phase accumulator for tone generation
    uint32_t phaseAccumulator;
    uint32_t phaseIncrement;

    // Private initialization methods
    void initI2SSpeaker();
    void generateSineTable();
    void updatePhaseIncrement();
    void processSerialCommands();
};

#endif // SPEAKERTONETEST_H