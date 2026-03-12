#include "SensorNode.h"

SensorNode::SensorNode(const String& nodeName, int sensorPin, unsigned long interval)
    : Node(nodeName), pin(sensorPin), readInterval(interval), lastReadTime(0) {}

SensorNode::~SensorNode() {}

bool SensorNode::shouldRead() {
    unsigned long currentTime = millis();
    if (currentTime - lastReadTime >= readInterval) {
        lastReadTime = currentTime;
        return true;
    }
    return false;
}
