#include "ControllerNode.h"
#include <algorithm>

ControllerNode::ControllerNode(const String& nodeName)
    : Node(nodeName) {}

ControllerNode::~ControllerNode() {}

void ControllerNode::addManagedNode(Node* node) {
    if (node != nullptr) {
        managedNodes.push_back(node);
    }
}

void ControllerNode::removeManagedNode(Node* node) {
    auto it = std::find(managedNodes.begin(), managedNodes.end(), node);
    if (it != managedNodes.end()) {
        managedNodes.erase(it);
    }
}

void ControllerNode::updateAll() {
    for (Node* node : managedNodes) {
        if (node && node->isEnabled()) {
            node->update();
        }
    }
}
