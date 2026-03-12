#include "medgpt_config.h"
#ifdef MEDGPT_I2S_AUDIO_SPEAKER_AMPLIFIER

#include "I2SAudioSpeakerAmplifier.h"
#include <Arduino.h>
#include <cmath>

I2SAudioSpeakerAmplifier::I2SAudioSpeakerAmplifier(int lrcPin, int bclkPin, int doutPin)
    : Node(basename),
      i2sLrcPin(lrcPin),
      i2sBclkPin(bclkPin),
      i2sDoutPin(doutPin),
      currentFrequency(DEFAULT_FREQUENCY_HZ),
      currentVolume(DEFAULT_VOLUME_PERCENT),
      phaseAccumulator(0.0f) {
}

bool I2SAudioSpeakerAmplifier::init() {
    Serial.begin(115200);
    delay(1000);
    
    Serial.println("I2SAudioSpeakerAmplifier: Initializing...");
    
    // Generate sine wave lookup table
    generateSineTable();
    
    // Initialize I2S speaker configuration
    initI2SSpeaker();
    
    // Install I2S driver
    esp_err_t result = i2s_driver_install(I2S_PORT, &i2s_config, 0, NULL);
    if (result != ESP_OK) {
        Serial.println("I2SAudioSpeakerAmplifier: Failed to install I2S driver");
        return false;
    }
    
    // Set I2S pins
    result = i2s_set_pin(I2S_PORT, &pin_config);
    if (result != ESP_OK) {
        Serial.println("I2SAudioSpeakerAmplifier: Failed to set I2S pins");
        return false;
    }
    
    Serial.println("I2SAudioSpeakerAmplifier: Initialized successfully");
    Serial.println("Commands: 'f<freq>' to set frequency, 'v<vol>' to set volume");
    Serial.println("Presets: 1=C4, 2=E4, 3=G4, 4=C5, 5=A5, h=help");
    
    return true;
}

void I2SAudioSpeakerAmplifier::update() {
    updateTimestamp();
    
    // Process serial commands
    processSerialCommands();
    
    // Play tone continuously
    playTone();
}

void I2SAudioSpeakerAmplifier::reset() {
    currentFrequency = DEFAULT_FREQUENCY_HZ;
    currentVolume = DEFAULT_VOLUME_PERCENT;
    phaseAccumulator = 0.0f;
    Serial.println("I2SAudioSpeakerAmplifier: Reset to defaults");
}

String I2SAudioSpeakerAmplifier::getType() const {
    return "I2SAudioSpeakerAmplifier";
}

void I2SAudioSpeakerAmplifier::initI2SSpeaker() {
    // Configure I2S
    i2s_config = {
        .mode = (i2s_mode_t)(I2S_MODE_MASTER | I2S_MODE_TX),
        .sample_rate = SAMPLE_RATE,
        .bits_per_sample = I2S_BITS_PER_SAMPLE_16BIT,
        .channel_format = I2S_CHANNEL_FMT_ONLY_LEFT,
        .communication_format = I2S_COMM_FORMAT_STAND_I2S,
        .intr_alloc_flags = ESP_INTR_FLAG_LEVEL1,
        .dma_buf_count = DMA_BUF_COUNT,
        .dma_buf_len = DMA_BUF_LEN,
        .use_apll = false,
        .tx_desc_auto_clear = true,
        .fixed_mclk = 0
    };
    
    // Configure I2S pins
    pin_config = {
        .bck_io_num = i2sBclkPin,
        .ws_io_num = i2sLrcPin,
        .data_out_num = i2sDoutPin,
        .data_in_num = I2S_PIN_NO_CHANGE
    };
}

void I2SAudioSpeakerAmplifier::generateSineTable() {
    for (int i = 0; i < SINE_TABLE_SIZE; i++) {
        float angle = (2.0f * PI * i) / SINE_TABLE_SIZE;
        sineTable[i] = (int16_t)(sin(angle) * 32767.0f);
    }
}

void I2SAudioSpeakerAmplifier::playTone() {
    int16_t samples[TONE_BUFFER_FRAMES * 2]; // Stereo samples
    size_t bytes_written = 0;
    
    // Calculate phase increment
    float phaseIncrement = (float)currentFrequency * SINE_TABLE_SIZE / SAMPLE_RATE;
    float volumeScale = currentVolume / 100.0f;
    
    // Generate samples
    for (int i = 0; i < TONE_BUFFER_FRAMES; i++) {
        // Get sine value from lookup table
        int tableIndex = (int)phaseAccumulator % SINE_TABLE_SIZE;
        int16_t sampleValue = (int16_t)(sineTable[tableIndex] * volumeScale);
        
        // Write to both channels (mono signal)
        samples[i * 2] = sampleValue;
        samples[i * 2 + 1] = sampleValue;
        
        // Update phase accumulator
        phaseAccumulator += phaseIncrement;
        if (phaseAccumulator >= SINE_TABLE_SIZE) {
            phaseAccumulator -= SINE_TABLE_SIZE;
        }
    }
    
    // Write samples to I2S
    i2s_write(I2S_PORT, samples, sizeof(samples), &bytes_written, I2S_WRITE_TIMEOUT_MS);
}

void I2SAudioSpeakerAmplifier::processSerialCommands() {
    if (Serial.available() > 0) {
        char cmd = Serial.read();
        
        switch (cmd) {
            case 'f': {
                int freq = Serial.parseInt();
                setFrequency(freq);
                Serial.print("Frequency set to: ");
                Serial.print(currentFrequency);
                Serial.println(" Hz");
                break;
            }
            case 'v': {
                int vol = Serial.parseInt();
                setVolume(vol);
                Serial.print("Volume set to: ");
                Serial.print(currentVolume);
                Serial.println("%");
                break;
            }
            case '1':
                setPresetC4();
                Serial.println("Preset: C4 (261 Hz)");
                break;
            case '2':
                setPresetE4();
                Serial.println("Preset: E4 (329 Hz)");
                break;
            case '3':
                setPresetG4();
                Serial.println("Preset: G4 (392 Hz)");
                break;
            case '4':
                setPresetC5();
                Serial.println("Preset: C5 (523 Hz)");
                break;
            case '5':
                setPresetA5();
                Serial.println("Preset: A5 (880 Hz)");
                break;
            case 'h':
                printHelp();
                break;
        }
        
        // Clear remaining serial buffer
        while (Serial.available() > 0) {
            Serial.read();
        }
    }
}

void I2SAudioSpeakerAmplifier::setFrequency(int frequency) {
    currentFrequency = constrain(frequency, MIN_FREQUENCY_HZ, MAX_FREQUENCY_HZ);
}

void I2SAudioSpeakerAmplifier::setVolume(int volumePercent) {
    currentVolume = constrain(volumePercent, MIN_VOLUME_PERCENT, MAX_VOLUME_PERCENT);
}

int I2SAudioSpeakerAmplifier::getFrequency() const {
    return currentFrequency;
}

int I2SAudioSpeakerAmplifier::getVolume() const {
    return currentVolume;
}

void I2SAudioSpeakerAmplifier::printHelp() {
    Serial.println("\n=== I2S Audio Speaker Amplifier Help ===");
    Serial.println("Commands:");
    Serial.println("  f<number> - Set frequency (1-19999 Hz)");
    Serial.println("            Example: f440 for 440 Hz");
    Serial.println("  v<number> - Set volume (0-100%)");
    Serial.println("            Example: v80 for 80% volume");
    Serial.println("\nPresets:");
    Serial.println("  1 - C4 (261 Hz)");
    Serial.println("  2 - E4 (329 Hz)");
    Serial.println("  3 - G4 (392 Hz)");
    Serial.println("  4 - C5 (523 Hz)");
    Serial.println("  5 - A5 (880 Hz)");
    Serial.println("  h - Show this help");
    Serial.println("\nCurrent settings:");
    Serial.print("  Frequency: ");
    Serial.print(currentFrequency);
    Serial.println(" Hz");
    Serial.print("  Volume: ");
    Serial.print(currentVolume);
    Serial.println("%");
    Serial.println("=======================================\n");
}

void I2SAudioSpeakerAmplifier::setPresetC4() {
    currentFrequency = 261;
}

void I2SAudioSpeakerAmplifier::setPresetE4() {
    currentFrequency = 329;
}

void I2SAudioSpeakerAmplifier::setPresetG4() {
    currentFrequency = 392;
}

void I2SAudioSpeakerAmplifier::setPresetC5() {
    currentFrequency = 523;
}

void I2SAudioSpeakerAmplifier::setPresetA5() {
    currentFrequency = 880;
}

#endif