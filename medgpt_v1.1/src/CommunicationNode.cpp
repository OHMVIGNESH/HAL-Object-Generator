#include "CommunicationNode.h"

CommunicationNode::CommunicationNode(const String& nodeName)
    : Node(nodeName), connected(false), connectionStatus("Disconnected") {}

CommunicationNode::~CommunicationNode() {}
