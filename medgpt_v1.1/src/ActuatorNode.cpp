#include "ActuatorNode.h"

ActuatorNode::ActuatorNode(const String& nodeName, int actuatorPin)
    : Node(nodeName), pin(actuatorPin), state(false) {}

ActuatorNode::~ActuatorNode() {}

void ActuatorNode::setState(bool newState) {
    state = newState;
}
