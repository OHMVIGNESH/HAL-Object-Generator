#include "medgpt_config.h"
#ifdef MAKEGPT_AUTOMATION

#include "AutomationController.h"

AutomationController::Rule::Rule(String n, bool (*c)(), void (*a)())
    : name(n), condition(c), action(a), enabled(true) {}

AutomationController::AutomationController(const String& nodeName)
    : ControllerNode(nodeName) {}

bool AutomationController::init() {
    Serial.println("[" + name + "] Automation controller initialized");
    return true;
}

void AutomationController::update() {
    if (!enabled) return;

    executeLogic();
    updateTimestamp();
}

void AutomationController::reset() {
    rules.clear();
}

void AutomationController::executeLogic() {
    // Execute all enabled rules
    for (Rule& rule : rules) {
        if (rule.enabled && rule.condition != nullptr && rule.action != nullptr) {
            if (rule.condition()) {
                rule.action();
            }
        }
    }
}

void AutomationController::addRule(const String& ruleName, bool (*condition)(), void (*action)()) {
    rules.push_back(Rule(ruleName, condition, action));
    Serial.println("[" + name + "] Added rule: " + ruleName);
}

void AutomationController::enableRule(const String& ruleName) {
    for (Rule& rule : rules) {
        if (rule.name == ruleName) {
            rule.enabled = true;
            Serial.println("[" + name + "] Enabled rule: " + ruleName);
            return;
        }
    }
}

void AutomationController::disableRule(const String& ruleName) {
    for (Rule& rule : rules) {
        if (rule.name == ruleName) {
            rule.enabled = false;
            Serial.println("[" + name + "] Disabled rule: " + ruleName);
            return;
        }
    }
}

void AutomationController::clearRules() {
    rules.clear();
    Serial.println("[" + name + "] All rules cleared");
}

#endif // MAKEGPT_AUTOMATION
