#include "Node.h"

Node::Node(const String& nodeName)
    : name(nodeName), enabled(true), lastUpdateTime(0) {}

Node::~Node() {}

String Node::generateNodeName(const char* basename) {
    // Increment the count for this basename
    s_instanceCounts[basename]++;
    // Construct the unique name
    return String(basename) + "_" + s_instanceCounts[basename];
}
