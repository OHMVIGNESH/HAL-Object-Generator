#ifndef I2S_AUDIO_SPEAKER_AMPLIFIER_H
#define I2S_AUDIO_SPEAKER_AMPLIFIER_H

#include "Node.h"
#include <driver/i2s.h>

/**
 * @brief ESP32 sine-wave tone generator driving a MAX98357A I2S speaker amplifier
 * 
 * Features:
 * - Configurable frequency and volume via serial commands
 * - Pre-defined tone presets (C4, E4, G4, C5, A5)
 * - Real-time sine wave generation using lookup table
 * - I2S audio output for MAX98357A amplifier
 */
class I2SAudioSpeakerAmplifier : public Node {
public:
    static constexpr const char* basename = "i2s_audio_speaker_amplifier";

    // Constructor
    I2SAudioSpeakerAmplifier(int lrcPin, int bclkPin, int doutPin);

    // Override base class methods
    bool init() override;
    void update() override;
    void reset() override;
    String getType() const override;

    // Audio control methods
    void setFrequency(int frequency);
    void setVolume(int volumePercent);
    int getFrequency() const;
    int getVolume() const;
    void playTone();
    void printHelp();

    // Preset tones
    void setPresetC4();
    void setPresetE4();
    void setPresetG4();
    void setPresetC5();
    void setPresetA5();

private:
    // Pin definitions
    int i2sLrcPin;
    int i2sBclkPin;
    int i2sDoutPin;

    // Audio parameters
    static const int SAMPLE_RATE = 16000;
    static const i2s_port_t I2S_PORT = I2S_NUM_0;
    static const int DMA_BUF_COUNT = 8;
    static const int DMA_BUF_LEN = 64;
    static const int BITS_PER_SAMPLE = 16;
    static const int SINE_TABLE_SIZE = 256;
    static const int TONE_BUFFER_FRAMES = 128;
    static const int I2S_WRITE_TIMEOUT_MS = 10;

    // Frequency and volume limits
    static const int DEFAULT_FREQUENCY_HZ = 440;
    static const int DEFAULT_VOLUME_PERCENT = 80;
    static const int MIN_FREQUENCY_HZ = 1;
    static const int MAX_FREQUENCY_HZ = 19999;
    static const int MIN_VOLUME_PERCENT = 0;
    static const int MAX_VOLUME_PERCENT = 100;

    // Current state
    int currentFrequency;
    int currentVolume;
    float phaseAccumulator;

    // Sine wave lookup table
    int16_t sineTable[SINE_TABLE_SIZE];

    // I2S configuration structures
    i2s_config_t i2s_config;
    i2s_pin_config_t pin_config;

    // Helper methods
    void initI2SSpeaker();
    void generateSineTable();
    void processSerialCommands();
};

#endif // I2S_AUDIO_SPEAKER_AMPLIFIER_H