#include "NodeManager.h"

NodeManager::NodeManager() : initialized(false) {}

NodeManager::~NodeManager() {
    // Clean up all nodes
    for (Node* node : nodes) {
        if (node != nullptr) {
            delete node;
        }
    }
    nodes.clear();
}

void NodeManager::registerNode(Node* node) {
    if (node != nullptr) {
        nodes.push_back(node);
        Serial.println("[NodeManager] Registered: " + node->getName() +
                      " (Type: " + node->getType() + ")");
    }
}

bool NodeManager::initAll() {
    Serial.println("\n=== Initializing All Nodes ===");
    bool allSuccess = true;

    for (Node* node : nodes) {
        if (node != nullptr && node->isEnabled()) {
            if (!node->init()) {
                Serial.println("[ERROR] Failed to initialize: " + node->getName());
                allSuccess = false;
            }
        }
    }

    initialized = allSuccess;
    Serial.println(allSuccess ? "=== All Nodes Initialized Successfully ===" :
                               "=== Some Nodes Failed to Initialize ===");
    Serial.println();
    return allSuccess;
}

void NodeManager::updateAll() {
    for (Node* node : nodes) {
        if (node != nullptr && node->isEnabled()) {
            node->update();
        }
    }
}

void NodeManager::resetAll() {
    for (Node* node : nodes) {
        if (node != nullptr) {
            node->reset();
        }
    }
    Serial.println("[NodeManager] All nodes reset");
}

Node* NodeManager::findNode(const String& name) {
    for (Node* node : nodes) {
        if (node != nullptr && node->getName() == name) {
            return node;
        }
    }
    return nullptr;
}

std::vector<Node*> NodeManager::getNodesByType(const String& type) {
    std::vector<Node*> result;
    for (Node* node : nodes) {
        if (node != nullptr && node->getType() == type) {
            result.push_back(node);
        }
    }
    return result;
}

int NodeManager::getEnabledNodeCount() const {
    int count = 0;
    for (Node* node : nodes) {
        if (node != nullptr && node->isEnabled()) {
            count++;
        }
    }
    return count;
}

void NodeManager::printStatus() {
    Serial.println("\n=== Node Manager Status ===");
    Serial.println("Total Nodes: " + String(nodes.size()));
    Serial.println("Enabled Nodes: " + String(getEnabledNodeCount()));
    Serial.println("\nRegistered Nodes:");

    for (Node* node : nodes) {
        if (node != nullptr) {
            Serial.println("  - " + node->getName() +
                         " [" + node->getType() + "] " +
                         (node->isEnabled() ? "(Enabled)" : "(Disabled)"));
        }
    }
    Serial.println("=========================\n");
}
