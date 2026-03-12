#ifndef CONTROLLER_NODE_H
#define CONTROLLER_NODE_H

#include "Node.h"
#include <vector>

/**
 * @brief Base class for controller nodes (logic orchestrators)
 * 
 * Controllers manage the interaction between sensors and actuators.
 * They implement the business logic of the application.
 */
class ControllerNode : public Node {
protected:
    std::vector<Node*> managedNodes;

public:
    ControllerNode(const String& nodeName);
    virtual ~ControllerNode();

    String getType() const override { return "Controller"; }

    // Node management
    void addManagedNode(Node* node);
    void removeManagedNode(Node* node);

    // Execute control logic
    virtual void executeLogic() = 0;

    // Update all managed nodes
    void updateAll();
};

#endif // CONTROLLER_NODE_H
