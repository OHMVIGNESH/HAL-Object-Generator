#ifndef NODE_MANAGER_H
#define NODE_MANAGER_H

#include "Node.h"
#include <vector>

/**
 * @brief Node Manager
 * 
 * Central manager for all hardware nodes in the system.
 * Handles initialization, updates, and lifecycle management.
 */
class NodeManager {
private:
    std::vector<Node*> nodes;
    bool initialized;

public:
    NodeManager();
    ~NodeManager();

    // Register a node with the manager
    void registerNode(Node* node);

    // Initialize all registered nodes
    bool initAll();

    // Update all registered nodes
    void updateAll();

    // Reset all nodes
    void resetAll();

    // Find node by name
    Node* findNode(const String& name);

    // Get nodes by type
    std::vector<Node*> getNodesByType(const String& type);

    // Statistics
    int getNodeCount() const { return nodes.size(); }
    int getEnabledNodeCount() const;
    void printStatus();

    bool isInitialized() const { return initialized; }
};

#endif // NODE_MANAGER_H
