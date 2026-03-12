#ifndef MEDGPT_CONFIG_H
#define MEDGPT_CONFIG_H

/**
 * @file medgpt_config.h
 * @brief MedGPT Library Configuration File
 *
 * Uncomment the modules you want to use in your project.
 * This helps reduce compilation time and binary size by only
 * including the components you need.
 */

// ===================================================
// ========== Component Configuration ================
// ===================================================

#define MEDGPT_CAMERAWEBSERVERFORESPARDUINO30X

// ===================================================
// ========== Debug Configuration ====================
// ===================================================

// Uncomment to enable debug output
// #define MEDGPT_DEBUG

#ifdef MEDGPT_DEBUG
    #define MEDGPT_DEBUG_PRINT(x) Serial.print(x)
    #define MEDGPT_DEBUG_PRINTLN(x) Serial.println(x)
#else
    #define MEDGPT_DEBUG_PRINT(x)
    #define MEDGPT_DEBUG_PRINTLN(x)
#endif

#endif // MEDGPT_CONFIG_H
