#include "medgpt_config.h"
#ifdef MAKEGPT_WIFI

#include "WiFiConnection.h"
#include <Arduino.h>

/* =========================
   Constructors
   ========================= */

WiFiConnection::WiFiConnection(const String& ssid, const String& password)
    : CommunicationNode(Node::generateNodeName(basename)),
      ssid(ssid),
      password(password),
      wifiMode(MAKEGPT_WIFI_STA),
      useStaticIP(false),
      maxRetries(20),
      reconnectInterval(10000),
      lastReconnectAttempt(0),
      autoReconnect(true),
      maxConnections(4),
      onConnectedCallback(nullptr),
      onDisconnectedCallback(nullptr) {
}

WiFiConnection::WiFiConnection(const String& ssid,
                               const String& password,
                               MakeGPTWiFiMode mode)
    : CommunicationNode(Node::generateNodeName(basename)),
      ssid(ssid),
      password(password),
      wifiMode(mode),
      useStaticIP(false),
      maxRetries(20),
      reconnectInterval(10000),
      lastReconnectAttempt(0),
      autoReconnect(false),
      maxConnections(4),
      onConnectedCallback(nullptr),
      onDisconnectedCallback(nullptr) {
}

/* =========================
   Init
   ========================= */

bool WiFiConnection::init() {
    Serial.println("[WiFiConnection] Initializing...");

    if (wifiMode == MAKEGPT_WIFI_AP) {
        Serial.println("[WiFiConnection] Mode: AP");

        if (!WiFi.mode(WIFI_AP)) {
            Serial.println("[WiFiConnection] Failed to set AP mode");
            return false;
        }

        if (useStaticIP) {
            if (!WiFi.softAPConfig(staticIP, gateway, subnet)) {
                Serial.println("[WiFiConnection] AP IP config failed");
                return false;
            }
        }

        return connect();
    } else {
        Serial.println("[WiFiConnection] Mode: STA");

        if (!WiFi.mode(WIFI_STA)) {
            Serial.println("[WiFiConnection] Failed to set STA mode");
            return false;
        }

        if (useStaticIP) {
            if (!WiFi.config(staticIP, gateway, subnet)) {
                Serial.println("[WiFiConnection] STA IP config failed");
                return false;
            }
        }

        return connect();
    }
}

/* =========================
   Update
   ========================= */

void WiFiConnection::update() {
    if (!enabled) return;

    if (wifiMode == MAKEGPT_WIFI_AP) {
        updateTimestamp();
        return;
    }

    bool nowConnected = (WiFi.status() == WL_CONNECTED);

    if (nowConnected != connected) {
        connected = nowConnected;

        if (connected) {
            connectionStatus = "Connected";
            Serial.println("[WiFiConnection] Connected");
            Serial.print("[WiFiConnection] IP: ");
            Serial.println(WiFi.localIP());

            if (onConnectedCallback) onConnectedCallback();
        } else {
            connectionStatus = "Disconnected";
            Serial.println("[WiFiConnection] Disconnected");

            if (onDisconnectedCallback) onDisconnectedCallback();
        }
    }

    if (autoReconnect && !connected) {
        unsigned long now = millis();
        if (now - lastReconnectAttempt >= reconnectInterval) {
            Serial.println("[WiFiConnection] Reconnecting...");
            connect();
            lastReconnectAttempt = now;
        }
    }

    updateTimestamp();
}

/* =========================
   Connect
   ========================= */

bool WiFiConnection::connect() {
    if (wifiMode == MAKEGPT_WIFI_AP) {
        Serial.print("[WiFiConnection] Starting AP: ");
        Serial.println(ssid);

        bool ok;
        if (password.length() >= 8) {
            ok = WiFi.softAP(ssid.c_str(), password.c_str(), 1, 0, maxConnections);
        } else if (password.length() == 0) {
            ok = WiFi.softAP(ssid.c_str(), nullptr, 1, 0, maxConnections);
        } else {
            Serial.println("[WiFiConnection] AP password too short");
            return false;
        }

        if (ok) {
            connected = true;
            connectionStatus = "AP Running";
            Serial.print("[WiFiConnection] AP IP: ");
            Serial.println(WiFi.softAPIP());
            return true;
        } else {
            connected = false;
            connectionStatus = "AP Failed";
            return false;
        }
    }

    /* ---- STA MODE ---- */

    Serial.print("[WiFiConnection] Connecting to ");
    Serial.print(ssid);
    Serial.print(" ");

    WiFi.begin(ssid.c_str(), password.c_str());

    int retries = 0;
    while (WiFi.status() != WL_CONNECTED && retries < maxRetries) {
        delay(500);
        Serial.print(".");
        retries++;
    }

    if (WiFi.status() == WL_CONNECTED) {
        connected = true;
        connectionStatus = "Connected";
        Serial.println("\n[WiFiConnection] Connected!");
        Serial.print("[WiFiConnection] IP: ");
        Serial.println(WiFi.localIP());
        return true;
    }

    connected = false;
    connectionStatus = "Failed";
    Serial.println("\n[WiFiConnection] Connection failed");
    return false;
}

/* =========================
   Disconnect / Reset
   ========================= */

void WiFiConnection::disconnect() {
    if (wifiMode == MAKEGPT_WIFI_AP) {
        WiFi.softAPdisconnect(true);
        Serial.println("[WiFiConnection] AP stopped");
    } else {
        WiFi.disconnect();
        Serial.println("[WiFiConnection] STA disconnected");
    }

    connected = false;
    connectionStatus = "Disconnected";
}

void WiFiConnection::reset() {
    Serial.println("[WiFiConnection] Reset");
    disconnect();
    connected = false;
    connectionStatus = "Reset";
}

/* =========================
   Utility overrides
   ========================= */

bool WiFiConnection::isConnected() const {
    if (wifiMode == MAKEGPT_WIFI_AP) {
        return WiFi.getMode() == WIFI_AP || WiFi.getMode() == WIFI_AP_STA;
    }
    return WiFi.status() == WL_CONNECTED;
}

bool WiFiConnection::send(const String&) {
    return isConnected();
}

String WiFiConnection::receive() {
    return "";
}

IPAddress WiFiConnection::getLocalIP() const {
    return (wifiMode == MAKEGPT_WIFI_AP) ? WiFi.softAPIP() : WiFi.localIP();
}

int WiFiConnection::getSignalStrength() const {
    return WiFi.RSSI();
}

String WiFiConnection::getMACAddress() const {
    return WiFi.macAddress();
}

String WiFiConnection::getSSID() const {
    return WiFi.SSID();
}

/* =========================
   Configuration helpers
   ========================= */

void WiFiConnection::setStaticIP(IPAddress ip, IPAddress gw, IPAddress sn) {
    useStaticIP = true;
    staticIP = ip;
    gateway = gw;
    subnet = sn;
}

void WiFiConnection::setReconnectInterval(unsigned long ms) {
    reconnectInterval = ms;
}

void WiFiConnection::setMaxRetries(int retries) {
    maxRetries = retries;
}

void WiFiConnection::enableAutoReconnect(bool enable) {
    autoReconnect = enable;
}

void WiFiConnection::onConnected(void (*callback)()) {
    onConnectedCallback = callback;
}

void WiFiConnection::onDisconnected(void (*callback)()) {
    onDisconnectedCallback = callback;
}

int WiFiConnection::getQuality() const {
    if (!isConnected()) return 0;
    if (wifiMode == MAKEGPT_WIFI_AP) return 100;

    int rssi = WiFi.RSSI();
    if (rssi <= -100) return 0;
    if (rssi >= -50) return 100;
    return 2 * (rssi + 100);
}

MakeGPTWiFiMode WiFiConnection::getMode() const {
    return wifiMode;
}

bool WiFiConnection::isAPMode() const {
    return wifiMode == MAKEGPT_WIFI_AP;
}

bool WiFiConnection::isSTAMode() const {
    return wifiMode == MAKEGPT_WIFI_STA;
}

void WiFiConnection::setMaxConnections(int max) {
    maxConnections = max;
}

int WiFiConnection::getConnectedClients() const {
    if (wifiMode == MAKEGPT_WIFI_AP) {
        return WiFi.softAPgetStationNum();
    }
    return 0;
}

void WiFiConnection::setAPIP(IPAddress ip, IPAddress gw, IPAddress sn) {
    if (wifiMode == MAKEGPT_WIFI_AP) {
        useStaticIP = true;
        staticIP = ip;
        gateway = gw;
        subnet = sn;
    }
}

#endif // MAKEGPT_WIFI
