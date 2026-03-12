#ifndef WIFI_CONNECTION_H
#define WIFI_CONNECTION_H

#include "CommunicationNode.h"
#include <WiFi.h>

enum MakeGPTWiFiMode {
    MAKEGPT_WIFI_STA,
    MAKEGPT_WIFI_AP
};

class WiFiConnection : public CommunicationNode {
private:
    String ssid;
    String password;
    MakeGPTWiFiMode wifiMode;
    bool useStaticIP;
    IPAddress staticIP;
    IPAddress gateway;
    IPAddress subnet;
    int maxRetries;
    unsigned long reconnectInterval;
    unsigned long lastReconnectAttempt;
    bool autoReconnect;
    int maxConnections;

    void (*onConnectedCallback)();
    void (*onDisconnectedCallback)();

public:
    static constexpr const char* basename = "wifi";

    WiFiConnection(const String& ssid, const String& password);
    WiFiConnection(const String& ssid, const String& password, MakeGPTWiFiMode mode);

    bool init() override;
    void update() override;
    void reset() override;
    bool connect() override;
    void disconnect() override;

    bool isConnected() const override;
    bool send(const String& data) override;
    String receive() override;

    IPAddress getLocalIP() const;
    int getSignalStrength() const;
    String getMACAddress() const;
    String getSSID() const;

    void setStaticIP(IPAddress ip, IPAddress gw, IPAddress sn);
    void setReconnectInterval(unsigned long ms);
    void setMaxRetries(int retries);
    void enableAutoReconnect(bool enable);

    void onConnected(void (*callback)());
    void onDisconnected(void (*callback)());

    int getQuality() const;
    MakeGPTWiFiMode getMode() const;
    bool isAPMode() const;
    bool isSTAMode() const;
    void setMaxConnections(int max);
    int getConnectedClients() const;
    void setAPIP(IPAddress ip, IPAddress gw, IPAddress sn);
};

#endif
