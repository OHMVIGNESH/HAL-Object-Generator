#ifndef COMMUNICATION_NODE_H
#define COMMUNICATION_NODE_H

#include "Node.h"

/**
 * @brief Base class for all communication nodes (WiFi, BLE, LoRa, etc.)
 * 
 * Communication nodes handle data transmission and reception.
 */
class CommunicationNode : public Node {
protected:
    bool connected;
    String connectionStatus;

public:
    CommunicationNode(const String& nodeName);
    virtual ~CommunicationNode();
    
    String getType() const override { return "Communication"; }
    
    // Connection management
    virtual bool connect() = 0;
    virtual void disconnect() = 0;
    virtual bool isConnected() const { return connected; }
    
    // Data transmission
    virtual bool send(const String& data) = 0;
    virtual String receive() = 0;
    
    String getConnectionStatus() const { return connectionStatus; }
};

#endif // COMMUNICATION_NODE_H
