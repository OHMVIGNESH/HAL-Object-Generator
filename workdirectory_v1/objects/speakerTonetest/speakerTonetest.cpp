#include "medgpt_config.h"
#ifdef MEDGPT_SPEAKERTONETEST

#include "speakerTonetest.h"
#include <Arduino.h>

speakerTonetest::speakerTonetest(int lrcPin, int bclkPin, int doutPin)
    : Node(basename),
      i2sLrcPin(lrcPin),
      i2sBclkPin(bclkPin),
      i2sDoutPin(doutPin),
      currentFrequency(DEFAULT_FREQUENCY_HZ),
      currentVolume(DEFAULT_VOLUME_PERCENT),
      phaseAccumulator(0),
      phaseIncrement(0) {
}

bool speakerTonetest::init() {
    Serial.begin(115200);
    delay(1000);
    
    Serial.println("speakerTonetest: Initializing I2S Audio Speaker Amplifier...");
    
    // Generate sine wave lookup table
    generateSineTable();
    
    // Initialize I2S speaker
    initI2SSpeaker();
    
    // Update phase increment based on default frequency
    updatePhaseIncrement();
    
    Serial.println("speakerTonetest: Initialized successfully");
    Serial.println("Commands: f<freq> v<vol> 1-5(presets) h(help)");
    
    return true;
}

void speakerTonetest::update() {
    updateTimestamp();
    
    // Process serial commands
    processSerialCommands();
    
    // Play tone
    playTone();
}

void speakerTonetest::reset() {
    currentFrequency = DEFAULT_FREQUENCY_HZ;
    currentVolume = DEFAULT_VOLUME_PERCENT;
    phaseAccumulator = 0;
    updatePhaseIncrement();
    Serial.println("speakerTonetest: Reset to defaults");
}

String speakerTonetest::getType() const {
    return "speakerTonetest";
}

void speakerTonetest::initI2SSpeaker() {
    // Configure I2S
    i2s_config_t i2s_config = {
        .mode = (i2s_mode_t)(I2S_MODE_MASTER | I2S_MODE_TX),
        .sample_rate = SAMPLE_RATE,
        .bits_per_sample = I2S_BITS_PER_SAMPLE_16BIT,
        .channel_format = I2S_CHANNEL_FMT_RIGHT_LEFT,
        .communication_format = I2S_COMM_FORMAT_STAND_I2S,
        .intr_alloc_flags = ESP_INTR_FLAG_LEVEL1,
        .dma_buf_count = DMA_BUF_COUNT,
        .dma_buf_len = DMA_BUF_LEN,
        .use_apll = false,
        .tx_desc_auto_clear = true,
        .fixed_mclk = 0
    };
    
    // Install I2S driver
    esp_err_t err = i2s_driver_install(I2S_PORT, &i2s_config, 0, NULL);
    if (err != ESP_OK) {
        Serial.printf("speakerTonetest: Failed to install I2S driver: %d\n", err);
        return;
    }
    
    // Configure I2S pins
    i2s_pin_config_t pin_config = {
        .bck_io_num = i2sBclkPin,
        .ws_io_num = i2sLrcPin,
        .data_out_num = i2sDoutPin,
        .data_in_num = I2S_PIN_NO_CHANGE
    };
    
    err = i2s_set_pin(I2S_PORT, &pin_config);
    if (err != ESP_OK) {
        Serial.printf("speakerTonetest: Failed to set I2S pins: %d\n", err);
        return;
    }
    
    Serial.println("speakerTonetest: I2S driver installed and pins configured");
}

void speakerTonetest::generateSineTable() {
    for (int i = 0; i < SINE_WAVE_TABLE_SIZE; i++) {
        float angle = (2.0 * PI * i) / SINE_WAVE_TABLE_SIZE;
        sineTable[i] = (int16_t)(sin(angle) * 32767.0);
    }
}

void speakerTonetest::updatePhaseIncrement() {
    // Calculate phase increment for DDS (Direct Digital Synthesis)
    // phaseIncrement = (frequency * tableSize * 2^32) / sampleRate
    phaseIncrement = ((uint64_t)currentFrequency * SINE_WAVE_TABLE_SIZE * 4294967296ULL) / SAMPLE_RATE / SINE_WAVE_TABLE_SIZE;
}

void speakerTonetest::playTone() {
    int16_t samples[TONE_BUFFER_FRAMES * 2]; // Stereo samples
    size_t bytes_written;
    
    // Generate tone samples with volume scaling
    float volumeScale = currentVolume / 100.0f;
    
    for (int i = 0; i < TONE_BUFFER_FRAMES; i++) {
        // Get sine value from lookup table
        uint32_t tableIndex = (phaseAccumulator >> 24) & (SINE_WAVE_TABLE_SIZE - 1);
        int16_t sample = (int16_t)(sineTable[tableIndex] * volumeScale);
        
        // Output to both channels (stereo)
        samples[i * 2] = sample;
        samples[i * 2 + 1] = sample;
        
        // Increment phase
        phaseAccumulator += phaseIncrement;
    }
    
    // Write samples to I2S
    i2s_write(I2S_PORT, samples, sizeof(samples), &bytes_written, I2S_WRITE_TIMEOUT_MS);
}

void speakerTonetest::processSerialCommands() {
    if (!Serial.available()) {
        return;
    }
    
    char cmd = Serial.read();
    
    switch (cmd) {
        case 'f': // Set frequency
            if (Serial.available()) {
                int freq = Serial.parseInt();
                setFrequency(freq);
            }
            break;
            
        case 'v': // Set volume
            if (Serial.available()) {
                int vol = Serial.parseInt();
                setVolume(vol);
            }
            break;
            
        case '1': // Preset C4
            setPresetC4();
            break;
            
        case '2': // Preset E4
            setPresetE4();
            break;
            
        case '3': // Preset G4
            setPresetG4();
            break;
            
        case '4': // Preset C5
            setPresetC5();
            break;
            
        case '5': // Preset A5
            setPresetA5();
            break;
            
        case 'h': // Help
            printHelp();
            break;
            
        default:
            break;
    }
}

void speakerTonetest::setFrequency(int frequency) {
    currentFrequency = constrain(frequency, MIN_FREQUENCY_HZ, MAX_FREQUENCY_HZ);
    updatePhaseIncrement();
    Serial.printf("Frequency set to: %d Hz\n", currentFrequency);
}

void speakerTonetest::setVolume(int volumePercent) {
    currentVolume = constrain(volumePercent, MIN_VOLUME_PERCENT, MAX_VOLUME_PERCENT);
    Serial.printf("Volume set to: %d%%\n", currentVolume);
}

void speakerTonetest::setPresetC4() {
    setFrequency(261);
    Serial.println("Preset: C4 (261 Hz)");
}

void speakerTonetest::setPresetE4() {
    setFrequency(329);
    Serial.println("Preset: E4 (329 Hz)");
}

void speakerTonetest::setPresetG4() {
    setFrequency(392);
    Serial.println("Preset: G4 (392 Hz)");
}

void speakerTonetest::setPresetC5() {
    setFrequency(523);
    Serial.println("Preset: C5 (523 Hz)");
}

void speakerTonetest::setPresetA5() {
    setFrequency(880);
    Serial.println("Preset: A5 (880 Hz)");
}

void speakerTonetest::printHelp() {
    Serial.println("\n=== I2S Audio Speaker Commands ===");
    Serial.println("f<number>  - Set frequency (1-19999 Hz)");
    Serial.println("             Example: f440");
    Serial.println("v<number>  - Set volume (0-100%)");
    Serial.println("             Example: v80");
    Serial.println("1          - Play C4 (261 Hz)");
    Serial.println("2          - Play E4 (329 Hz)");
    Serial.println("3          - Play G4 (392 Hz)");
    Serial.println("4          - Play C5 (523 Hz)");
    Serial.println("5          - Play A5 (880 Hz)");
    Serial.println("h          - Show this help");
    Serial.printf("\nCurrent: %d Hz @ %d%%\n", currentFrequency, currentVolume);
    Serial.println("==================================\n");
}

int speakerTonetest::getCurrentFrequency() const {
    return currentFrequency;
}

int speakerTonetest::getCurrentVolume() const {
    return currentVolume;
}

#endif