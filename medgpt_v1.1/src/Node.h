#ifndef NODE_H
#define NODE_H

#include <Arduino.h>
#include <map> // Required for std::map

/**
 * @brief Base abstract class for all hardware components
 * 
 * Provides a unified interface for the game-object-like architecture.
 * All hardware devices inherit from this base class.
 */
class Node {
protected:
    String name;
    bool enabled;
    unsigned long lastUpdateTime;

private:
    // Static map to keep track of instance counts for each basename
    inline static std::map<String, int> s_instanceCounts;

public:
    Node(const String& nodeName);
    virtual ~Node();

    /**
     * @brief Generates a unique node name based on a given basename.
     * Increments an internal counter for the basename and appends it.
     * E.g., "buzzer" -> "buzzer_1", then "buzzer_2", etc.
     * @param basename The base name of the node type (e.g., "buzzer", "dht").
     * @return A unique String for the node name.
     */
    static String generateNodeName(const char* basename);

    // Core interface methods - must be implemented by all derived classes
    virtual bool init() = 0;
    virtual void update() = 0;
    virtual void reset() = 0;
    
    // Identity and metadata
    String getName() const { return name; }
    virtual String getType() const = 0;
    
    // Enable/disable functionality
    void enable() { enabled = true; }
    void disable() { enabled = false; }
    bool isEnabled() const { return enabled; }
    
    // Timing utilities
    unsigned long getLastUpdateTime() const { return lastUpdateTime; }
    
protected:
    void updateTimestamp() { lastUpdateTime = millis(); }
};

#endif // NODE_H