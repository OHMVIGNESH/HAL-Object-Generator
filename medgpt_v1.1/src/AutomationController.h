#ifndef AUTOMATION_CONTROLLER_H
#define AUTOMATION_CONTROLLER_H

#include "ControllerNode.h"
#include "sensors/LightDependentResistor.h"
#include "actuators/RelaySwitch.h"

/**
 * @brief Automation Controller
 * 
 * Example controller that manages automated logic between sensors and actuators.
 * Can be extended with custom rules and behaviors.
 */
class AutomationController : public ControllerNode {
private:
    struct Rule {
        String name;
        bool (*condition)();
        void (*action)();
        bool enabled;

        Rule(String n, bool (*c)(), void (*a)());
    };

    std::vector<Rule> rules;

public:
    AutomationController(const String& nodeName);

    bool init() override;
    void update() override;
    void reset() override;
    void executeLogic() override;

    // Rule management
    void addRule(const String& ruleName, bool (*condition)(), void (*action)());
    void enableRule(const String& ruleName);
    void disableRule(const String& ruleName);
    void clearRules();

    int getRuleCount() const { return rules.size(); }
};

#endif // AUTOMATION_CONTROLLER_H
