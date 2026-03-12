# Updated - Combined compile and upload into single button using Arduino CLI
# Uses arduino-cli compile --upload command for one-step deployment 
import streamlit as st
import toml
from io import StringIO
import os
from pathlib import Path
import sys
import re

import shutil as _shutil_sys
import platform as _platform_sys

def _get_arduino_cli():
    """Return arduino-cli executable path, auto-detecting OS."""
    cli = _shutil_sys.which("arduino-cli") or _shutil_sys.which("arduino-cli.exe")
    if cli:
        return cli
    if _platform_sys.system() == "Windows":
        import os as _os
        candidates = [
            "C:\\Program Files\\arduino-cli\\arduino-cli.exe",
            _os.path.expandvars("%LOCALAPPDATA%\\Programs\\arduino-cli\\arduino-cli.exe"),
            _os.path.expandvars("%USERPROFILE%\\bin\\arduino-cli.exe"),
        ]
        for c in candidates:
            if _os.path.isfile(c):
                return c
        return "C:\\Program Files\\arduino-cli\\arduino-cli.exe"
    return "/home/maxadmin/bin/arduino-cli"

def _get_default_port():
    """Return a sensible default serial port for the current OS."""
    if _platform_sys.system() == 'Windows':
        return 'COM3'
    return '/dev/ttyACM0'

import anthropic

# Predefined component templates
COMPONENT_TEMPLATES = {
    "DHT22": {
        "component": {
            "name": "DHT22",
            "type": "sensor"
        },
        "dependencies": {
            "libraries": ["DHT"],
            "includes": ["DHT.h"]
        },
        "pins": {
            "data": {"type": "digital", "default": 2}
        },
        "initialization": {
            "constructor": "DHT dht({data}, DHT22)",
            "setup": "dht.begin()",
            "delay_ms": 2000
        },
        "functions": {
            "read_temperature": {
                "call": "dht.readTemperature()",
                "return_type": "float",
                "parameters": []
            },
            "read_humidity": {
                "call": "dht.readHumidity()",
                "return_type": "float",
                "parameters": []
            }
        },
        "timing": {
            "min_read_interval_ms": 2000
        },
        "error_handling": {
            "check": "isnan({result})"
        }
    },
    "Servo": {
        "component": {
            "name": "Servo",
            "type": "actuator"
        },
        "dependencies": {
            "libraries": ["Servo"],
            "includes": ["Servo.h"]
        },
        "pins": {
            "signal": {"type": "pwm", "default": 9}
        },
        "initialization": {
            "constructor": "Servo servo",
            "setup": "servo.attach({signal})"
        },
        "functions": {
            "write": {
                "call": "servo.write({angle})",
                "return_type": "void",
                "parameters": [{"name": "angle", "type": "int", "range": [0, 180]}]
            },
            "read": {
                "call": "servo.read()",
                "return_type": "int",
                "parameters": []
            }
        },
        "timing": {
            "movement_delay_ms": 15
        }
    },
    "BMP280": {
        "component": {
            "name": "BMP280",
            "type": "sensor"
        },
        "dependencies": {
            "libraries": ["Adafruit_BMP280"],
            "includes": ["Adafruit_BMP280.h"]
        },
        "pins": {
            "sda": {"type": "i2c", "default": "SDA"},
            "scl": {"type": "i2c", "default": "SCL"}
        },
        "initialization": {
            "constructor": "Adafruit_BMP280 bmp",
            "setup": "bmp.begin(0x76)"
        },
        "functions": {
            "read_temperature": {
                "call": "bmp.readTemperature()",
                "return_type": "float",
                "parameters": []
            },
            "read_pressure": {
                "call": "bmp.readPressure()",
                "return_type": "float",
                "parameters": []
            },
            "read_altitude": {
                "call": "bmp.readAltitude({sea_level_pressure})",
                "return_type": "float",
                "parameters": [{"name": "sea_level_pressure", "type": "float", "default": 1013.25}]
            }
        }
    },
    "LCD1602_I2C": {
        "component": {
            "name": "LCD1602_I2C",
            "type": "display"
        },
        "dependencies": {
            "libraries": ["LiquidCrystal_I2C"],
            "includes": ["LiquidCrystal_I2C.h"]
        },
        "pins": {
            "sda": {"type": "i2c", "default": "SDA"},
            "scl": {"type": "i2c", "default": "SCL"}
        },
        "initialization": {
            "constructor": "LiquidCrystal_I2C lcd(0x27, 16, 2)",
            "setup": "lcd.init()\nlcd.backlight()"
        },
        "functions": {
            "clear": {
                "call": "lcd.clear()",
                "return_type": "void",
                "parameters": []
            },
            "print": {
                "call": "lcd.print({text})",
                "return_type": "void",
                "parameters": [{"name": "text", "type": "string"}]
            },
            "set_cursor": {
                "call": "lcd.setCursor({col}, {row})",
                "return_type": "void",
                "parameters": [
                    {"name": "col", "type": "int"},
                    {"name": "row", "type": "int"}
                ]
            }
        }
    },
    "Ultrasonic_HC-SR04": {
        "component": {
            "name": "Ultrasonic_HC-SR04",
            "type": "sensor"
        },
        "dependencies": {
            "libraries": [],
            "includes": []
        },
        "pins": {
            "trig": {"type": "digital", "default": 7},
            "echo": {"type": "digital", "default": 8}
        },
        "initialization": {
            "constructor": "",
            "setup": "pinMode({trig}, OUTPUT)\npinMode({echo}, INPUT)"
        },
        "functions": {
            "read_distance": {
                "call": """digitalWrite({trig}, LOW)
delayMicroseconds(2)
digitalWrite({trig}, HIGH)
delayMicroseconds(10)
digitalWrite({trig}, LOW)
long duration = pulseIn({echo}, HIGH)
float distance = duration * 0.034 / 2""",
                "return_type": "float",
                "parameters": []
            }
        },
        "timing": {
            "min_read_interval_ms": 60
        }
    },
    "LED": {
        "component": {
            "name": "LED",
            "type": "actuator"
        },
        "dependencies": {
            "libraries": [],
            "includes": []
        },
        "pins": {
            "pin": {"type": "digital", "default": 13}
        },
        "initialization": {
            "constructor": "",
            "setup": "pinMode({pin}, OUTPUT)"
        },
        "functions": {
            "on": {
                "call": "digitalWrite({pin}, HIGH)",
                "return_type": "void",
                "parameters": []
            },
            "off": {
                "call": "digitalWrite({pin}, LOW)",
                "return_type": "void",
                "parameters": []
            },
            "toggle": {
                "call": "digitalWrite({pin}, !digitalRead({pin}))",
                "return_type": "void",
                "parameters": []
            }
        }
    },
    "Button": {
        "component": {
            "name": "Button",
            "type": "sensor"
        },
        "dependencies": {
            "libraries": [],
            "includes": []
        },
        "pins": {
            "pin": {"type": "digital", "default": 2}
        },
        "initialization": {
            "constructor": "",
            "setup": "pinMode({pin}, INPUT_PULLUP)"
        },
        "functions": {
            "is_pressed": {
                "call": "digitalRead({pin}) == LOW",
                "return_type": "bool",
                "parameters": []
            },
            "read": {
                "call": "digitalRead({pin})",
                "return_type": "int",
                "parameters": []
            }
        }
    }
}

def generate_toml(component_data):
    """Convert component dictionary to TOML string"""
    output = StringIO()
    toml.dump(component_data, output)
    return output.getvalue()

def save_toml_to_workspace(component_name, toml_content, base_dir="workdirectory_v1"):
    """
    Save TOML file to workdirectory_v1/objects/nameOfObject/ structure
    Returns the full path where the file was saved and status message
    """
    import sys

    # Log to stderr so it shows in terminal
    def log(msg):
        print(msg, file=sys.stderr, flush=True)

    log("=" * 70)
    log("SAVE TOML TO WORKSPACE - CALLED!")
    log(f"Component Name: {component_name}")
    log(f"Content Length: {len(toml_content)} chars")
    log("=" * 70)

    # Get the current working directory where the script is running
    BASE_DIR = Path(__file__).resolve().parent
    log(f"BASE_DIR: {BASE_DIR}")

    object_dir = BASE_DIR / base_dir / "objects" / component_name
    log(f"Target Directory: {object_dir}")

    # Create directory
    object_dir.mkdir(parents=True, exist_ok=True)
    log(f"Directory created/exists: {object_dir.exists()}")

    # Save the TOML file
    toml_file_path = object_dir / f"{component_name}.toml"
    log(f"File Path: {toml_file_path}")

    # Write the file
    with open(toml_file_path, 'w', encoding='utf-8') as f:
        bytes_written = f.write(toml_content)
    log(f"Bytes written: {bytes_written}")

    # Force flush to disk (cross-platform)
    try:
        import os
        if hasattr(os, 'sync'):
            os.sync()
    except Exception:
        pass

    # Verify
    if toml_file_path.exists():
        size = toml_file_path.stat().st_size
        log(f"✓ SUCCESS - File exists! Size: {size} bytes")
        status = f"✓ File saved successfully: {size} bytes"
    else:
        log(f"✗ ERROR - File does NOT exist after write!")
        status = "✗ File was not created"

    log("=" * 70)

    return str(toml_file_path), status

def save_test_ino_to_workspace(component_name, test_code_content, config_content="",
                               base_dir="workdirectory_v1", library_src_path=None):
    """
    Save test .ino file and medgpt_config.h to workdirectory_v1/objects/nameOfObject/ structure.
    If library_src_path is provided, also copies the sketch into the library's
    examples/{ComponentName}/ folder (standard Arduino library structure).
    Returns the full path where the .ino file was saved and status message.
    """
    import sys
    import re as _re

    # Log to stderr so it shows in terminal
    def log(msg):
        print(msg, file=sys.stderr, flush=True)

    log("=" * 70)
    log("SAVE TEST INO TO WORKSPACE - CALLED!")
    log(f"Component Name: {component_name}")
    log(f"Content Length: {len(test_code_content)} chars")
    log("=" * 70)

    # Sanitize: remove all non-alphanumeric chars so directory and file names are valid
    safe_class_name = _re.sub(r'[^A-Za-z0-9]', '', component_name)

    # Get the current working directory where the script is running
    BASE_DIR = Path(__file__).resolve().parent
    log(f"BASE_DIR: {BASE_DIR}")

    object_dir = BASE_DIR / base_dir / "objects" / safe_class_name
    log(f"Target Directory: {object_dir}")

    # Create directory
    object_dir.mkdir(parents=True, exist_ok=True)
    log(f"Directory created/exists: {object_dir.exists()}")

    # Save the test .ino file with component name (Arduino CLI requirement)
    test_file_path = object_dir / f"{safe_class_name}.ino"
    log(f"File Path: {test_file_path}")

    # Write the file
    with open(test_file_path, 'w', encoding='utf-8') as f:
        bytes_written = f.write(test_code_content)
    log(f"Bytes written: {bytes_written}")

    # Force flush to disk (cross-platform)
    try:
        if hasattr(os, 'sync'):
            os.sync()
    except Exception:
        pass

    # Verify
    if test_file_path.exists():
        size = test_file_path.stat().st_size
        log(f"✓ SUCCESS - {safe_class_name}.ino exists! Size: {size} bytes")
        status = f"✓ {safe_class_name}.ino saved: {size} bytes"
    else:
        log(f"✗ ERROR - {safe_class_name}.ino does NOT exist after write!")
        status = f"✗ {safe_class_name}.ino was not created"

    # Save medgpt_config.h if provided
    if config_content:
        config_file_path = object_dir / "medgpt_config.h"
        log(f"Config File Path: {config_file_path}")

        with open(config_file_path, 'w', encoding='utf-8') as f:
            config_bytes_written = f.write(config_content)
        log(f"Config bytes written: {config_bytes_written}")

        # Force flush (cross-platform)
        try:
            if hasattr(os, 'sync'):
                os.sync()
        except Exception:
            pass

        # Verify config file
        if config_file_path.exists():
            config_size = config_file_path.stat().st_size
            log(f"✓ SUCCESS - medgpt_config.h exists! Size: {config_size} bytes")
            status += f"\n✓ medgpt_config.h saved: {config_size} bytes"
        else:
            log(f"✗ ERROR - medgpt_config.h does NOT exist after write!")
            status += "\n✗ medgpt_config.h was not created"

    # ── Mirror into library examples/ folder (Arduino standard structure) ──────
    if library_src_path:
        try:
            _lib_root = Path(library_src_path).parent   # e.g. medgpt_v1.1/
            _ex_dir   = _lib_root / "examples" / safe_class_name
            _ex_dir.mkdir(parents=True, exist_ok=True)
            _ex_path  = _ex_dir / f"{safe_class_name}.ino"
            _ex_path.write_text(test_code_content, encoding="utf-8")
            log(f"✓ Example saved to library: {_ex_path}")
            status += f"\n✓ Example saved → {_ex_path}"
        except Exception as _ex_e:
            log(f"⚠ Could not save to library examples: {_ex_e}")

    log("=" * 70)

    return str(test_file_path), status

def generate_code_objects_with_claude(component_name, toml_content, base_dir="workdirectory_v1",
                                       mcu_context: str = None):
    """
    Generate .h and .cpp files using Claude API based on TOML configuration
    Returns tuple: (header_path, cpp_path, status_message)
    """
    import sys

    def log(msg):
        print(msg, file=sys.stderr, flush=True)

    log("=" * 70)
    log("GENERATE CODE OBJECTS WITH CLAUDE - CALLED!")
    log(f"Component Name: {component_name}")
    log("=" * 70)

    try:
        # Get API key from environment
        api_key = get_api_key()
        if not api_key:
            return None, None, "❌ ANTHROPIC_API_KEY not found in environment"

        log("✓ API Key found")

        # Parse TOML to determine component type
        component_data = toml.loads(toml_content)
        component_type = component_data.get("component", {}).get("type", "sensor")

        # Determine base class
        if component_type == "sensor":
            base_class = "SensorNode"
            base_include = "SensorNode.h"
        elif component_type == "actuator":
            base_class = "ActuatorNode"
            base_include = "ActuatorNode.h"
        elif component_type == "display":
            base_class = "ActuatorNode"
            base_include = "ActuatorNode.h"
        else:
            base_class = "Node"
            base_include = "Node.h"

        log(f"Component Type: {component_type}")
        log(f"Base Class: {base_class}")

        # Sanitize component name for use in filenames, class names, and defines
        import re as _re
        # Strip ALL non-alphanumeric chars: "Pulse Oximeter & Heart Rate" → "PulseOximeterHeartRate"
        safe_class_name = _re.sub(r'[^A-Za-z0-9]', '', component_name)
        # For defines: replace non-alphanum with underscore then collapse runs: "PULSE_OXIMETER_HEART_RATE"
        safe_define_suffix = _re.sub(r'_+', '_', _re.sub(r'[^A-Z0-9]', '_', component_name.upper())).strip('_')
        safe_define_name = f"MEDGPT_{safe_define_suffix}"
        safe_header_guard = f"{safe_define_suffix}_H"

        # Create Claude client
        client = anthropic.Anthropic(api_key=api_key)

        # MCU architecture context (injected from selected MCU profile)
        _mcu_ctx = mcu_context or MCU_PROFILES["esp32s3"]["arch"]

        # Prepare prompt for Claude
        prompt = f"""You are an expert embedded C++ developer generating Arduino HAL components.

**Target Platform:**
{_mcu_ctx}

I need you to generate a header (.h) and implementation (.cpp) file for an Arduino component based on the TOML configuration below.
Adapt ALL includes, pin numbers, API calls, memory usage, and hardware interfaces to the target platform above.

**TOML Configuration:**
```toml
{toml_content}
```

**Requirements:**
1. The class should be named: `{safe_class_name}`
2. It should inherit from: `{base_class}`
3. Include the base class header: `{base_include}`
4. Follow this pattern structure:

**CRITICAL - Pin Configuration:**
CAREFULLY read the [pins] section in the TOML. The pins section defines ALL hardware pins used by this component:
- Extract pin information from TOML [pins] section
- Each pin has: name, type, and default value
- Use the pin information to create appropriate member variables
- Configure pins in the init() method based on their type
- Pin types: "digital", "analog", "i2c", "spi", "uart", "pwm", "power", "ground"
- Example: if TOML has [pins.data] with type="digital" and default=4, use pin 4 for data

**CRITICAL - Hardware Interface Instructions:**
CAREFULLY read the TOML description, dependencies, and pin types. If the component uses a hardware interface (I2C, SPI, UART, etc.) or external chip/module:
- DO NOT use direct GPIO functions (pinMode, digitalRead, digitalWrite) for hardware interfaces
- MUST include the appropriate hardware library from [dependencies.libraries] section
- MUST create the library object as a private member variable
- MUST use the library's methods (e.g., mcp.pinMode(), mcp.digitalRead())
- MUST initialize the hardware interface in init() with proper address/configuration from TOML
- Extract I2C addresses, SPI settings, baud rates etc. from TOML configuration

Examples:
- MCP23017 I/O Expander (I2C) → Use Adafruit_MCP23X17 library, call mcp.begin_I2C(0x21), mcp.pinMode(), mcp.digitalRead()
- DHT11 sensor (1-Wire) → Use DHT library with pin from [pins], call dht.begin(), dht.readTemperature()
- MPU6050 IMU (I2C) → Use Adafruit_MPU6050 library, call mpu.begin(), mpu.getAccelerometerSensor()
- Direct GPIO button → Use pinMode(pin, INPUT_PULLUP) and digitalRead(pin) ONLY if no hardware interface mentioned

**For Sensors (SensorNode):**
- Constructor with pin parameters
- CRITICAL: In the constructor initialization list, call base class as: `SensorNode(basename, pin, 100)`
  (where basename is the static constexpr, pin is the sensor pin, and 100 is the read interval)
- Override: `bool init()`, `void update()`, `void reset()`, `int getRawValue()`, `String getType() const`
- CRITICAL: The `getType()` method MUST return the component class name as a String (e.g., return "RfidReader";)
- Add specific getter methods based on TOML functions
- Include necessary library headers from TOML dependencies
- If using external hardware interface: add library object as private member, initialize it properly

**For Actuators (ActuatorNode):**
- Constructor with pin parameters
- CRITICAL: In the constructor initialization list, call base class as: `ActuatorNode(basename, pin)`
  (where basename is the static constexpr and pin is the actuator pin)
- Override: `bool init()`, `void update()`, `void reset()`, `void turnOn()`, `void turnOff()`, `String getType() const`
- CRITICAL: The `getType()` method MUST return the component class name as a String (e.g., return "ServoMotor";)
- Add specific control methods based on TOML functions
- Include necessary library headers from TOML dependencies
- If using external hardware interface: add library object as private member, initialize it properly

**For Communication/Other Nodes (Node):**
- Constructor with appropriate parameters based on hardware interface
- CRITICAL: In the constructor initialization list, call base class as: `Node(basename)`
  (where basename is the static constexpr)
- Override: `bool init()`, `void update()`, `void reset()`, `String getType() const`
- CRITICAL: The `getType()` method MUST return the component class name as a String (e.g., return "MQTTClient";)
- Add component-specific methods based on TOML functions
- Include necessary library headers from TOML dependencies
- If using external hardware interface: add library object as private member, initialize it properly

**Code Style:**
- Use proper header guards: `#ifndef {safe_header_guard}` and `#define {safe_header_guard}`
- Add brief Doxygen-style comments for the class
- Include a static `basename` constexpr for node naming (lowercase)
- Initialize member variables in constructor initialization list
- Use `Serial.println` for debug output in init()
- Call `updateTimestamp()` in update() method
- Follow the patterns from Arduino MakeGPT framework

**CRITICAL - Avoid macro name collisions:**
- NEVER name private member variables or constants with the same name as macros from included external libraries
  (e.g., do NOT use `MLX90614_ADDR`, `DHT11`, `ADXL345_ADDRESS` etc. as member variable names)
- If you need to store a sensor I2C address or default value, use a generic name like `DEFAULT_I2C_ADDR` or `SENSOR_ADDR`
- External library macros (defined with `#define`) will silently replace identically-named class members, causing compile errors

**Output Format:**
Provide ONLY two code blocks:
1. First code block labeled "HEADER" containing the .h file
2. Second code block labeled "CPP" containing the .cpp file

IMPORTANT:
- Do NOT include the labels (HEADER, CPP) inside the code blocks themselves
- Labels should be OUTSIDE the code fences, not inside
- Start each code block directly with the actual C++ code
- Do not include any explanations, just the code blocks with labels

**CRITICAL - Header File (.h) Format:**
The .h file MUST have ONLY header guards - NO #ifdef MEDGPT_ wrapper:
```cpp
#ifndef COMPONENTNAME_H
#define COMPONENTNAME_H

#include "ActuatorNode.h"  // or SensorNode.h or Node.h
// ... other includes ...

class ComponentName : public ActuatorNode {{
    // ... class definition ...
}};

#endif // COMPONENTNAME_H
```

**CRITICAL - Implementation File (.cpp) Format:**
The .cpp file MUST have the medgpt_config.h include and #ifdef wrapper:
```cpp
#include "medgpt_config.h"
#ifdef {safe_define_name}

#include "{safe_class_name}.h"
// ... other includes ...

// ... all implementation code ...

#endif
```

**CRITICAL - DO NOT put #ifdef MEDGPT_ wrapper in .h files!**
Only .cpp files should have the #ifdef wrapper. Header files must always define the class.

**CRITICAL - Complete Example for Actuator (e.g., ServoMotor):**

HEADER FILE (ServoMotor.h) - NO IFDEF WRAPPER:
```cpp
#ifndef SERVOMOTOR_H
#define SERVOMOTOR_H

#include "ActuatorNode.h"
#include <ESP32Servo.h>

/**
 * @brief Servo Motor control using ESP32Servo library
 */
class ServoMotor : public ActuatorNode {{
public:
    static constexpr const char* basename = "servo";

    // Constructor
    ServoMotor(int pin);

    // Override base class methods
    bool init() override;
    void update() override;
    void reset() override;
    void turnOn() override;
    void turnOff() override;
    String getType() const override;

    // Servo-specific methods
    void setAngle(int angle);
    void moveToMin();
    void moveToMax();
    int getCurrentAngle() const;

private:
    Servo servo;
    int currentAngle;
    int minAngle;
    int maxAngle;
}};

#endif // SERVOMOTOR_H
```

CPP FILE (ServoMotor.cpp):
```cpp
#include "medgpt_config.h"
#ifdef MEDGPT_SERVOMOTOR

#include "ServoMotor.h"

ServoMotor::ServoMotor(int pin)
    : ActuatorNode(basename, pin), currentAngle(90), minAngle(0), maxAngle(180) {{
}}

bool ServoMotor::init() {{
    Serial.println("ServoMotor: Initializing...");
    servo.attach(pin);
    setAngle(90); // Center position
    Serial.println("ServoMotor: Initialized successfully");
    return true;
}}

void ServoMotor::update() {{
    updateTimestamp();
}}

void ServoMotor::reset() {{
    setAngle(90);
}}

void ServoMotor::turnOn() {{
    setAngle(maxAngle);
}}

void ServoMotor::turnOff() {{
    setAngle(minAngle);
}}

String ServoMotor::getType() const {{
    return "ServoMotor";
}}

void ServoMotor::setAngle(int angle) {{
    currentAngle = constrain(angle, minAngle, maxAngle);
    servo.write(currentAngle);
}}

void ServoMotor::moveToMin() {{
    setAngle(minAngle);
}}

void ServoMotor::moveToMax() {{
    setAngle(maxAngle);
}}

int ServoMotor::getCurrentAngle() const {{
    return currentAngle;
}}

#endif
```

**FOLLOW THIS EXACT PATTERN:**
- .h file: ONLY header guards (#ifndef/#define/#endif) - NO #ifdef MEDGPT_ wrapper
- .cpp file: MUST have #include "medgpt_config.h" and #ifdef MEDGPT_COMPONENTNAME wrapper
- Class must be fully defined in .h (always visible)
- All method implementations in .cpp (conditionally compiled)
"""

        log("Calling Claude API...")

        # Call Claude API
        message = client.messages.create(
            model="claude-sonnet-4-6",
            max_tokens=4000,
            messages=[
                {"role": "user", "content": prompt}
            ]
        )

        response_text = message.content[0].text
        log(f"✓ Claude API response received ({len(response_text)} chars)")

        # Parse response to extract header and cpp
        header_code = ""
        cpp_code = ""

        # Method 1: Look for labeled code blocks
        lines = response_text.split('\n')
        current_section = None
        current_code = []
        in_code_block = False

        for line in lines:
            # Check for section headers (HEADER or CPP labels)
            upper_line = line.upper()
            if 'HEADER' in upper_line and ('.H' in upper_line or 'FILE' in upper_line):
                # Save previous section if exists
                if current_code and current_section:
                    if current_section == "header":
                        header_code = '\n'.join(current_code)
                    elif current_section == "cpp":
                        cpp_code = '\n'.join(current_code)
                current_code = []
                current_section = "header"
                in_code_block = False
                continue
            elif ('CPP' in upper_line or 'IMPLEMENTATION' in upper_line) and ('.CPP' in upper_line or 'FILE' in upper_line):
                # Save previous section if exists
                if current_code and current_section == "header":
                    header_code = '\n'.join(current_code)
                current_code = []
                current_section = "cpp"
                in_code_block = False
                continue
            
            # Handle code block markers
            if line.strip().startswith('```'):
                if not in_code_block:
                    in_code_block = True
                else:
                    # End of code block
                    in_code_block = False
                    if current_code and current_section:
                        if current_section == "header":
                            header_code = '\n'.join(current_code)
                        elif current_section == "cpp":
                            cpp_code = '\n'.join(current_code)
                        current_code = []
                continue
            
            # Collect code lines (including empty lines to preserve formatting)
            if current_section and in_code_block:
                current_code.append(line)

        # Handle last section
        if current_code and current_section:
            if current_section == "header":
                header_code = '\n'.join(current_code)
            elif current_section == "cpp":
                cpp_code = '\n'.join(current_code)

        log(f"Header code extracted (Method 1): {len(header_code)} chars")
        log(f"CPP code extracted (Method 1): {len(cpp_code)} chars")

        # Method 2: Fallback - split by code blocks if Method 1 failed
        if not header_code or not cpp_code:
            log("Method 1 failed, trying fallback method...")
            if "```" in response_text:
                blocks = response_text.split("```")
                # Filter to get actual code blocks (odd indices after split)
                code_blocks = []
                for i, block in enumerate(blocks):
                    if i % 2 == 1:  # Odd indices are code blocks
                        # Remove language identifier if present
                        lines = block.strip().split('\n')
                        if lines and lines[0].strip() in ['cpp', 'c++', 'c', 'h']:
                            block = '\n'.join(lines[1:])
                        code_blocks.append(block.strip())
                
                if len(code_blocks) >= 2:
                    header_code = code_blocks[0]
                    cpp_code = code_blocks[1]
                    log(f"Header code extracted (Method 2): {len(header_code)} chars")
                    log(f"CPP code extracted (Method 2): {len(cpp_code)} chars")
                elif len(code_blocks) == 1:
                    log("Only one code block found, trying to split by #include patterns...")
                    # Try to split the single block into header and cpp
                    full_code = code_blocks[0]
                    # Look for the transition from header to cpp (usually after #endif or before first function definition)
                    lines = full_code.split('\n')
                    split_idx = -1
                    for i, line in enumerate(lines):
                        if '#endif' in line and i < len(lines) - 1:
                            split_idx = i + 1
                            break
                    if split_idx > 0:
                        header_code = '\n'.join(lines[:split_idx])
                        cpp_code = '\n'.join(lines[split_idx:])
                        log(f"Split single block: {len(header_code)} chars header, {len(cpp_code)} chars cpp")

        if not header_code or not cpp_code:
            log("❌ All parsing methods failed")
            log(f"Response preview: {response_text[:500]}...")
            return None, None, "❌ Failed to parse header and cpp from Claude response"

        # Clean up label artifacts from generated code
        def clean_label_artifacts(code):
            """Remove HEADER/CPP label lines from the code"""
            lines = code.split('\n')
            cleaned_lines = []
            for line in lines:
                stripped = line.strip()
                # Skip lines that are just labels (HEADER, CPP, or comments with these)
                if stripped in ['HEADER', 'CPP', '// HEADER', '// CPP']:
                    continue
                # Skip comment-only lines at the start that contain these labels
                if not cleaned_lines and stripped.startswith('//') and ('HEADER' in stripped.upper() or 'CPP' in stripped.upper()):
                    continue
                cleaned_lines.append(line)
            return '\n'.join(cleaned_lines)

        header_code = clean_label_artifacts(header_code)
        cpp_code = clean_label_artifacts(cpp_code)
        log("✓ Cleaned label artifacts from generated code")

        # Save files (use safe_class_name to avoid spaces in filenames/directories)
        BASE_DIR = Path(__file__).resolve().parent
        object_dir = BASE_DIR / base_dir / "objects" / safe_class_name
        object_dir.mkdir(parents=True, exist_ok=True)

        header_path = object_dir / f"{safe_class_name}.h"
        cpp_path = object_dir / f"{safe_class_name}.cpp"

        # Write header file
        with open(header_path, 'w', encoding='utf-8') as f:
            f.write(header_code)

        # Write cpp file
        with open(cpp_path, 'w', encoding='utf-8') as f:
            f.write(cpp_code)

        try:
            if hasattr(os, 'sync'):
                os.sync()
        except Exception:
            pass

        # Verify files
        if header_path.exists() and cpp_path.exists():
            header_size = header_path.stat().st_size
            cpp_size = cpp_path.stat().st_size
            log(f"✓ Files created successfully!")
            log(f"  Header: {header_size} bytes")
            log(f"  CPP: {cpp_size} bytes")
            status = f"✓ Generated {header_size}B header + {cpp_size}B cpp"
            return str(header_path), str(cpp_path), status
        else:
            return None, None, "❌ Files were not created"

    except Exception as e:
        log(f"❌ ERROR: {str(e)}")
        import traceback
        traceback.print_exc(file=sys.stderr)
        return None, None, f"❌ Error: {str(e)}"

def generate_makegpt_config(component_name):
    """
    Generate medgpt_config.h file with the component's define
    Returns: config file content as string
    """
    import re as _re
    safe_name = _re.sub(r'_+', '_', _re.sub(r'[^A-Z0-9]', '_', component_name.upper())).strip('_')
    define_name = f"MEDGPT_{safe_name}"

    config_content = f"""#ifndef MEDGPT_CONFIG_H
#define MEDGPT_CONFIG_H

/**
 * @file medgpt_config.h
 * @brief MedGPT Library Configuration File
 *
 * Uncomment the modules you want to use in your project.
 * This helps reduce compilation time and binary size by only
 * including the components you need.
 */

// ===================================================
// ========== Component Configuration ================
// ===================================================

#define {define_name}

// ===================================================
// ========== Debug Configuration ====================
// ===================================================

// Uncomment to enable debug output
// #define MEDGPT_DEBUG

#ifdef MEDGPT_DEBUG
    #define MEDGPT_DEBUG_PRINT(x) Serial.print(x)
    #define MEDGPT_DEBUG_PRINTLN(x) Serial.println(x)
#else
    #define MEDGPT_DEBUG_PRINT(x)
    #define MEDGPT_DEBUG_PRINTLN(x)
#endif

#endif // MEDGPT_CONFIG_H
"""
    return config_content

def generate_test_ino_code(component_name, component_type, version, header_path,
                           toml_content=None, mcu_context: str = None):
    """
    Generate Arduino test .ino code for the component using Claude API
    Reads the .h file and generates test code in NodeManager format
    Returns: (success, ino_code_or_error_message, config_content)
    """
    import sys
    import toml

    def log(msg):
        print(msg, file=sys.stderr, flush=True)

    log("=" * 70)
    log("GENERATE TEST INO CODE - CALLED!")
    log(f"Component: {component_name}")
    log(f"Type: {component_type}")
    log(f"Version: {version}")
    log(f"Header Path: {header_path}")
    log("=" * 70)

    try:
        # Get API key from environment
        api_key = get_api_key()
        if not api_key:
            return False, "❌ ANTHROPIC_API_KEY not found in environment"

        log("✓ API Key found")

        # Read the header file
        if not Path(header_path).exists():
            log(f"✗ Header file not found: {header_path}")
            return False, f"❌ Header file not found at {header_path}"

        with open(header_path, 'r', encoding='utf-8') as f:
            header_content = f.read()

        log(f"✓ Header file read ({len(header_content)} chars)")

        # Parse TOML to get pin and library information
        pin_info = ""
        library_info = ""
        constructor_params = ""
        toml_data = {}

        if toml_content:
            try:
                toml_data = toml.loads(toml_content)

                # Extract libraries
                libraries = toml_data.get('libraries', [])
                if isinstance(libraries, str):
                    libraries = [lib.strip() for lib in libraries.split(',')]

                if libraries:
                    log(f"✓ Found libraries in TOML: {libraries}")
                    library_info = "\n**Required Libraries from TOML:**\n"
                    for lib in libraries:
                        library_info += f"- {lib}\n"

                # Extract pins with detailed information
                pins = toml_data.get('pins', {})
                if pins:
                    log(f"✓ Found pins in TOML: {pins}")
                    pin_info = "\n**Pin Configuration from TOML:**\n"
                    pin_list = []

                    for pin_name, pin_data in pins.items():
                        if isinstance(pin_data, dict):
                            # Pin is defined with type and default value
                            pin_type = pin_data.get('type', 'digital')
                            pin_default = pin_data.get('default', 'N/A')
                            pin_info += f"- {pin_name}: type={pin_type}, default={pin_default}\n"
                            pin_list.append((pin_name, pin_default))
                        else:
                            # Pin is just a value
                            pin_info += f"- {pin_name}: {pin_data}\n"
                            pin_list.append((pin_name, pin_data))

                    if pin_list:
                        # Create constructor parameter string
                        param_values = [str(p[1]) for p in pin_list if p[1] != 'N/A']
                        constructor_params = f"\n**CRITICAL - Constructor Parameters:**\nYou MUST instantiate the {component_name} object with these EXACT pin values in this order: {', '.join(param_values)}\n"
                        pin_info += constructor_params
                        log(f"✓ Constructor params: {param_values}")

            except Exception as e:
                log(f"⚠ Could not parse TOML: {e}")

        # Determine the define name for medgpt.h (sanitize: spaces/special → underscores, collapse runs)
        import re as _re
        _safe_suffix = _re.sub(r'_+', '_', _re.sub(r'[^A-Z0-9]', '_', component_name.upper())).strip('_')
        define_name = f"MEDGPT_{_safe_suffix}"

        # Create Claude client
        client = anthropic.Anthropic(api_key=api_key)

        # MCU architecture context
        _mcu_ctx_test = mcu_context or MCU_PROFILES["esp32s3"]["arch"]

        # Prepare prompt for Claude
        prompt = f"""You are an expert embedded developer working with the MakeGPT/medgpt framework.

Generate a complete Arduino test sketch (.ino file) for this component.

**Target Platform:**
{_mcu_ctx_test}

Adapt ALL pin numbers, API calls, Serial baud rates, and library usage to the target platform above.

**Component Header File:**
```cpp
{header_content}
```

**Component Information:**
- Component Name: {component_name}
- Component Type: {component_type}
- MakeGPT Version: {version}
- Define Flag: {define_name}
{library_info}{pin_info}

**CRITICAL REQUIREMENTS:**

1. **Include Structure** - Use ONLY this pattern:
   ```cpp
   #include <medgpt.h>
   ```

   DO NOT add #include "medgpt_config.h" - it's already in the .cpp files
   DO NOT add #define statements in the .ino file
   DO NOT add any other includes. All component headers are included via medgpt.h.

2. **Component Instantiation - CRITICAL**:
   - FIRST: Find the constructor in the header file above
   - SECOND: If TOML Pin Configuration is provided, use those EXACT pin values in the EXACT order
   - THIRD: If no TOML pins provided, analyze the constructor parameters:
     * Look at parameter names (e.g., sdaPin, sclPin, dataPin, etc.)
     * Choose sensible GPIO pins appropriate for the target platform listed above
     * Match the parameter count and order from the constructor
   - Create instance with correct parameters: `{component_name} componentName(pin1, pin2, ...);`
   - Example: If constructor is `{component_name}(int sdaPin, int sclPin)` and TOML says sda=8, scl=9
     Then use: `{component_name} component(8, 9);`

3. **Pin Values Priority**:
   - HIGHEST PRIORITY: Use pins from TOML configuration if provided
   - If no TOML: Analyze constructor parameter names and choose logical GPIO pins for the target platform
   - Refer to the Target Platform section above for default I2C, SPI, and digital GPIO pins
   - Never use reserved pins (Flash, USB, WiFi chip, etc.) listed in the platform notes

4. **NodeManager Pattern**:
   ```cpp
   NodeManager nodeManager;
   {component_name} componentInstance(/* pins from TOML */);
   ```

5. **setup() Function**:
   - Serial.begin(115200);
   - Print component name and initialization message
   - nodeManager.registerNode(&componentInstance);
   - nodeManager.initAll();
   - Print success message

6. **loop() Function**:
   - Call nodeManager.updateAll() first
   - Based on the header file methods, demonstrate core functionality
   - Add Serial.print statements to show what's happening
   - Use delays (1000-2000ms) between operations
   - Keep it simple and functional

7. **Code Quality**:
   - Clean, readable code with comments
   - Test the most important 2-3 functions from the header
   - Handle errors gracefully
   - Make it ready to compile and run immediately

8. **Output Format**:
   - Return ONLY the raw .ino code
   - NO markdown code blocks (no ```cpp or ```)
   - NO explanations or comments outside the code
   - Just pure Arduino code ready to save as .ino

**IMPORTANT REMINDERS:**
- Use the EXACT component name "{component_name}" for the class
- Use the EXACT pins from the TOML configuration above
- Follow the NodeManager pattern strictly
- Study the header file to understand available methods
- Test only the main functionality, keep it simple

**COMPLETE WORKING EXAMPLE (ServoMotor on pin 48):**
```cpp
#include <medgpt.h>

NodeManager nodeManager;
ServoMotor servoMotor(48);

void setup() {{
  Serial.begin(115200);
  delay(1000);

  Serial.println("\\n=== ServoMotor Test ===");
  Serial.println("Initializing...");

  nodeManager.registerNode(&servoMotor);

  if (nodeManager.initAll()) {{
    Serial.println("✓ ServoMotor initialized successfully");
  }} else {{
    Serial.println("✗ Initialization failed");
    return;
  }}

  Serial.println("Starting test...");
}}

void loop() {{
  nodeManager.updateAll();

  // Test servo movements
  Serial.println("Moving to minimum position (0°)");
  servoMotor.moveToMin();
  delay(1000);

  Serial.println("Moving to center position (90°)");
  servoMotor.setAngle(90);
  delay(1000);

  Serial.println("Moving to maximum position (180°)");
  servoMotor.moveToMax();
  delay(1000);

  Serial.print("Current angle: ");
  Serial.println(servoMotor.getCurrentAngle());
  Serial.println("---");

  delay(2000);
}}
```

**NOW Generate the test code for {component_name} following the EXACT same pattern.**
Return ONLY the Arduino code with NO markdown formatting."""

        log("Calling Claude API...")

        # Call Claude API
        message = client.messages.create(
            model="claude-sonnet-4-5-20250929",
            max_tokens=3000,
            messages=[
                {"role": "user", "content": prompt}
            ]
        )

        ino_code = message.content[0].text.strip()
        log(f"✓ Claude API response received ({len(ino_code)} chars)")

        # Clean up response - remove markdown code blocks if present
        if ino_code.startswith("```"):
            lines = ino_code.split('\n')
            # Remove first line (```cpp or ```arduino or ```)
            lines = lines[1:]
            # Remove last line if it's ```
            if lines and lines[-1].strip() == "```":
                lines = lines[:-1]
            ino_code = '\n'.join(lines)

        # Verify the code contains essential elements
        if "#include" not in ino_code or "void setup()" not in ino_code or "void loop()" not in ino_code:
            log("✗ Generated code doesn't look like valid Arduino code")
            return False, "❌ Generated code is incomplete or invalid"

        log("✓ Test .ino code generated successfully!")

        # Generate medgpt_config.h content
        config_content = generate_makegpt_config(component_name)
        log("✓ medgpt_config.h content generated")
        log("=" * 70)

        return True, ino_code, config_content

    except Exception as e:
        log(f"❌ ERROR: {str(e)}")
        import traceback
        traceback.print_exc(file=sys.stderr)
        log("=" * 70)
        return False, f"❌ Error: {str(e)}", ""

def compile_and_generate_bin(ino_file_path, board_fqbn="esp32:esp32:esp32s3"):
    """
    Compile Arduino sketch using arduino-cli and generate .bin file with proper partitions
    Returns: (success, bin_file_path_or_error_message)
    """
    import sys
    import subprocess
    import tempfile

    def log(msg):
        print(msg, file=sys.stderr, flush=True)

    log("=" * 70)
    log("COMPILE AND GENERATE BIN - CALLED!")
    log(f"INO File: {ino_file_path}")
    log(f"Board FQBN: {board_fqbn}")
    log("=" * 70)

    try:
        ino_path = Path(ino_file_path)
        if not ino_path.exists():
            return False, f"❌ .ino file not found: {ino_file_path}"

        log(f"✓ Found .ino file: {ino_path.name}")

        # Create a temporary directory for the sketch
        # Arduino requires the sketch to be in a folder with the same name
        sketch_name = ino_path.stem
        temp_dir = Path(tempfile.mkdtemp(prefix=f"arduino_compile_{sketch_name}_"))
        sketch_dir = temp_dir / sketch_name
        sketch_dir.mkdir(parents=True)

        # Copy the .ino file to the sketch directory
        sketch_file = sketch_dir / ino_path.name
        with open(ino_path, 'r', encoding='utf-8') as src, open(sketch_file, 'w', encoding='utf-8') as dst:
            dst.write(src.read())

        log(f"✓ Created sketch directory: {sketch_dir}")

        # Compile using arduino-cli with export binaries option
        build_dir = temp_dir / "build"
        build_dir.mkdir(parents=True)

        compile_cmd = [
            _get_arduino_cli(),
            "compile",
            "--fqbn", board_fqbn,
            "--build-path", str(build_dir),
            "--export-binaries",  # This exports all necessary binaries
            str(sketch_dir)
        ]

        log(f"Running: {' '.join(compile_cmd)}")

        result = subprocess.run(
            compile_cmd,
            capture_output=True,
            text=True,
            timeout=300  # 5 minute timeout
        )

        log(f"Compile stdout: {result.stdout}")
        if result.stderr:
            log(f"Compile stderr: {result.stderr}")

        if result.returncode != 0:
            return False, f"❌ Compilation failed:\n{result.stderr}\n{result.stdout}"

        log("✓ Compilation successful!")

        # Find the generated .bin file (app partition)
        # For ESP32, we need the .bin file that contains the application
        bin_files = list(build_dir.glob("*.ino.bin"))
        if not bin_files:
            # Try without .ino extension
            bin_files = list(build_dir.glob("*.bin"))
        
        if not bin_files:
            return False, f"❌ No .bin file found in build directory: {build_dir}"

        # Get the main application binary (usually the largest one or with .ino in name)
        bin_file = bin_files[0]
        log(f"✓ Found binary: {bin_file.name} ({bin_file.stat().st_size} bytes)")

        # Copy the .bin file to a permanent location
        permanent_bin = Path(ino_path.parent) / f"{sketch_name}.bin"

        with open(bin_file, 'rb') as src, open(permanent_bin, 'wb') as dst:
            dst.write(src.read())

        log(f"✓ .bin file created: {permanent_bin}")
        log(f"✓ File size: {permanent_bin.stat().st_size} bytes")
        
        # Also check if we have bootloader and partition files
        bootloader_files = list(build_dir.glob("*bootloader*.bin"))
        partition_files = list(build_dir.glob("*partitions*.bin"))
        
        if bootloader_files:
            log(f"✓ Found bootloader: {bootloader_files[0].name}")
        if partition_files:
            log(f"✓ Found partition table: {partition_files[0].name}")
        
        log("=" * 70)

        return True, str(permanent_bin)

    except subprocess.TimeoutExpired:
        log("❌ Compilation timeout!")
        return False, "❌ Compilation timed out after 5 minutes"
    except Exception as e:
        log(f"❌ ERROR: {str(e)}")
        import traceback
        traceback.print_exc(file=sys.stderr)
        log("=" * 70)
        return False, f"❌ Error during compilation: {str(e)}"
    
def compile_and_upload_arduino_cli(ino_file_path, port=_get_default_port(), board_fqbn="esp32:esp32:esp32s3", progress_callback=None, makegpt_version=2.2):
    """
    Compile and upload Arduino sketch using arduino-cli in one step
    Returns: (success, message, progress_log)
    
    Args:
        ino_file_path: Path to the .ino file
        port: Serial port for upload
        board_fqbn: Board fully qualified board name
        progress_callback: Callback function for progress updates
        makegpt_version: MakeGPT library version to use (e.g., 2.2)
    """
    import sys
    import subprocess
    import shutil
    import glob

    def log(msg):
        print(msg, file=sys.stderr, flush=True)
        return msg

    progress_log = []

    log_msg = "=" * 70
    log(log_msg)
    progress_log.append(log_msg)

    log_msg = "COMPILE AND UPLOAD WITH ARDUINO CLI - CALLED!"
    log(log_msg)
    progress_log.append(log_msg)

    log_msg = f"INO File: {ino_file_path}"
    log(log_msg)
    progress_log.append(log_msg)

    log_msg = f"Port: {port}"
    log(log_msg)
    progress_log.append(log_msg)

    log_msg = f"Board: {board_fqbn}"
    log(log_msg)
    progress_log.append(log_msg)

    log_msg = "=" * 70
    log(log_msg)
    progress_log.append(log_msg)

    try:
        ino_path = Path(ino_file_path)
        if not ino_path.exists():
            error_msg = f"❌ .ino file not found: {ino_file_path}"
            log(error_msg)
            return False, error_msg, progress_log

        if progress_callback:
            progress_callback("status", "🔍 Validating sketch...")

        log_msg = f"✓ Found .ino file: {ino_path.name}"
        log(log_msg)
        progress_log.append(log_msg)

        # Arduino CLI compile and upload command
        sketch_dir = ino_path.parent

        # CRITICAL FIX: Remove .cpp and .h files from sketch directory to avoid multiple definition errors
        # Arduino CLI will find these files in the medgpt library instead
        removed_files = []
        for file_ext in ['*.cpp', '*.h']:
            for file_path in sketch_dir.glob(file_ext):
                # Only remove if NOT medgpt_config.h (this file is needed)
                if file_path.name != 'medgpt_config.h':
                    try:
                        # Create backup directory
                        backup_dir = sketch_dir / '.backup'
                        backup_dir.mkdir(exist_ok=True)
                        
                        # Move file to backup instead of deleting
                        backup_path = backup_dir / file_path.name
                        shutil.move(str(file_path), str(backup_path))
                        removed_files.append((file_path.name, backup_path))
                        log_msg = f"📦 Moved {file_path.name} to .backup/ (to avoid multiple definitions)"
                        log(log_msg)
                        progress_log.append(log_msg)
                    except Exception as e:
                        log_msg = f"⚠️ Warning: Could not move {file_path.name}: {e}"
                        log(log_msg)
                        progress_log.append(log_msg)
        
        if removed_files:
            log_msg = f"✓ Cleaned sketch directory (moved {len(removed_files)} files to .backup/)"
            log(log_msg)
            progress_log.append(log_msg)

        # CRITICAL FIX: Temporarily hide other medgpt library versions to force Arduino CLI to use the correct one
        # Arduino CLI picks the library alphabetically when multiple versions exist
        home = Path.home()
        arduino_libs = home / "Arduino" / "libraries"
        target_lib = f"medgpt_v{makegpt_version:.1f}"
        
        # Find all other medgpt versions and temporarily rename them
        hidden_libs = []
        if arduino_libs.exists():
            for lib_dir in arduino_libs.glob("medgpt_v*"):
                if lib_dir.name != target_lib and lib_dir.name != "medgpt":  # Don't rename symlink
                    try:
                        hidden_name = lib_dir.name + ".hidden"
                        hidden_path = arduino_libs / hidden_name
                        lib_dir.rename(hidden_path)
                        hidden_libs.append((hidden_path, lib_dir))
                        log_msg = f"🔒 Temporarily hiding {lib_dir.name} (renamed to {hidden_name})"
                        log(log_msg)
                        progress_log.append(log_msg)
                    except Exception as e:
                        log_msg = f"⚠️ Warning: Could not hide {lib_dir.name}: {e}"
                        log(log_msg)
                        progress_log.append(log_msg)
        
        if hidden_libs:
            log_msg = f"✓ Using medgpt library: {target_lib}"
            log(log_msg)
            progress_log.append(log_msg)

        if progress_callback:
            progress_callback("status", "🔨 Compiling sketch...")

        cmd = [
            _get_arduino_cli(),
            "compile",
            "--upload",
            "--fqbn", board_fqbn,
            "--port", port,
            str(sketch_dir)
        ]

        log_msg = f"📤 Running: {' '.join(cmd)}"
        log(log_msg)
        progress_log.append(log_msg)

        if progress_callback:
            progress_callback("status", "🚀 Compiling and uploading...")

        # Execute command with real-time output
        process = subprocess.Popen(
            cmd,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
            bufsize=1
        )

        # Capture output line by line
        for line in process.stdout:
            line = line.strip()
            if line:
                log(line)
                progress_log.append(line)

                # Send progress updates
                if progress_callback:
                    if "Sketch uses" in line or "Global variables" in line:
                        progress_callback("progress", line)
                    elif "Compiling" in line:
                        progress_callback("status", f"🔨 {line}")
                    elif "Uploading" in line or "Writing" in line:
                        progress_callback("status", f"📤 {line}")
                    elif "error" in line.lower():
                        progress_callback("error", line)

        # Wait for completion
        return_code = process.wait(timeout=180)  # 3 minute timeout

        # Restore hidden libraries
        for hidden_path, original_path in hidden_libs:
            try:
                hidden_path.rename(original_path)
                log_msg = f"🔓 Restored {original_path.name}"
                log(log_msg)
                progress_log.append(log_msg)
            except Exception as e:
                log_msg = f"⚠️ Warning: Could not restore {original_path.name}: {e}"
                log(log_msg)
                progress_log.append(log_msg)

        log_msg = "=" * 70
        log(log_msg)
        progress_log.append(log_msg)

        if return_code == 0:
            success_msg = "✅ Compile and upload successful! Board is now running the new firmware."
            log(success_msg)
            progress_log.append(success_msg)
            if progress_callback:
                progress_callback("success", success_msg)
            return True, success_msg, progress_log
        else:
            error_msg = "❌ Compile or upload failed. Check the log for details."
            log(error_msg)
            progress_log.append(error_msg)
            if progress_callback:
                progress_callback("error", error_msg)
            return False, error_msg, progress_log

    except subprocess.TimeoutExpired:
        # Restore hidden libraries before returning
        for hidden_path, original_path in hidden_libs:
            try:
                hidden_path.rename(original_path)
            except:
                pass
        
        error_msg = "❌ Upload timed out after 3 minutes"
        log(error_msg)
        progress_log.append(error_msg)
        if progress_callback:
            progress_callback("error", error_msg)
        return False, error_msg, progress_log
    except Exception as e:
        # Restore hidden libraries before returning
        for hidden_path, original_path in hidden_libs:
            try:
                hidden_path.rename(original_path)
            except:
                pass
        
        log(f"❌ ERROR: {str(e)}")
        import traceback
        traceback.print_exc(file=sys.stderr)
        error_msg = f"❌ Error: {str(e)}"
        progress_log.append(error_msg)
        if progress_callback:
            progress_callback("error", error_msg)
        return False, error_msg, progress_log

def open_serial_monitor(port=_get_default_port(), baud=115200, stop_event=None):
    """
    Open serial monitor and read data from the port
    Returns: generator yielding serial data lines
    """
    import serial
    import sys
    import time
    
    try:
        # Open serial connection
        ser = serial.Serial(port, baud, timeout=1)
        time.sleep(2)  # Wait for connection to establish
        
        # Clear any existing data
        ser.reset_input_buffer()
        
        yield f"📡 Connected to {port} at {baud} baud\n"
        yield f"{'='*50}\n"
        
        while True:
            # Check if stop event is set
            if stop_event and stop_event.is_set():
                break
                
            # Read data if available
            if ser.in_waiting > 0:
                try:
                    line = ser.readline().decode('utf-8', errors='ignore').strip()
                    if line:
                        yield f"{line}\n"
                except Exception as e:
                    yield f"⚠️ Error reading: {e}\n"
            else:
                time.sleep(0.1)  # Small delay to prevent CPU spinning
                
    except serial.SerialException as e:
        yield f"❌ Serial Error: {e}\n"
        yield f"⚠️ Make sure the port {port} is available and not in use\n"
    except Exception as e:
        yield f"❌ Error: {e}\n"
    finally:
        try:
            if 'ser' in locals() and ser.is_open:
                ser.close()
                yield f"\n📡 Serial connection closed\n"
        except:
            pass

def upload_to_board_direct(bin_file_path, port=_get_default_port(), chip_type="auto", baud=921600, progress_callback=None):
    """
    Upload compiled .bin file directly to ESP32/ESP32-S3 using esptool
    This bypasses the API and uploads directly via serial
    Supports auto-detection of chip type
    """
    import subprocess
    import sys
    import re
    
    def log(msg):
        print(msg, file=sys.stderr, flush=True)
    
    progress_log = []
    
    try:
        # Check if esptool is available (try both esptool and esptool.py)
        esptool_cmd = None
        for cmd_name in ['esptool', 'esptool.py']:
            result = subprocess.run(['which', cmd_name], 
                                  capture_output=True, text=True)
            if result.returncode == 0:
                esptool_cmd = cmd_name
                break
        
        if not esptool_cmd:
            error_msg = "❌ esptool not found. Install with: pip install esptool"
            if progress_callback:
                progress_callback("error", error_msg)
            return False, error_msg, progress_log
        
        log(f"✓ Found {esptool_cmd}")
        if progress_callback:
            progress_callback("status", f"✓ Found {esptool_cmd}")
        
        # Verify bin file exists
        bin_path = Path(bin_file_path)
        if not bin_path.exists():
            error_msg = f"❌ .bin file not found: {bin_file_path}"
            if progress_callback:
                progress_callback("error", error_msg)
            return False, error_msg, progress_log
        
        log(f"✓ Found .bin file: {bin_path.name} ({bin_path.stat().st_size} bytes)")
        if progress_callback:
            progress_callback("status", f"📦 .bin file: {bin_path.name} ({bin_path.stat().st_size} bytes)")
        
        # Check if port exists
        import os
        if not os.path.exists(port):
            error_msg = f"❌ Port not found: {port}. Is the board connected?"
            if progress_callback:
                progress_callback("error", error_msg)
            return False, error_msg, progress_log
        
        log(f"✓ Port available: {port}")
        
        # Auto-detect chip type if set to "auto"
        detected_chip = chip_type
        if chip_type == "auto":
            if progress_callback:
                progress_callback("status", "🔍 Detecting chip type...")
            log("Detecting chip type...")
            
            try:
                detect_cmd = [esptool_cmd, '--port', port, 'chip_id']
                detect_result = subprocess.run(
                    detect_cmd,
                    capture_output=True,
                    text=True,
                    timeout=10
                )
                
                output = detect_result.stdout + detect_result.stderr
                log(f"Chip detection output: {output}")
                
                # Parse chip type from output
                if 'ESP32-S3' in output or 'ESP32S3' in output:
                    detected_chip = 'esp32s3'
                    log("✓ Detected: ESP32-S3")
                elif 'ESP32-S2' in output or 'ESP32S2' in output:
                    detected_chip = 'esp32s2'
                    log("✓ Detected: ESP32-S2")
                elif 'ESP32-C3' in output or 'ESP32C3' in output:
                    detected_chip = 'esp32c3'
                    log("✓ Detected: ESP32-C3")
                elif 'ESP32-C6' in output or 'ESP32C6' in output:
                    detected_chip = 'esp32c6'
                    log("✓ Detected: ESP32-C6")
                elif 'ESP32' in output:
                    detected_chip = 'esp32'
                    log("✓ Detected: ESP32")
                else:
                    log("⚠️ Could not detect chip type, using esp32s3")
                    detected_chip = 'esp32s3'  # Default to S3 since your board is S3
                
                if progress_callback:
                    progress_callback("status", f"✓ Detected chip: {detected_chip.upper()}")
                    
            except Exception as e:
                log(f"⚠️ Chip detection failed: {e}, defaulting to esp32s3")
                detected_chip = 'esp32s3'
                if progress_callback:
                    progress_callback("warning", f"⚠️ Using default: ESP32-S3")
        
        if progress_callback:
            progress_callback("status", f"🔌 Connecting to {port}...")
        
        # Build upload command (note: use 'write-flash' not 'write_flash' for newer esptool)
        cmd = [
            esptool_cmd,
            '--chip', detected_chip,
            '--port', port,
            '--baud', str(baud),
            'write-flash',  # Use hyphen instead of underscore
            '0x00000',  # Full firmware binary offset (includes bootloader + partition table + app)
            str(bin_path)
        ]
        
        log(f"📤 Upload command: {' '.join(cmd)}")
        if progress_callback:
            progress_callback("status", "📤 Starting upload...")
        
        # Execute upload with real-time output
        process = subprocess.Popen(
            cmd,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
            bufsize=1
        )
        
        # Monitor output
        for line in process.stdout:
            line = line.strip()
            if line:
                log(line)
                progress_log.append(line)
                
                # Parse progress from esptool output
                if 'Writing at' in line:
                    if progress_callback:
                        # Extract progress percentage if available
                        match = re.search(r'(\d+)%', line)
                        if match:
                            progress_callback("status", f"📝 Writing: {match.group(1)}%")
                elif 'Connecting' in line:
                    if progress_callback:
                        progress_callback("status", "🔗 Connecting to board...")
                elif 'Hard resetting' in line:
                    if progress_callback:
                        progress_callback("status", "🔄 Resetting board...")
        
        # Wait for completion
        return_code = process.wait(timeout=120)

        if return_code == 0:
            # Give the board time to fully reset and start running firmware
            import time
            log("⏳ Waiting for board to reset...")
            time.sleep(2)  # 2 second delay for board reset

            success_msg = "✅ Upload successful! Board is now running the new firmware."
            log(success_msg)
            if progress_callback:
                progress_callback("complete", success_msg)
            return True, success_msg, progress_log
        else:
            error_msg = "❌ Upload failed. Check connection and try again."
            if progress_callback:
                progress_callback("error", error_msg)
            return False, error_msg, progress_log
        
    except subprocess.TimeoutExpired:
        error_msg = "❌ Upload timed out after 2 minutes"
        log(error_msg)
        if progress_callback:
            progress_callback("error", error_msg)
        return False, error_msg, progress_log
    except Exception as e:
        error_msg = f"❌ Upload error: {str(e)}"
        log(error_msg)
        import traceback
        traceback.print_exc(file=sys.stderr)
        if progress_callback:
            progress_callback("error", error_msg)
        return False, error_msg, progress_log

def upload_to_api(bin_file_path, board="esp32s3", port=_get_default_port(), api_url="http://127.0.0.1:8991/api/upload", progress_callback=None):
    """
    Upload compiled .bin file to the upload API and monitor progress via SSE
    Returns: (success, message, progress_log)
    progress_callback: Optional function to call with progress updates (msg_type, message)
    Note: board parameter accepts: esp32, esp32s2, esp32s3, esp32c3, esp32c6
    """
    import sys
    import requests
    import json
    import time

    def log(msg):
        print(msg, file=sys.stderr, flush=True)

    log("=" * 70)
    log("UPLOAD TO API - CALLED!")
    log(f"BIN File: {bin_file_path}")
    log(f"Board: {board}")
    log(f"Port: {port}")
    log(f"API URL: {api_url}")
    log("=" * 70)

    progress_log = []

    try:
        bin_path = Path(bin_file_path)
        if not bin_path.exists():
            return False, f"❌ .bin file not found: {bin_file_path}", progress_log

        log(f"✓ Found .bin file: {bin_path.name} ({bin_path.stat().st_size} bytes)")
        if progress_callback:
            progress_callback("status", f"📦 Found .bin file: {bin_path.name} ({bin_path.stat().st_size} bytes)")

        # Prepare multipart form data
        with open(bin_path, 'rb') as f:
            files = {'file': (bin_path.name, f, 'application/octet-stream')}
            data = {
                'board': board,
                'port': port
            }

            log(f"Uploading to {api_url}...")
            if progress_callback:
                progress_callback("status", f"🚀 Starting upload to {board} on {port}...")

            response = requests.post(
                api_url,
                files=files,
                data=data,
                timeout=30
            )

        log(f"Response status code: {response.status_code}")
        log(f"Response body: {response.text}")

        if response.status_code != 200:
            error_msg = f"❌ Upload failed with status {response.status_code}: {response.text}"
            if progress_callback:
                progress_callback("error", error_msg)
            return False, error_msg, progress_log

        # Parse response JSON
        response_data = response.json()
        session_id = response_data.get('session_id')

        if not session_id:
            error_msg = f"❌ No session_id in response: {response.text}"
            if progress_callback:
                progress_callback("error", error_msg)
            return False, error_msg, progress_log

        log(f"✓ Upload session started: {session_id}")
        if progress_callback:
            progress_callback("status", f"✅ Upload session started: {session_id}")

        # Connect to SSE endpoint to monitor progress
        # Extract base URL from api_url to use same host:port
        from urllib.parse import urlparse
        parsed_url = urlparse(api_url)
        base_url = f"{parsed_url.scheme}://{parsed_url.netloc}"
        sse_url = f"{base_url}/api/progress/{session_id}"
        log(f"Connecting to SSE: {sse_url}")

        if progress_callback:
            progress_callback("status", "📡 Monitoring upload progress...")

        upload_complete = False
        upload_success = False
        final_message = ""

        try:
            sse_response = requests.get(sse_url, stream=True, timeout=300)

            for line in sse_response.iter_lines():
                if line:
                    line = line.decode('utf-8')
                    if line.startswith('data: '):
                        data_str = line[6:]  # Remove 'data: ' prefix
                        try:
                            event_data = json.loads(data_str)
                            msg_type = event_data.get('type', 'status')
                            message = event_data.get('message', '')

                            log(f"SSE [{msg_type}]: {message}")
                            progress_log.append(f"[{msg_type}] {message}")

                            if progress_callback:
                                progress_callback(msg_type, message)

                            # Check for completion
                            if msg_type == 'complete':
                                upload_complete = True
                                upload_success = True
                                final_message = message
                                break
                            elif msg_type == 'error':
                                upload_complete = True
                                upload_success = False
                                final_message = message
                                break

                        except json.JSONDecodeError:
                            log(f"Could not parse SSE data: {data_str}")

        except requests.exceptions.Timeout:
            error_msg = "⏱️ Upload monitoring timed out (5 minutes)"
            log(error_msg)
            if progress_callback:
                progress_callback("error", error_msg)
            return False, error_msg, progress_log

        except Exception as sse_error:
            log(f"SSE Error: {str(sse_error)}")
            # Don't fail if SSE fails, upload might still be working
            if progress_callback:
                progress_callback("warning", f"⚠️ Progress monitoring error: {str(sse_error)}")

        log("=" * 70)

        if upload_complete and upload_success:
            success_msg = f"✅ {final_message}"
            if progress_callback:
                progress_callback("complete", success_msg)
            return True, success_msg, progress_log
        elif upload_complete and not upload_success:
            if progress_callback:
                progress_callback("error", final_message)
            return False, final_message, progress_log
        else:
            # Upload started but we lost connection to progress
            # Check if the last messages indicate success (ESP32 reset closes connection after success)
            log("Checking if upload completed despite connection loss...")

            # Look for success indicators in the progress log
            success_indicators = [
                "Hard resetting via RTS pin",
                "Hash of data verified",
                "Wrote",
                "Command finished with return code: 0"
            ]

            has_success_indicator = any(
                any(indicator in msg for indicator in success_indicators)
                for msg in progress_log[-10:]  # Check last 10 messages
            )

            if has_success_indicator:
                # Wait a moment for board to reset
                time.sleep(2)
                success_msg = "✅ Upload completed successfully! (Board reset detected)"
                log(success_msg)
                if progress_callback:
                    progress_callback("complete", success_msg)
                return True, success_msg, progress_log
            else:
                error_msg = f"❌ Upload status unknown - connection lost. Session: {session_id}"
                log(error_msg)
                if progress_callback:
                    progress_callback("error", error_msg)
                return False, error_msg, progress_log

    except requests.exceptions.RequestException as e:
        log(f"❌ HTTP ERROR: {str(e)}")
        error_msg = f"❌ HTTP request failed: {str(e)}"
        if progress_callback:
            progress_callback("error", error_msg)
        return False, error_msg, progress_log
    except Exception as e:
        log(f"❌ ERROR: {str(e)}")
        import traceback
        traceback.print_exc(file=sys.stderr)
        log("=" * 70)
        error_msg = f"❌ Error during upload: {str(e)}"
        if progress_callback:
            progress_callback("error", error_msg)
        return False, error_msg, progress_log

def update_makegpt_header(component_name, component_type, version, library_dir=None):
    """
    Update makegpt.h to include the new component
    Adds #ifdef and #include directive in the appropriate section
    Returns: (success, message)
    """
    import sys

    def log(msg):
        print(msg, file=sys.stderr, flush=True)

    log("=" * 70)
    log("UPDATE MAKEGPT.H - CALLED!")
    log(f"Component: {component_name}")
    log(f"Type: {component_type}")
    log(f"Version: {version}")
    log("=" * 70)

    try:
        # Build path to medgpt.h (all files are directly in src/)
        if library_dir:
            makegpt_h_path = Path(library_dir) / "medgpt.h"
        else:
            home = Path.home()
            makegpt_h_path = home / "Arduino" / "libraries" / f"medgpt_v{version:.1f}" / "src" / "medgpt.h"

        log(f"medgpt.h path: {makegpt_h_path}")

        if not makegpt_h_path.exists():
            # Try to auto-copy medgpt.h from the project's medgpt_v1.1/src source
            log(f"✗ medgpt.h not found at: {makegpt_h_path} — attempting auto-copy from project source...")
            import shutil as _shutil
            script_dir = Path(__file__).resolve().parent
            source_medgpt_h = script_dir / "medgpt_v1.1" / "src" / "medgpt.h"
            if source_medgpt_h.exists():
                makegpt_h_path.parent.mkdir(parents=True, exist_ok=True)
                _shutil.copy2(str(source_medgpt_h), str(makegpt_h_path))
                log(f"✓ Auto-copied medgpt.h from {source_medgpt_h}")
            else:
                log(f"✗ Source medgpt.h also not found at: {source_medgpt_h}")
                return False, f"❌ medgpt.h not found — please run Bootstrap first"

        # Read current content
        with open(makegpt_h_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        # Create define name (uppercase, non-alphanum → underscore, collapse runs)
        import re as _re
        safe_name = _re.sub(r'_+', '_', _re.sub(r'[^A-Z0-9]', '_', component_name.upper())).strip('_')
        define_name = f"MEDGPT_{safe_name}"
        
        # Check if already exists
        if define_name in content:
            log(f"✓ Component already exists in medgpt.h")
            return True, "✓ Component already in medgpt.h"
        
        # Create include statement (strip all non-alphanumeric so no spaces or & in filename)
        safe_include_name = _re.sub(r'[^A-Za-z0-9]', '', component_name)
        include_path = f"{safe_include_name}.h"
        
        # Find section to insert based on component type
        # Try both marker styles (old style and current medgpt.h style)
        section_markers = {
            "actuator":      ["// ===== Actuators =====",      "// ========== Actuators (Conditional)"],
            "sensor":        ["// ===== Sensors =====",        "// ========== Sensors (Conditional)"],
            "communication": ["// ===== Communication =====",  "// ========== Communication (Conditional)"],
            "controller":    ["// ===== Controllers =====",    "// ========== Controllers (Conditional)"],
            "display":       ["// ===== Actuators =====",      "// ========== Actuators (Conditional)"],
            "other":         ["// ===== Actuators =====",      "// ========== Actuators (Conditional)"],
        }

        markers_to_try = section_markers.get(component_type.lower(), ["// ===== Actuators =====", "// ========== Actuators (Conditional)"])

        section_start = -1
        section_marker = None
        for marker in markers_to_try:
            section_start = content.find(marker)
            if section_start != -1:
                section_marker = marker
                break

        if section_start != -1:
            # Section found, insert in the section
            log(f"✓ Found section: {section_marker}")

            # Find the end of the full section header line (past any trailing ===)
            line_end = content.find('\n', section_start + len(section_marker))
            if line_end == -1:
                line_end = len(content)
            else:
                line_end += 1  # move past the \n

            # Find the next section starting from after the header line
            next_section = -1
            for ns_marker in ["\n// =====", "\n// =========="]:
                pos = content.find(ns_marker, line_end)
                if pos != -1:
                    if next_section == -1 or pos < next_section:
                        next_section = pos
            if next_section == -1:
                next_section = len(content)

            # Get the section body (between header line and next section)
            section_content = content[line_end:next_section]

            # Find all #ifdef blocks in this section to insert after the last one
            import re

            # Pattern to match complete #ifdef blocks
            ifdef_pattern = r'#ifdef\s+MEDGPT_\w+\s*\n.*?\n#endif'
            matches = list(re.finditer(ifdef_pattern, section_content, re.DOTALL))

            if not matches:
                # No existing components — insert right after the header line
                insertion_point = line_end
                new_block = f"""
#ifdef {define_name}
  #include "{include_path}"
#endif
"""
            else:
                # Insert after the last #ifdef block
                last_match = matches[-1]
                # Get the position right after the last #endif in the section
                last_block_end = last_match.end()

                # Skip any trailing whitespace after the #endif but stay on same/next line
                while last_block_end < len(section_content) and section_content[last_block_end] in ' \t':
                    last_block_end += 1

                # If there's a newline, move past it
                if last_block_end < len(section_content) and section_content[last_block_end] == '\n':
                    last_block_end += 1

                insertion_point = line_end + last_block_end
                new_block = f"""
#ifdef {define_name}
  #include "{include_path}"
#endif
"""

            # Insert the new block
            log(f"✓ Inserting at position {insertion_point} in section")
            log(f"✓ Found {len(matches)} existing component(s) in section")
            content = content[:insertion_point] + new_block + content[insertion_point:]
        else:
            # Section markers not found — append at end of file
            log(f"⚠ Section not found, appending at end of file")
            log(f"→ Adding component include at end of medgpt.h")

            new_block = f"""
#ifdef {define_name}
  #include "{include_path}"
#endif
"""
            content = content.rstrip() + "\n" + new_block
        
        # Write updated content
        with open(makegpt_h_path, 'w', encoding='utf-8') as f:
            f.write(content)
        
        log(f"✓ Successfully updated medgpt.h")
        log(f"  Added #ifdef {define_name}")
        log(f"  Added #include: {include_path}")
        log("=" * 70)

        return True, f"✓ Updated medgpt.h with {component_name}"

    except Exception as e:
        log(f"❌ ERROR: {str(e)}")
        import traceback
        traceback.print_exc(file=sys.stderr)
        log("=" * 70)
        return False, f"❌ Error updating medgpt.h: {str(e)}"

def extract_methods_from_cpp(cpp_path):
    """
    Extract public method names from .cpp file
    Excludes: init, update, reset, constructor, destructor
    Returns: list of method names
    """
    import sys
    import re
    
    def log(msg):
        print(msg, file=sys.stderr, flush=True)
    
    try:
        if not Path(cpp_path).exists():
            log(f"✗ CPP file not found: {cpp_path}")
            return []
        
        with open(cpp_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        # Find all function definitions in the format: ReturnType ClassName::methodName(
        # Pattern: return_type ClassName::functionName(
        pattern = r'(?:void|int|float|double|bool|uint8_t|uint16_t|uint32_t|String|char\*?|long)\s+(\w+)::(\w+)\s*\('
        
        matches = re.findall(pattern, content)
        
        # Extract method names (second group in match)
        methods = []
        excluded_methods = {'init', 'update', 'reset', 'begin', 'end'}
        
        for class_name, method_name in matches:
            # Skip excluded methods and constructors/destructors
            if method_name not in excluded_methods and method_name != class_name:
                if method_name not in methods:  # Avoid duplicates
                    methods.append(method_name)
        
        log(f"✓ Extracted {len(methods)} methods from CPP: {methods}")
        return methods
        
    except Exception as e:
        log(f"✗ Error extracting methods from CPP: {e}")
        return []

def update_component_description_json(component_name, component_type, toml_content, cpp_path=""):
    """
    Update component_description.json with new component entry
    Extracts methods from .cpp file instead of TOML
    Returns: (success, message)
    """
    import sys
    import json
    
    def log(msg):
        print(msg, file=sys.stderr, flush=True)
    
    log("=" * 70)
    log("UPDATE COMPONENT_DESCRIPTION.JSON - CALLED!")
    log(f"Component: {component_name}")
    log(f"Type: {component_type}")
    log(f"CPP Path: {cpp_path}")
    log("=" * 70)
    
    try:
        # Path to component_description.json
        json_path = Path.home() / "Documents" / "makegpt-object-generator" / "component_description.json"
        
        log(f"JSON path: {json_path}")
        
        if not json_path.exists():
            log(f"✗ component_description.json not found at: {json_path}")
            return False, f"❌ component_description.json not found"
        
        # Read current JSON
        with open(json_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        # Parse TOML to extract description if available
        component_data = toml.loads(toml_content)
        
        # Extract methods from .cpp file instead of TOML
        methods = []
        if cpp_path and Path(cpp_path).exists():
            methods = extract_methods_from_cpp(cpp_path)
        else:
            log(f"⚠ CPP file not provided or not found, methods will be empty")
        
        # Create basename (lowercase)
        basename = component_name.lower()
        
        # Get description from TOML or create default
        description = component_data.get("component", {}).get("description", f"{component_name} component")
        
        # Map type to category
        type_category_map = {
            "sensor": "sensors",
            "actuator": "actuators",
            "display": "actuators",
            "communication": "communication",
            "controller": "controllers",
            "other": "misc"
        }
        
        category = type_category_map.get(component_type.lower(), "misc")
        
        # Check if component already exists
        existing_component = None
        for comp in data.get("components", []):
            if comp.get("name") == component_name:
                existing_component = comp
                break
        
        if existing_component:
            log(f"✓ Component already exists in JSON, updating...")
            existing_component["methods"] = methods
            existing_component["description"] = description
            existing_component["category"] = category
            existing_component["basename"] = basename
            log(f"  Updated with {len(methods)} methods")
        else:
            # Create new component entry
            new_component = {
                "name": component_name,
                "category": category,
                "basename": basename,
                "description": description,
                "methods": methods
            }
            
            # Add to components array
            if "components" not in data:
                data["components"] = []
            
            data["components"].append(new_component)
            log(f"✓ Added new component to JSON with {len(methods)} methods")
        
        # Write updated JSON
        with open(json_path, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2)
        
        log(f"✓ Successfully updated component_description.json")
        log(f"  Name: {component_name}")
        log(f"  Category: {category}")
        log(f"  Methods: {methods}")
        log("=" * 70)
        
        return True, f"✓ Updated component_description.json"
        
    except Exception as e:
        log(f"❌ ERROR: {str(e)}")
        import traceback
        traceback.print_exc(file=sys.stderr)
        log("=" * 70)
        return False, f"❌ Error updating JSON: {str(e)}"

def copy_to_makegpt_library(component_name, component_type, header_path, cpp_path, version, toml_content="", library_path=None):
    """
    Copy generated .h and .cpp files to Arduino MakeGPT library
    ~/Arduino/libraries/medgpt_v{version}/src/ (or library_path if provided)
    Also updates medgpt.h and component_description.json
    Returns: (success, message, component_type)
    """
    import shutil
    import sys

    def log(msg):
        print(msg, file=sys.stderr, flush=True)

    log("=" * 70)
    log("COPY TO MAKEGPT LIBRARY - CALLED!")
    log(f"Component: {component_name}")
    log(f"Type: {component_type}")
    log(f"Version: {version}")
    log("=" * 70)

    try:
        # Validate source files exist
        if not Path(header_path).exists():
            log(f"✗ Source header file not found: {header_path}")
            return False, f"❌ Source header file not found: {header_path}", ""

        if not Path(cpp_path).exists():
            log(f"✗ Source cpp file not found: {cpp_path}")
            return False, f"❌ Source cpp file not found: {cpp_path}", ""

        log(f"✓ Source files validated")
        log(f"  Header: {header_path}")
        log(f"  CPP: {cpp_path}")

        # All files go directly to src/ folder (no subdirectories)
        log(f"Component type: {component_type}")

        # Build target directory path
        if library_path:
            library_dir = Path(library_path)
        else:
            home = Path.home()
            library_dir = home / "Arduino" / "libraries" / f"medgpt_v{version:.1f}" / "src"
        log(f"Target directory: {library_dir}")
        log(f"Full path: {library_dir.absolute()}")

        # Create directory structure if it doesn't exist
        library_dir.mkdir(parents=True, exist_ok=True)
        log(f"Directory created/verified: {library_dir.exists()}")

        # Copy header file
        target_header = library_dir / Path(header_path).name
        log(f"Copying header to: {target_header}")
        shutil.copy2(header_path, target_header)
        log(f"✓ Copied header")

        # Copy cpp file
        target_cpp = library_dir / Path(cpp_path).name
        log(f"Copying cpp to: {target_cpp}")
        shutil.copy2(cpp_path, target_cpp)
        log(f"✓ Copied cpp")

        # Verify copies
        if not target_header.exists():
            log(f"✗ ERROR - Header file not found after copy: {target_header}")
            log("=" * 70)
            return False, f"❌ Header file not copied to {target_header}", ""

        if not target_cpp.exists():
            log(f"✗ ERROR - CPP file not found after copy: {target_cpp}")
            log("=" * 70)
            return False, f"❌ CPP file not copied to {target_cpp}", ""

        header_size = target_header.stat().st_size
        cpp_size = target_cpp.stat().st_size
        log(f"✓ FILES COPIED SUCCESSFULLY!")
        log(f"  Header: {header_size} bytes at {target_header}")
        log(f"  CPP: {cpp_size} bytes at {target_cpp}")

        # Update medgpt.h
        log("Updating medgpt.h...")
        header_success, header_msg = update_makegpt_header(component_name, component_type, version, library_dir=library_dir)
        if header_success:
            log(f"✓ medgpt.h updated: {header_msg}")
        else:
            log(f"✗ medgpt.h update FAILED: {header_msg}")
            log("=" * 70)
            return False, f"❌ Files copied but failed to update medgpt.h: {header_msg}", ""

        # Update component_description.json
        json_success = True
        json_msg = "Not updated (no TOML content)"
        if toml_content:
            log("Updating component_description.json...")
            json_success, json_msg = update_component_description_json(
                component_name,
                component_type,
                toml_content,
                str(target_cpp)  # Pass the cpp file path
            )
            if json_success:
                log(f"✓ component_description.json updated: {json_msg}")
            else:
                log(f"✗ component_description.json update failed: {json_msg}")

        log("=" * 70)
        log("ALL OPERATIONS COMPLETED SUCCESSFULLY!")
        log("=" * 70)

        # Build comprehensive message
        messages = [
            f"✓ Copied to {library_dir}",
            f"  - {component_name}.h ({header_size} bytes)",
            f"  - {component_name}.cpp ({cpp_size} bytes)",
            "✓ Updated medgpt.h",
        ]
        if toml_content and json_success:
            messages.append("✓ Updated component_description.json")

        return True, "\n".join(messages), ""

    except Exception as e:
        log(f"❌ ERROR: {str(e)}")
        import traceback
        traceback.print_exc(file=sys.stderr)
        log("=" * 70)
        return False, f"❌ Error: {str(e)}", ""


def bootstrap_medgpt_library(version):
    """
    Copy the entire medgpt_v1.1 framework (base classes + library.properties)
    to ~/Arduino/libraries/medgpt_v{version}/ so a new project is ready to use.

    Call this once per new project version before generating components.
    Returns: (success, message, list_of_copied_files)
    """
    import shutil
    import sys

    def log(msg):
        print(msg, file=sys.stderr, flush=True)

    log("=" * 70)
    log("BOOTSTRAP MEDGPT LIBRARY - CALLED!")
    log(f"Version: {version}")
    log("=" * 70)

    script_dir = Path(__file__).resolve().parent
    source_src = script_dir / "medgpt_v1.1" / "src"
    source_props = script_dir / "medgpt_v1.1" / "library.properties"

    if not source_src.exists():
        msg = f"❌ Source library not found at: {source_src}"
        log(msg)
        return False, msg, []

    home = Path.home()
    dest_lib = home / "Arduino" / "libraries" / f"medgpt_v{version:.1f}"
    dest_src = dest_lib / "src"

    log(f"Source : {source_src}")
    log(f"Dest   : {dest_src}")

    try:
        dest_src.mkdir(parents=True, exist_ok=True)
        copied = []

        for src_file in source_src.iterdir():
            if src_file.is_file():
                dest_file = dest_src / src_file.name
                shutil.copy2(src_file, dest_file)
                copied.append(src_file.name)
                log(f"  ✓ {src_file.name}")

        if source_props.exists():
            props_text = source_props.read_text()
            props_text = re.sub(
                r"^version=.*$",
                f"version={version:.1f}.0",
                props_text,
                flags=re.MULTILINE
            )
            (dest_lib / "library.properties").write_text(props_text)
            copied.append("library.properties")
            log(f"  ✓ library.properties (version={version:.1f}.0)")

        log(f"✓ Bootstrapped {len(copied)} files to {dest_src}")
        log("=" * 70)
        return True, f"✓ Framework installed to `{dest_src}`", copied

    except Exception as e:
        log(f"❌ ERROR: {str(e)}")
        import traceback
        traceback.print_exc(file=sys.stderr)
        log("=" * 70)
        return False, f"❌ Error: {str(e)}", []


def make_library_live(version):
    """
    Create symbolic link from ~/Arduino/libraries/medgpt to medgpt_v{version}
    Returns: (success, message)
    """
    import sys

    def log(msg):
        print(msg, file=sys.stderr, flush=True)

    log("=" * 70)
    log("MAKE LIBRARY LIVE - CALLED!")
    log(f"Target Version: {version}")
    log("=" * 70)

    try:
        home = Path.home()
        symlink_path = home / "Arduino" / "libraries" / "medgpt"
        target_path = home / "Arduino" / "libraries" / f"medgpt_v{version:.1f}"

        log(f"Symlink path: {symlink_path}")
        log(f"Target path: {target_path}")

        # Check if target directory exists
        if not target_path.exists():
            log(f"✗ Target directory does not exist: {target_path}")
            return False, f"❌ Directory medgpt_v{version:.1f} does not exist. Generate components first."

        # Remove existing symlink or directory if it exists
        if symlink_path.exists() or symlink_path.is_symlink():
            if symlink_path.is_symlink():
                log(f"Removing existing symlink: {symlink_path}")
                symlink_path.unlink()
            else:
                log(f"Warning: {symlink_path} exists but is not a symlink")
                return False, f"❌ {symlink_path} exists but is not a symlink. Please remove it manually."

        # Create symbolic link
        symlink_path.symlink_to(target_path)
        log(f"✓ Symbolic link created: {symlink_path} → {target_path}")

        # Verify
        if symlink_path.is_symlink() and symlink_path.resolve() == target_path.resolve():
            log(f"✓ SUCCESS! Link verified.")
            log("=" * 70)
            return True, f"✓ medgpt now points to v{version:.1f}"
        else:
            log("✗ Link verification failed")
            log("=" * 70)
            return False, "❌ Link creation failed verification"

    except Exception as e:
        log(f"❌ ERROR: {str(e)}")
        import traceback
        traceback.print_exc(file=sys.stderr)
        log("=" * 70)
        return False, f"❌ Error: {str(e)}"

def extract_component_from_datasheet(uploaded_file):
    """
    Extract component information from uploaded datasheet using Claude API
    Returns: (success, component_data_or_error_message)
    """
    import sys
    import base64
    
    def log(msg):
        print(msg, file=sys.stderr, flush=True)
    
    try:
        api_key = get_api_key()
        if not api_key:
            return False, "❌ ANTHROPIC_API_KEY not found in environment"
        
        client = anthropic.Anthropic(api_key=api_key)
        
        # Read file and convert to base64
        file_bytes = uploaded_file.read()
        file_type = uploaded_file.type
        
        log(f"Processing file: {uploaded_file.name} ({file_type}, {len(file_bytes)} bytes)")
        
        # Determine media type for Claude
        media_type_map = {
            "application/pdf": "application/pdf",
            "image/png": "image/png",
            "image/jpeg": "image/jpeg",
            "image/jpg": "image/jpeg",
            "image/webp": "image/webp"
        }
        
        media_type = media_type_map.get(file_type)
        if not media_type:
            return False, f"❌ Unsupported file type: {file_type}. Please upload PDF or image files."
        
        # Encode to base64
        base64_data = base64.b64encode(file_bytes).decode('utf-8')
        
        # Create prompt for Claude
        prompt = """You are an expert at reading electronic component datasheets and extracting technical information.

Analyze this datasheet and extract the following information to create an Arduino component configuration:

**Extract:**
1. **Component Name** - The model/part number (e.g., DHT22, BMP280, HC-SR04)
2. **Component Type** - Classify as: sensor, actuator, display, communication, or other
3. **Libraries** - Any Arduino libraries mentioned or commonly used with this component
4. **Pin Configuration** - All pins with their types (digital, analog, i2c, spi, pwm, power, ground)
5. **Initialization** - Constructor pattern and setup code
6. **Functions/Methods** - Main functions to read/write/control the component
7. **Additional Info** - Timing requirements, error handling, communication parameters

**Output Format:**
Return ONLY a valid JSON object with this structure (no markdown, no explanations):

{
  "component": {
    "name": "ComponentName",
    "type": "sensor/actuator/display/communication/other"
  },
  "dependencies": {
    "libraries": ["Library1", "Library2"],
    "includes": ["Header1.h", "Header2.h"]
  },
  "pins": {
    "pin_name": {"type": "digital/analog/i2c/etc", "default": "2 or SDA or value"}
  },
  "initialization": {
    "constructor": "Constructor code pattern",
    "setup": "Setup code"
  },
  "functions": {
    "function_name": {
      "call": "function call pattern",
      "return_type": "void/int/float/bool/string",
      "parameters": []
    }
  },
  "timing": {
    "min_read_interval_ms": 1000
  },
  "communication": {
    "protocol": "I2C/SPI/UART/etc",
    "baudrate": 9600,
    "address": "0x76"
  }
}

**Important:**
- Use standard Arduino library names if available
- For pins, use placeholders like {pin_name} in constructor/setup code
- Include all major read/write functions
- Add timing constraints if mentioned
- Return valid JSON only, no extra text"""

        log("Calling Claude API to extract datasheet information...")
        
        # Prepare content based on file type
        if media_type == "application/pdf":
            content = [
                {
                    "type": "document",
                    "source": {
                        "type": "base64",
                        "media_type": media_type,
                        "data": base64_data
                    }
                },
                {
                    "type": "text",
                    "text": prompt
                }
            ]
        else:  # Image
            content = [
                {
                    "type": "image",
                    "source": {
                        "type": "base64",
                        "media_type": media_type,
                        "data": base64_data
                    }
                },
                {
                    "type": "text",
                    "text": prompt
                }
            ]
        
        # Call Claude API
        message = client.messages.create(
            model="claude-sonnet-4-5-20250929",
            max_tokens=4000,
            messages=[
                {"role": "user", "content": content}
            ]
        )
        
        response_text = message.content[0].text.strip()
        log(f"✓ Claude API response received ({len(response_text)} chars)")
        
        # Clean up response - remove markdown code blocks if present
        if response_text.startswith("```"):
            lines = response_text.split('\n')
            # Remove first line (```json or ```)
            lines = lines[1:]
            # Remove last line if it's ```
            if lines and lines[-1].strip() == "```":
                lines = lines[:-1]
            response_text = '\n'.join(lines)
        
        # Parse JSON
        import json
        try:
            component_data = json.loads(response_text)
            log("✓ Successfully parsed component data from datasheet")
            
            # Validate required fields
            if "component" not in component_data or "name" not in component_data["component"]:
                return False, "❌ Failed to extract component name from datasheet"
            
            return True, component_data
            
        except json.JSONDecodeError as e:
            log(f"✗ JSON parsing failed: {e}")
            log(f"Response preview: {response_text[:500]}...")
            return False, f"❌ Failed to parse extracted data: {e}"
            
    except Exception as e:
        log(f"❌ ERROR: {str(e)}")
        import traceback
        traceback.print_exc(file=sys.stderr)
        return False, f"❌ Error: {str(e)}"

def convert_text_to_toml_with_claude(text_description):
    """
    Use Claude API to convert plain text description to TOML format
    Returns: (success, toml_string_or_error_message)
    """
    import sys
    
    def log(msg):
        print(msg, file=sys.stderr, flush=True)
    
    try:
        api_key = get_api_key()
        if not api_key:
            return False, "❌ ANTHROPIC_API_KEY not found in environment"
        
        client = anthropic.Anthropic(api_key=api_key)
        
        prompt = f"""Convert the following text description into valid TOML configuration format.

Text Description:
{text_description}

Instructions:
1. Identify key information and organize it into logical TOML sections
2. Common sections: [timing], [communication], [error_handling], [config], etc.
3. Use appropriate data types (numbers without quotes, strings with quotes)
4. Create meaningful key names (use underscores, no spaces)
5. Add comments with # if helpful
6. Return ONLY the TOML output, no explanations

Output valid TOML configuration:"""

        log("Calling Claude API to convert text to TOML...")
        
        message = client.messages.create(
            model="claude-sonnet-4-5-20250929",
            max_tokens=2000,
            messages=[
                {"role": "user", "content": prompt}
            ]
        )
        
        response_text = message.content[0].text.strip()
        
        # Remove markdown code blocks if present
        if response_text.startswith("```"):
            lines = response_text.split('\n')
            # Remove first line (```toml or ```)
            lines = lines[1:]
            # Remove last line if it's ```
            if lines and lines[-1].strip() == "```":
                lines = lines[:-1]
            response_text = '\n'.join(lines)
        
        # Validate it's valid TOML
        try:
            toml.loads(response_text)
            log("✓ Converted text to valid TOML")
            return True, response_text
        except Exception as e:
            log(f"✗ Generated TOML is invalid: {e}")
            return False, f"Generated TOML is invalid: {e}"
            
    except Exception as e:
        log(f"❌ ERROR: {str(e)}")
        return False, f"Error: {str(e)}"

def create_custom_component():
    """Create a custom component using form inputs or datasheet upload"""
    st.subheader("Create Custom Component")
    
    # Add method selection tabs
    method_tab1, method_tab2 = st.tabs(["📄 Upload Datasheet (AI Extract)", "✍️ Manual Entry"])
    
    with method_tab1:
        st.markdown("### 📄 AI-Powered Datasheet Extraction")
        st.info("Upload a component datasheet (PDF or image) and let AI extract all the information automatically!")
        
        uploaded_file = st.file_uploader(
            "Upload Component Datasheet",
            type=['pdf', 'png', 'jpg', 'jpeg', 'webp'],
            help="Upload a PDF or image of the component datasheet",
            key="datasheet_upload"
        )
        
        if uploaded_file:
            st.success(f"✅ File uploaded: {uploaded_file.name} ({uploaded_file.size} bytes)")
            
            col_extract, col_clear = st.columns([3, 1])
            
            with col_extract:
                extract_button = st.button(
                    "🤖 Extract Component Info with AI",
                    key="extract_datasheet",
                    use_container_width=True,
                    type="primary"
                )
            
            with col_clear:
                if st.button("🗑️ Clear", key="clear_datasheet"):
                    if 'extracted_component' in st.session_state:
                        del st.session_state['extracted_component']
                    st.rerun()
            
            if extract_button:
                with st.spinner("🤖 Analyzing datasheet with AI... This may take 10-30 seconds..."):
                    success, result = extract_component_from_datasheet(uploaded_file)
                    
                    if success:
                        st.success("✅ Component information extracted successfully!")
                        st.session_state['extracted_component'] = result
                        
                        # Show extracted data
                        st.subheader("Extracted Component Data")
                        
                        col_info, col_json = st.columns(2)
                        
                        with col_info:
                            st.metric("Component Name", result['component']['name'])
                            st.metric("Type", result['component']['type'].title())
                            if result.get('dependencies', {}).get('libraries'):
                                st.info(f"**Libraries:** {', '.join(result['dependencies']['libraries'])}")
                            if result.get('pins'):
                                st.info(f"**Pins:** {len(result['pins'])} detected")
                            if result.get('functions'):
                                st.info(f"**Functions:** {len(result['functions'])} detected")
                        
                        with col_json:
                            st.json(result)
                        
                        # Generate TOML
                        st.subheader("Generated TOML Configuration")
                        toml_output = generate_toml(result)
                        st.code(toml_output, language="toml")
                        
                        # Store toml in session state
                        st.session_state['extracted_toml'] = toml_output
                        
                        # Action buttons
                        col_a, col_b, col_c = st.columns(3)
                        
                        with col_a:
                            st.download_button(
                                label="📥 Download TOML",
                                data=toml_output,
                                file_name=f"{result['component']['name'].lower()}.toml",
                                mime="text/plain",
                                use_container_width=True,
                                key="download_extracted_toml"
                            )
                        
                        with col_b:
                            if st.button("💾 Save to Workspace", key="save_extracted", use_container_width=True):
                                try:
                                    saved_path, status = save_toml_to_workspace(
                                        result['component']['name'],
                                        toml_output
                                    )
                                    st.success(f"✅ Saved successfully!")
                                    st.info(f"📂 `{saved_path}`")
                                    st.rerun()
                                except Exception as e:
                                    st.error(f"❌ Error: {e}")
                        
                        with col_c:
                            if st.button("⚡ Generate Code", key="generate_extracted", use_container_width=True):
                                with st.spinner("🔄 Generating .h and .cpp files..."):
                                    header_path, cpp_path, status = generate_code_objects_with_claude(
                                        result['component']['name'],
                                        toml_output
                                    )

                                    if header_path and cpp_path:
                                        st.success("✅ Code files generated!")
                                        st.info(f"📂 {Path(header_path).parent}")

                                        # Store in session state
                                        st.session_state['extracted_code_files'] = {
                                            'header_path': header_path,
                                            'cpp_path': cpp_path,
                                            'component_name': result['component']['name'],
                                            'component_type': result['component']['type']
                                        }

                                        # Auto-copy to library path if configured
                                        lib_path = st.session_state.get('library_path', '').strip()
                                        if lib_path:
                                            with st.spinner(f"📦 Auto-copying to library..."):
                                                auto_ok, auto_msg, _ = copy_to_makegpt_library(
                                                    result['component']['name'],
                                                    result['component']['type'],
                                                    header_path,
                                                    cpp_path,
                                                    st.session_state.makegpt_version,
                                                    toml_output,
                                                    library_path=lib_path
                                                )
                                            if auto_ok:
                                                st.success(f"✅ Auto-copied to `{lib_path}`")
                                            else:
                                                st.warning(f"⚠ Auto-copy failed: {auto_msg}")
                                    else:
                                        st.error(f"❌ Failed: {status}")
                        
                        # Show generated code files if available
                        if 'extracted_code_files' in st.session_state:
                            files = st.session_state['extracted_code_files']
                            st.markdown("---")
                            st.subheader("Generated Code Files")
                            
                            col_h, col_c = st.columns(2)
                            
                            with col_h:
                                st.caption("📄 Header File")
                                if Path(files['header_path']).exists():
                                    with open(files['header_path'], 'r', encoding='utf-8') as f:
                                        st.code(f.read(), language="cpp")
                            
                            with col_c:
                                st.caption("📄 Implementation File")
                                if Path(files['cpp_path']).exists():
                                    with open(files['cpp_path'], 'r', encoding='utf-8') as f:
                                        st.code(f.read(), language="cpp")
                            
                            # Copy to library button
                            if st.button("📦 Copy to MedGPT Library", key="copy_extracted_lib", use_container_width=True, type="secondary"):
                                toml_content = st.session_state.get('extracted_toml', '')
                                success, message, subdir = copy_to_makegpt_library(
                                    files['component_name'],
                                    files['component_type'],
                                    files['header_path'],
                                    files['cpp_path'],
                                    st.session_state.makegpt_version,
                                    toml_content
                                )
                                if success:
                                    st.success("✅ Copied to medgpt library!")
                                    st.info(message)
                                else:
                                    st.error(f"❌ {message}")
                    else:
                        st.error(f"❌ Extraction failed: {result}")
                        st.warning("Please try with a clearer datasheet or use manual entry")
        
        else:
            st.info("👆 Upload a datasheet to get started")
            st.markdown("""
            **Supported formats:**
            - PDF documents
            - Images (PNG, JPG, JPEG, WebP)
            
            **What the AI will extract:**
            - Component name and type
            - Pin configurations
            - Required libraries
            - Initialization code
            - Available functions
            - Timing and communication parameters
            """)
    
    with method_tab2:
        st.markdown("### ✍️ Manual Component Entry")

        # Add option to choose between manual entry or selecting existing TOML
        entry_mode = st.radio(
            "Choose input method:",
            ["📝 Fill Form Details", "📂 Select Existing TOML"],
            horizontal=True,
            key="entry_mode_radio"
        )

        st.markdown("---")

        # If user selects existing TOML
        if entry_mode == "📂 Select Existing TOML":
            st.markdown("### 📂 Select TOML from Hints Directory")
            st.info("Choose a TOML file from the hints directory to generate .h and .cpp files")

            # Get list of TOML files from hints directory
            hints_dir = Path(__file__).parent / "hints"
            if hints_dir.exists():
                toml_files = sorted([f.name for f in hints_dir.glob("*.toml")])

                if toml_files:
                    selected_toml = st.selectbox(
                        "Select TOML File:",
                        options=toml_files,
                        key="toml_selector"
                    )

                    if selected_toml:
                        toml_path = hints_dir / selected_toml

                        # Read and display the selected TOML
                        with open(toml_path, 'r', encoding='utf-8') as f:
                            toml_content = f.read()

                        st.subheader("Selected TOML Configuration")
                        st.code(toml_content, language="toml")

                        # Parse TOML to get component name
                        try:
                            toml_data = toml.loads(toml_content)
                            component_name = toml_data.get('component', {}).get('name', selected_toml.replace('.toml', ''))

                            # Display component info
                            col_info1, col_info2 = st.columns(2)
                            with col_info1:
                                st.metric("Component Name", component_name)
                            with col_info2:
                                st.metric("Type", toml_data.get('component', {}).get('type', 'N/A').title())

                            # Generate code button
                            st.markdown("---")
                            st.subheader("🤖 Generate Code Objects")

                            # Initialize session state for generated files
                            session_key_selected = f"generated_files_selected_{component_name}"
                            if session_key_selected not in st.session_state:
                                st.session_state[session_key_selected] = None

                            if st.button("⚡ Generate .h and .cpp with Claude", key="generate_from_selected", use_container_width=True, type="primary"):
                                with st.spinner("🔄 Calling Claude API to generate code..."):
                                    header_path, cpp_path, status = generate_code_objects_with_claude(
                                        component_name,
                                        toml_content
                                    )

                                    if header_path and cpp_path:
                                        _comp_type_sel = toml_data.get('component', {}).get('type', 'other')
                                        st.session_state[session_key_selected] = {
                                            'header_path': header_path,
                                            'cpp_path': cpp_path,
                                            'status': status,
                                            'component_name': component_name,
                                            'component_type': _comp_type_sel
                                        }
                                        st.success("✅ Code files generated successfully!")
                                        st.info(f"📂 Files created in: {Path(header_path).parent}")

                                        # Auto-copy to library path if configured
                                        lib_path = st.session_state.get('library_path', '').strip()
                                        if lib_path:
                                            with st.spinner(f"📦 Auto-copying to library..."):
                                                auto_ok, auto_msg, _ = copy_to_makegpt_library(
                                                    component_name,
                                                    _comp_type_sel,
                                                    header_path,
                                                    cpp_path,
                                                    st.session_state.makegpt_version,
                                                    toml_content,
                                                    library_path=lib_path
                                                )
                                            if auto_ok:
                                                st.success(f"✅ Auto-copied to `{lib_path}`")
                                            else:
                                                st.warning(f"⚠ Auto-copy failed: {auto_msg}")
                                    else:
                                        st.error(f"❌ Failed to generate code files")
                                        st.warning(status)

                            # Display generated files if they exist
                            if st.session_state[session_key_selected]:
                                files = st.session_state[session_key_selected]
                                st.markdown("---")
                                st.subheader("Generated Code Files")

                                col_h, col_c = st.columns(2)

                                with col_h:
                                    st.caption("📄 Header File (.h)")
                                    if Path(files['header_path']).exists():
                                        with open(files['header_path'], 'r', encoding='utf-8') as f:
                                            header_content = f.read()
                                        st.code(header_content, language="cpp")
                                        st.download_button(
                                            label="📥 Download .h",
                                            data=header_content,
                                            file_name=Path(files['header_path']).name,
                                            mime="text/plain",
                                            key="download_header_selected"
                                        )

                                with col_c:
                                    st.caption("📄 Implementation File (.cpp)")
                                    if Path(files['cpp_path']).exists():
                                        with open(files['cpp_path'], 'r', encoding='utf-8') as f:
                                            cpp_content = f.read()
                                        st.code(cpp_content, language="cpp")
                                        st.download_button(
                                            label="📥 Download .cpp",
                                            data=cpp_content,
                                            file_name=Path(files['cpp_path']).name,
                                            mime="text/plain",
                                            key="download_cpp_selected"
                                        )

                                # Copy to library button
                                st.markdown("---")
                                if st.button("📦 Copy to MedGPT Library", key="copy_selected_lib", use_container_width=True, type="secondary"):
                                    success, message, subdir = copy_to_makegpt_library(
                                        files['component_name'],
                                        files['component_type'],
                                        files['header_path'],
                                        files['cpp_path'],
                                        st.session_state.makegpt_version,
                                        toml_content
                                    )
                                    if success:
                                        st.success("✅ Copied to medgpt library!")
                                        st.info(message)

                                        # Store success flag in session state to enable test generation
                                        st.session_state[f"copied_to_lib_selected_{files['component_name']}"] = True
                                    else:
                                        st.error(f"❌ {message}")

                                # Generate Test .ino Code Section for Selected TOML
                                if st.session_state.get(f"copied_to_lib_selected_{files['component_name']}", False):
                                    st.markdown("---")
                                    st.subheader("🧪 Generate Test Code")
                                    st.caption("Generate Arduino test sketch (.ino) with NodeManager pattern")

                                    # Initialize session state for test code
                                    test_code_key = f"test_ino_code_selected_{files['component_name']}"
                                    if test_code_key not in st.session_state:
                                        st.session_state[test_code_key] = None

                                    generate_test_button = st.button(
                                        "⚡ Generate Object Test Code",
                                        key=f"generate_test_selected_{files['component_name']}",
                                        use_container_width=True,
                                        type="primary"
                                    )

                                    if generate_test_button:
                                        with st.spinner("🔄 Generating test .ino code with Claude..."):
                                            # Get the header path from the library (after copying)
                                            home = Path.home()
                                            # All files are directly in src/ folder (sanitize name: no spaces or special chars)
                                            import re as _re_ui
                                            _safe_h1 = _re_ui.sub(r'[^A-Za-z0-9]', '', files['component_name'])
                                            library_header_path = home / "Arduino" / "libraries" / f"medgpt_v{st.session_state.makegpt_version:.1f}" / "src" / f"{_safe_h1}.h"

                                            success, result, config_content = generate_test_ino_code(
                                                files['component_name'],
                                                files['component_type'],
                                                st.session_state.makegpt_version,
                                                str(library_header_path),
                                                toml_content,
                                                mcu_context=mcu_ctx
                                            )

                                            if success:
                                                st.session_state[test_code_key] = result
                                                st.session_state[f"config_{test_code_key}"] = config_content
                                                st.success("✅ Test code generated successfully!")
                                            else:
                                                st.error(f"❌ Failed to generate test code")
                                                st.warning(result)

                                    # Display generated test code if it exists
                                    if st.session_state[test_code_key]:
                                        st.markdown("### Generated Test Files")

                                        # Important instructions
                                        st.info("""
                                        📋 **Important:** Both files must be in the same directory for compilation:
                                        - `ComponentName.ino` - Main test sketch (includes `<medgpt.h>`)
                                        - `medgpt_config.h` - Component configuration with `#define MEDGPT_COMPONENTNAME`

                                        The sketch file is named after the component for Arduino CLI compatibility.
                                        """)

                                        # Display .ino code
                                        st.markdown("#### Test .ino Code")
                                        st.code(st.session_state[test_code_key], language="cpp")

                                        # Display config file
                                        config_key = f"config_{test_code_key}"
                                        if config_key in st.session_state and st.session_state[config_key]:
                                            st.markdown("#### medgpt_config.h")
                                            st.code(st.session_state[config_key], language="cpp")

                                        # Action buttons for test code
                                        col_download_ino, col_download_config, col_save = st.columns(3)

                                        with col_download_ino:
                                            st.download_button(
                                                label="📥 Download .ino",
                                                data=st.session_state[test_code_key],
                                                file_name=f"{files['component_name']}.ino",
                                                mime="text/x-arduino",
                                                use_container_width=True,
                                                key=f"download_test_selected_{files['component_name']}"
                                            )

                                        with col_download_config:
                                            if config_key in st.session_state and st.session_state[config_key]:
                                                st.download_button(
                                                    label="📥 Download config.h",
                                                    data=st.session_state[config_key],
                                                    file_name="medgpt_config.h",
                                                    mime="text/x-c++src",
                                                    use_container_width=True,
                                                    key=f"download_config_selected_{files['component_name']}"
                                                )

                                        with col_save:
                                            if st.button("💾 Save to Workspace", key=f"save_test_selected_{files['component_name']}", use_container_width=True):
                                                try:
                                                    config_key = f"config_{test_code_key}"
                                                    config_data = st.session_state.get(config_key, "")
                                                    saved_path, status = save_test_ino_to_workspace(
                                                        files['component_name'],
                                                        st.session_state[test_code_key],
                                                        config_data,
                                                        library_src_path=lib_path
                                                    )
                                                    st.success(f"✅ Test code saved successfully!")
                                                    st.info(f"📂 `{saved_path}`")
                                                    st.caption(status)
                                                    # Store saved path for compilation
                                                    st.session_state[f"saved_test_path_selected_{files['component_name']}"] = saved_path
                                                except Exception as e:
                                                    st.error(f"❌ Error saving test code: {e}")

                                        # Compile and Upload Section
                                        st.markdown("---")
                                        st.subheader("🚀 Compile & Upload to MakeGPT Board")
                                        st.caption("Compile and upload test code to ESP32 using Arduino CLI")

                                        # Check if test code is saved
                                        saved_test_path = st.session_state.get(f"saved_test_path_selected_{files['component_name']}")
                                        if not saved_test_path:
                                            st.info("💡 Please save the test code to workspace first")
                                        else:
                                            # Port and board selection
                                            col_port, col_board = st.columns(2)
                                            with col_port:
                                                port = st.text_input(
                                                    "Serial Port",
                                                    value=_get_default_port(),
                                                    key=f"port_selected_{files['component_name']}",
                                                    help="Common: /dev/ttyUSB0, /dev/ttyACM0, COM3"
                                                )
                                            with col_board:
                                                board_fqbn = st.selectbox(
                                                    "Board",
                                                    ["esp32:esp32:esp32s3", "esp32:esp32:esp32", "esp32:esp32:esp32s2"],
                                                    key=f"board_selected_{files['component_name']}",
                                                    help="Select your ESP32 board type"
                                                )

                                            if st.button("⚡ Compile & Upload", key=f"compile_upload_selected_{files['component_name']}", use_container_width=True, type="primary"):
                                                # Create a status placeholder for final result
                                                status_placeholder = st.empty()
                                                
                                                # Create a single log console as text area
                                                st.markdown("#### 📋 Compilation Log")
                                                log_placeholder = st.empty()
                                                
                                                progress_messages = []

                                                def update_progress(msg_type, message):
                                                    progress_messages.append(message)
                                                    # Update log in a text area with fixed height
                                                    log_text = "\n".join(progress_messages)
                                                    log_placeholder.text_area(
                                                        "Log Output", 
                                                        log_text, 
                                                        height=400, 
                                                        key=f"log_{len(progress_messages)}",
                                                        label_visibility="collapsed"
                                                    )

                                                with st.spinner("🚀 Compiling and uploading..."):
                                                    upload_success, message, progress_log = compile_and_upload_arduino_cli(
                                                        saved_test_path,
                                                        port=port,
                                                        board_fqbn=board_fqbn,
                                                        progress_callback=update_progress,
                                                        makegpt_version=st.session_state.makegpt_version
                                                    )

                                                # Show final status
                                                with status_placeholder:
                                                    if upload_success:
                                                        st.success("✅ Compile & Upload Successful!")
                                                        st.balloons()
                                                    else:
                                                        st.error("❌ Compile or Upload Failed!")
                                                
                                                # Final log update with all messages
                                                if progress_log:
                                                    log_text = "\n".join(progress_log)
                                                    log_placeholder.text_area(
                                                        "Log Output", 
                                                        log_text, 
                                                        height=400,
                                                        key=f"log_final_{len(progress_log)}",
                                                        label_visibility="collapsed"
                                                    )
                                                
                                                # Store upload success in session state for serial monitor
                                                # Clear all other upload success states to ensure only one serial monitor shows
                                                for key in list(st.session_state.keys()):
                                                    if key.startswith('upload_success_') and key != f'upload_success_selected_{files["component_name"]}':
                                                        st.session_state[key] = False
                                                
                                                st.session_state[f'upload_success_selected_{files["component_name"]}'] = upload_success
                                                st.session_state[f'upload_port_selected_{files["component_name"]}'] = port
                                        
                                        # Add Serial Monitor Section - show it independently if upload was successful
                                        if st.session_state.get(f'upload_success_selected_{files["component_name"]}', False):
                                            st.markdown("---")
                                            st.markdown("#### 📟 Serial Monitor")
                                            
                                            col_baud, col_btn_start, col_btn_stop = st.columns([2, 1, 1])
                                            
                                            with col_baud:
                                                baud_rate = st.selectbox(
                                                    "Baud Rate",
                                                    [9600, 19200, 38400, 57600, 115200, 230400, 460800, 921600],
                                                    index=4,  # Default to 115200
                                                    key=f"baud_selected_{files['component_name']}"
                                                )
                                            
                                            with col_btn_start:
                                                start_monitor = st.button(
                                                    "▶️ Start Monitor", 
                                                    use_container_width=True,
                                                    key=f"start_monitor_selected_{files['component_name']}"
                                                )
                                            
                                            with col_btn_stop:
                                                stop_monitor = st.button(
                                                    "⏹️ Stop Monitor", 
                                                    use_container_width=True,
                                                    key=f"stop_monitor_selected_{files['component_name']}"
                                                )
                                            
                                            # Initialize serial monitor state
                                            monitor_key = f"monitor_running_selected_{files['component_name']}"
                                            serial_data_key = f"serial_data_selected_{files['component_name']}"
                                            
                                            if monitor_key not in st.session_state:
                                                st.session_state[monitor_key] = False
                                            if serial_data_key not in st.session_state:
                                                st.session_state[serial_data_key] = []
                                            
                                            if start_monitor:
                                                st.session_state[monitor_key] = True
                                                st.session_state[serial_data_key] = []  # Clear previous data
                                                st.rerun()
                                                
                                            if stop_monitor:
                                                st.session_state[monitor_key] = False
                                                st.rerun()
                                            
                                            # Serial monitor output area
                                            serial_output = st.empty()
                                            
                                            # Run serial monitor if active
                                            if st.session_state[monitor_key]:
                                                try:
                                                    import serial
                                                    import time
                                                    
                                                    port_to_use = st.session_state.get(f'upload_port_selected_{files["component_name"]}', _get_default_port())
                                                    
                                                    # Show initial connection message
                                                    if len(st.session_state[serial_data_key]) == 0:
                                                        connection_msg = f"📡 Connecting to {port_to_use} at {baud_rate} baud...\n"
                                                        st.session_state[serial_data_key].append(connection_msg)
                                                        serial_output.text_area(
                                                            "Serial Output",
                                                            connection_msg,
                                                            height=400,
                                                            key=f"serial_connecting_selected_{files['component_name']}",
                                                            label_visibility="collapsed"
                                                        )
                                                    
                                                    # Open serial connection
                                                    ser = serial.Serial(port_to_use, baud_rate, timeout=0.1)
                                                    time.sleep(2)  # Wait for device to initialize
                                                    ser.reset_input_buffer()  # Clear any garbage data

                                                    # Add connection established message
                                                    if len(st.session_state[serial_data_key]) == 1:  # Only connection message so far
                                                        st.session_state[serial_data_key].append(f"✅ Connected successfully!\n")
                                                        st.session_state[serial_data_key].append(f"{'='*60}\n")
                                                        st.session_state[serial_data_key].append(f"Reading serial data...\n")
                                                        st.session_state[serial_data_key].append(f"{'='*60}\n\n")

                                                    # Read for multiple iterations
                                                    lines_read = 0
                                                    for iteration in range(100):  # 10 seconds of continuous reading
                                                        if not st.session_state[monitor_key]:
                                                            break

                                                        # Try to read any available data
                                                        try:
                                                            # Read line by line for better formatting
                                                            if ser.in_waiting > 0:
                                                                line = ser.readline().decode('utf-8', errors='ignore').rstrip()
                                                                if line:
                                                                    st.session_state[serial_data_key].append(f"{line}\n")
                                                                    lines_read += 1
                                                        except Exception as read_err:
                                                            error_msg = f"\n⚠️ Read error: {read_err}\n"
                                                            st.session_state[serial_data_key].append(error_msg)

                                                        # Update display more frequently (every 2 iterations = 0.2 seconds)
                                                        if iteration % 2 == 0 or iteration == 99:
                                                            serial_text = "".join(st.session_state[serial_data_key])
                                                            
                                                            # Add status footer
                                                            footer = f"\n{'='*60}\n"
                                                            footer += f"📊 Lines received: {lines_read} | Monitoring active... (iteration {iteration+1}/100)\n"
                                                            footer += f"⏹️ Click 'Stop Monitor' button above to stop"
                                                            
                                                            serial_output.text_area(
                                                                "Serial Output",
                                                                serial_text + footer,
                                                                height=400,
                                                                key=f"serial_display_selected_{files['component_name']}_{iteration}",
                                                                label_visibility="collapsed"
                                                            )

                                                        time.sleep(0.1)

                                                    # Close serial connection
                                                    ser.close()

                                                    # Add final message
                                                    if st.session_state[monitor_key]:
                                                        st.session_state[serial_data_key].append(f"\n{'='*60}\n")
                                                        st.session_state[serial_data_key].append(f"🔄 Restarting serial monitor...\n")
                                                        
                                                    # Auto-rerun to continue monitoring
                                                    if st.session_state[monitor_key]:
                                                        time.sleep(0.5)  # Small delay before restart
                                                        st.rerun()
                                                        
                                                except Exception as e:
                                                    error_msg = f"❌ Serial Error: {str(e)}\n\n"
                                                    error_msg += f"⚠️ Troubleshooting:\n"
                                                    error_msg += f"  • Make sure the port {port_to_use} is available\n"
                                                    error_msg += f"  • Check that no other program is using the port\n"
                                                    error_msg += f"  • Verify the device is connected\n"
                                                    error_msg += f"  • Try unplugging and reconnecting the device\n"
                                                    serial_output.error(error_msg)
                                                    st.session_state[monitor_key] = False
                                            else:
                                                # Show last captured data or info message
                                                if st.session_state[serial_data_key]:
                                                    # Show last 200 lines to avoid performance issues
                                                    serial_text = "".join(st.session_state[serial_data_key][-200:])
                                                    lines_count = len(st.session_state[serial_data_key])
                                                    
                                                    footer = f"\n{'='*60}\n"
                                                    footer += f"⏸️ Monitor stopped | Total lines: {lines_count}\n"
                                                    footer += f"▶️ Click 'Start Monitor' to resume"
                                                    
                                                    serial_output.text_area(
                                                        "Serial Output",
                                                        serial_text + footer,
                                                        height=400,
                                                        key=f"serial_display_stopped_selected_{files['component_name']}",
                                                        label_visibility="collapsed"
                                                    )
                                                else:
                                                    serial_output.info("👆 Click 'Start Monitor' to view serial output from the board")

                        except Exception as e:
                            st.error(f"❌ Error parsing TOML: {e}")
                else:
                    st.warning("No TOML files found in hints directory")
                    st.info(f"📂 Path: `{hints_dir}`")
            else:
                st.error(f"Hints directory not found: `{hints_dir}`")

            return None  # Don't proceed with form-based creation

        # If user selects fill form details (original functionality)

        # AI Converter Section - OUTSIDE the form
        with st.expander("🤖 AI Text-to-TOML Converter (Click to Open)", expanded=False):
            st.caption("📝 Paste any plain text description and let Claude convert it to TOML format")
            st.info("This converter helps you if you're not familiar with TOML syntax. Just describe what you need in plain English!")
            
            text_description = st.text_area(
                "Plain Text Description",
                placeholder="""Example:
Core Methods:
- connect() - Establish connection
- timeout of 1000ms
- retry 3 times
- default baudrate 9600
- read functions for coils and registers""",
                height=150,
                key="text_desc"
            )
            
            col_convert, col_clear = st.columns([3, 1])
            
            with col_convert:
                convert_button = st.button("🤖 Convert to TOML with AI", key="convert_toml", use_container_width=True, type="primary")
            
            with col_clear:
                if st.button("🗑️ Clear", key="clear_converted"):
                    if 'converted_toml' in st.session_state:
                        del st.session_state['converted_toml']
                    st.rerun()
            
            if convert_button:
                if text_description.strip():
                    with st.spinner("🤖 Converting to TOML..."):
                        success, result = convert_text_to_toml_with_claude(text_description)
                        if success:
                            st.success("✅ Converted successfully!")
                            st.session_state['converted_toml'] = result
                            st.code(result, language="toml")
                            st.info("👇 Copy the TOML above and paste it into the 'Additional Configuration' field below")
                        else:
                            st.error(f"❌ Conversion failed: {result}")
                else:
                    st.warning("Please enter text description first")
            
            # Show converted result if exists
            if 'converted_toml' in st.session_state:
                st.markdown("**Last Converted TOML:**")
                st.code(st.session_state['converted_toml'], language="toml")
                
                # Copy button
                if st.button("📋 Copy to Clipboard", key="copy_toml"):
                    st.info("Copy the TOML above and paste into 'Additional Configuration' below")
        
        st.markdown("---")
        
        # Main Form
        with st.form("custom_component"):
            # Basic Information
            st.markdown("### Basic Information")
            col1, col2 = st.columns(2)
            
            with col1:
                comp_name = st.text_input("Component Name*", placeholder="e.g., MyComponent")
            with col2:
                comp_type = st.selectbox("Component Type*", ["sensor", "actuator", "display", "communication", "other"])
            
            # Dependencies
            st.markdown("### Dependencies")
            libraries = st.text_input("Libraries (comma-separated)", placeholder="e.g., Wire, SPI")
            includes = st.text_input("Includes (comma-separated)", placeholder="e.g., Wire.h, SPI.h")
            
            # Pins Configuration
            st.markdown("### Pins Configuration")
            st.caption("⚠️ IMPORTANT: Define pins if your component uses GPIO pins or hardware interfaces")
            st.caption("Format: pin_name:type:default (one per line)")
            st.caption("Types: digital, analog, i2c, spi, uart, pwm, power, ground")

            st.info("""
**Examples:**
- Digital button: `button:digital:4` (GPIO pin 4)
- I2C sensor: `sda:i2c:21` and `scl:i2c:22`
- Analog sensor: `sensor:analog:36`
- Power/Ground: `vcc:power:3.3V` and `gnd:ground:GND`
- MCP23017 pin: `button:digital:4` (means pin 4 on MCP23017)
            """)

            pins_input = st.text_area(
                "Pin Definitions",
                placeholder="button:digital:4\nsda:i2c:21\nscl:i2c:22",
                height=120,
                key="pins_input_field"
            )

            # Parse pins
            pins_data = {}
            if pins_input:
                for line in pins_input.strip().split('\n'):
                    line = line.strip()
                    if line and ':' in line:
                        parts = line.split(':')
                        if len(parts) >= 2:
                            pin_name = parts[0].strip()
                            pin_type = parts[1].strip()
                            pin_default = parts[2].strip() if len(parts) > 2 else ""

                            # Convert numeric strings to integers
                            if pin_default.isdigit():
                                pin_default = int(pin_default)

                            pins_data[pin_name] = {"type": pin_type, "default": pin_default}

            # Show parsed pins for confirmation
            if pins_data:
                st.success(f"✅ Parsed {len(pins_data)} pin(s)")
                st.json(pins_data)
            
            # Initialization
            st.markdown("### Initialization")
            constructor = st.text_input("Constructor", placeholder="e.g., MyComponent comp({data})")
            setup_code = st.text_area("Setup Code", placeholder="e.g., comp.begin()", height=80)
            
            # Functions
            st.markdown("### Functions")
            st.caption("Format: function_name|function_call|return_type (one per line)")
            st.caption("Example: read_value|comp.read()|float")
            functions_input = st.text_area(
                "Function Definitions",
                placeholder="read_value|comp.read()|float\nset_mode|comp.setMode({mode})|void",
                height=100
            )
            
            # Parse functions
            functions_data = {}
            if functions_input:
                for line in functions_input.strip().split('\n'):
                    if '|' in line:
                        parts = line.strip().split('|')
                        if len(parts) >= 3:
                            func_name = parts[0]
                            func_call = parts[1]
                            func_return = parts[2]
                            
                            functions_data[func_name] = {
                                "call": func_call,
                                "return_type": func_return,
                                "parameters": []
                            }
            
            # Miscellaneous Information
            st.markdown("### Miscellaneous Information")
            st.caption("Add any additional key-value pairs in TOML format (optional)")
            st.caption("💡 TIP: Use the AI Converter above to generate TOML from plain text")
            
            # Pre-fill with converted TOML if available
            default_misc = st.session_state.get('converted_toml', '')
            
            misc_input = st.text_area(
                "Additional Configuration",
                value=default_misc,
                placeholder='[timing]\nmin_read_interval_ms = 2000\n\n[error_handling]\ncheck = "isnan({result})"',
                height=150,
                key="misc_input"
            )
            
            submitted = st.form_submit_button("Generate TOML", use_container_width=True)
            
            if submitted and comp_name:
                component_data = {
                    "component": {
                        "name": comp_name,
                        "type": comp_type
                    },
                    "dependencies": {
                        "libraries": [lib.strip() for lib in libraries.split(",")] if libraries else [],
                        "includes": [inc.strip() for inc in includes.split(",")] if includes else []
                    },
                    "initialization": {
                        "constructor": constructor,
                        "setup": setup_code
                    },
                    "functions": functions_data
                }

                # Only add pins if there are any defined
                if pins_data:
                    component_data["pins"] = pins_data
                
                # Parse miscellaneous TOML input
                if misc_input.strip():
                    try:
                        # Validate that input looks like TOML
                        misc_cleaned = misc_input.strip()
                        
                        # Check if it starts with a section header or key-value pair
                        first_line = misc_cleaned.split('\n')[0].strip()
                        if not (first_line.startswith('[') or '=' in first_line):
                            st.error("❌ Miscellaneous data must be in TOML format!")
                            st.info("Examples:\n```\n[timing]\nmin_interval = 2000\n```\nor\n```\ntimeout = 5000\n```")
                            return None
                        
                        misc_data = toml.loads(misc_cleaned)
                        # Merge misc_data into component_data
                        for key, value in misc_data.items():
                            if key not in component_data:
                                component_data[key] = value
                            else:
                                st.warning(f"⚠️ Key '{key}' already exists in component data, skipping from misc section")
                        
                        st.success("✅ Miscellaneous data parsed successfully!")
                        
                    except toml.TomlDecodeError as e:
                        st.error(f"❌ TOML Syntax Error: {e}")
                        st.info("""
**Common TOML syntax rules:**
- Section headers: `[section_name]` (no spaces)
- String values: `key = "value"` (must use quotes)
- Numbers: `key = 123` (no quotes)
- Booleans: `key = true` or `key = false`
- Keys with spaces: Use quotes `"my key" = "value"`
- Comments: Start with `#`

**Example:**
```toml
[timing]
min_read_interval_ms = 2000
max_timeout_ms = 5000

[error_handling]
check = "isnan({result})"
retry_count = 3
```
                        """)
                        return None
                    except Exception as e:
                        st.error(f"❌ Unexpected error parsing miscellaneous data: {e}")
                        st.warning("Please check your TOML syntax")
                        return None
                
                return component_data
        
        return None

# ─────────────────────────────────────────────────────────────────────────────
# INO → TOML Converter  (merged from ino_to_toml_generator/app.py)
# ─────────────────────────────────────────────────────────────────────────────

_INO_TOML_EXAMPLE = """\
[component]
name = "Piezo Buzzer via I2C GPIO Expander"
type = "actuator"
description = "ESP32-S3 audible buzzer driven through MCP23017 I2C GPIO expander"

[libraries]
Adafruit_MCP23017 = "^2.0.0"
Wire = "built-in"

[pins]
PIN_SDA = 8
PIN_SCL = 9
MCP23017_ADDR = "0x21"
MCP_BUZZER = 11

[objects]
mcp = "Adafruit_MCP23X17"

[setup_functions]
serial_init = "Serial.begin(115200)"
i2c_init = "Wire.begin(PIN_SDA, PIN_SCL)"
mcp_init = "mcp.begin_I2C(MCP23017_ADDR, &Wire)"
buzzer_config = "mcp.pinMode(MCP_BUZZER, OUTPUT)"
buzzer_init = "mcp.digitalWrite(MCP_BUZZER, LOW)"

[loop_functions]
serial_read = "Serial.read()"
buzzer_on = "mcp.digitalWrite(MCP_BUZZER, HIGH)"
buzzer_off = "mcp.digitalWrite(MCP_BUZZER, LOW)"
beep = "HIGH then LOW with delay"
alarm = "5x beep pattern"

[patterns]
beep_duration = 100
alarm_on_duration = 200
alarm_off_duration = 200
alarm_count = 5
"""

_INO_SYSTEM_PROMPT = f"""\
You are an embedded-systems expert and code analyser.

Your job is to read Arduino `.ino` source code and produce a TOML configuration \
file that precisely captures every important detail of the sketch.

## Output rules
- Output ONLY valid TOML — no markdown fences, no prose, no comments outside TOML.
- Follow this exact section layout (add extra keys as needed, never omit a section):

{_INO_TOML_EXAMPLE}

## Section semantics
| Section | What to put there |
|---|---|
| [component] | name (see Naming rules below), type (sensor/actuator/display/communication/storage/audio), short description |
| [libraries] | Every `#include` found in the sketch. Key = library/header name (no angle brackets or quotes), value = version string if determinable (e.g. "^2.0.0") or "built-in" for standard Arduino/ESP32 libs (Wire, SPI, Arduino.h, etc.) or "external" when version is unknown. Include ALL #include lines — never omit any. |
| [pins] | Every named constant or #define for GPIO numbers, I2C/SPI addresses (as quoted hex strings), UART pins |
| [objects] | Every global object instance name = "ClassName" |
| [setup_functions] | Every meaningful call inside setup() as key = "function call string" |
| [loop_functions] | Every meaningful call or logical action inside loop() |
| [patterns] | Numeric timing/threshold constants (delays, sample rates, buffer sizes, thresholds) |

## Naming rules  ← most important section
The `name` field must be a human-readable, hardware-accurate description of what the \
component physically does — NOT the filename, NOT the class name, NOT a generic label.

Derive the name by combining:
1. The **included library / class** (what IC or module does it abstract?)
2. The **measurement or action** the code performs (temperature? heart rate? audio output?)
3. Any **distinguishing technology** (infrared, contactless, I2S, NFC, barometric, etc.)

### Library version hints (use when populating [libraries])
Built-in Arduino/ESP32 headers (always "built-in"): Arduino.h, Wire.h, SPI.h, HardwareSerial.h, \
EEPROM.h, FS.h, SPIFFS.h, LittleFS.h, WiFi.h, esp_camera.h, driver/i2s.h, SD.h, SD_MMC.h.

Known third-party libraries and their typical Arduino Library Manager versions:
Adafruit_MLX90614 → "^2.1.3", Adafruit_BMP085_Library → "^1.2.2", Adafruit_BMP280 → "^2.6.8", \
Adafruit_MCP23X17 → "^2.3.2", Adafruit_SSD1306 → "^2.5.7", Adafruit_GFX → "^1.11.9", \
MAX30105 → "^1.1.2", Adafruit_MPU6050 → "^2.2.4", Adafruit_PN532 → "^1.3.4", \
TinyGPSPlus → "^1.0.3", RTClib → "^2.1.3".

For any other external library not listed above, use "external" as the version value.

### Library → meaningful name mapping (use as reference, extend as needed)
| Library / Class | Correct name |
|---|---|
| Adafruit_MLX90614 | Contactless IR Temperature Sensor |
| Adafruit_BMP180 / BMP085 | Barometric Pressure & Temperature Sensor |
| Adafruit_MCP23X17 + buzzer logic | Piezo Buzzer via I2C GPIO Expander |
| Adafruit_MCP23X17 + RGB LED logic | RGB LED via I2C GPIO Expander |
| Adafruit_MCP23X17 + relay logic | Relay Switch via I2C GPIO Expander |
| Adafruit_MCP23X17 + button logic | Push Button via I2C GPIO Expander |
| Adafruit_SSD1306 | OLED Graphic Display (128×64 / 128×32) |
| MAX30105 / MAX30102 | Pulse Oximeter & Heart Rate Monitor |
| MPU6050 / Adafruit_MPU6050 | 6-Axis IMU (Accelerometer & Gyroscope) |
| PN532 / Adafruit_PN532 | NFC / RFID Contactless Card Reader |
| TinyGPS / TinyGPSPlus | GPS Navigation & Location Module |
| RTClib / DS1307 / DS3231 | Real-Time Clock Module |
| SD / SD_MMC | SD Card File Storage |
| esp_camera / camera_config_t | WiFi Camera Web Server |
| I2S + MAX98357 / tone generation | I2S Audio Speaker Amplifier |
| I2S + PDM microphone | PDM MEMS Microphone |
| AD8232 + analogRead | ECG (Electrocardiogram) Heart Monitor |

### Name format rules
- Use Title Case with spaces (e.g. "Contactless IR Temperature Sensor")
- Include the sensing principle when it distinguishes the hardware \
  (IR, ultrasonic, barometric, capacitive, NFC, PDM, I2S …)
- Include the interface only when it is architecturally significant \
  (e.g. "via I2C GPIO Expander" for MCP23017-based peripherals)
- 3–6 words is ideal; never exceed 8 words
- Never use the raw filename, IC part number alone, or class name as the name

## Additional rules
- Infer missing I2C pins from the board default when not explicitly defined (XIAO ESP32S3: SDA=5, SCL=6).
- Represent hex addresses as quoted strings e.g. "0x5A".
- For integer pin numbers use bare integers (no quotes).
- Keep key names lowercase_snake_case.
- If a section would be empty, still include it with a comment value like empty = true.
"""


def _ino_extract_toml_block(text: str) -> str:
    """Strip any accidental markdown fences Claude might add."""
    text = re.sub(r"^```(?:toml)?\s*\n", "", text.strip(), flags=re.MULTILINE)
    text = re.sub(r"\n```\s*$", "", text.strip(), flags=re.MULTILINE)
    return text.strip()


def _ino_validate_toml(toml_text: str):
    """Return (is_valid, error_message)."""
    try:
        toml.loads(toml_text)
        return True, ""
    except toml.TomlDecodeError as e:
        return False, str(e)


def _ino_call_claude(api_key: str, ino_code: str, filename: str) -> str:
    """Call Claude and return the raw TOML string."""
    client = anthropic.Anthropic(api_key=api_key)
    message = client.messages.create(
        model="claude-sonnet-4-6",
        max_tokens=4096,
        system=_INO_SYSTEM_PROMPT,
        messages=[
            {
                "role": "user",
                "content": (
                    f"Analyse this Arduino sketch (`{filename}`) and generate the TOML config.\n\n"
                    f"```cpp\n{ino_code}\n```"
                ),
            }
        ],
    )
    raw = message.content[0].text
    return _ino_extract_toml_block(raw)


# ─────────────────────────────────────────────────────────────────────────────
# MCU PROFILES — one entry per supported microcontroller / board family
# Each profile drives: sidebar FQBN default, Claude architecture context,
# default I2C/GPIO pins, and the hero-badge label.
# ─────────────────────────────────────────────────────────────────────────────

MCU_PROFILES = {
    # ── Espressif ESP32 ───────────────────────────────────────────────────────
    "esp32s3": {
        "label": "ESP32-S3",
        "family": "Espressif ESP32",
        "fqbn":  "esp32:esp32:esp32s3",
        "arch":  (
            "Target MCU: ESP32-S3 (Xtensa LX7 dual-core, 240 MHz, 512 KB SRAM, 8 MB Flash)\n"
            "Framework: Arduino-ESP32\n"
            "- Headers: Arduino.h | Wire.h (I2C) | SPI.h | driver/i2s.h (I2S audio)\n"
            "- Serial: Serial / Serial1 / Serial2 (multiple HW UARTs)\n"
            "- GPIO: digitalRead/Write; analogRead 12-bit (0-4095)\n"
            "- WiFi via WiFi.h | BLE via BLEDevice.h | PSRAM via heap_caps_malloc\n"
            "- Timers: timerBegin/timerAlarmEnable | delay() / delayMicroseconds()\n"
            "- Default I2C: SDA=8, SCL=9 | Common GPIO: 10,13,14,15,16\n"
            "- Avoid reserved pins: 26-32 (FLASH), 43-44 (USB)"
        ),
        "default_i2c": {"sda": 8, "scl": 9},
        "default_digital": [10, 13, 14, 15, 16],
    },
    "esp32": {
        "label": "ESP32 (WROOM/WROVER)",
        "family": "Espressif ESP32",
        "fqbn":  "esp32:esp32:esp32",
        "arch":  (
            "Target MCU: ESP32 (Xtensa LX6 dual-core, 240 MHz, 520 KB SRAM)\n"
            "Framework: Arduino-ESP32\n"
            "- Headers: Arduino.h | Wire.h | SPI.h\n"
            "- Serial: Serial / Serial1 / Serial2\n"
            "- GPIO: digitalRead/Write; analogRead 12-bit (0-4095)\n"
            "- WiFi via WiFi.h | Bluetooth via BluetoothSerial.h\n"
            "- Timers: timerBegin/timerAlarmEnable | delay() / delayMicroseconds()\n"
            "- Default I2C: SDA=21, SCL=22 | Common GPIO: 4,5,13,14,27\n"
            "- Avoid: GPIO 6-11 (FLASH), 34-39 (input-only, no pull-up)"
        ),
        "default_i2c": {"sda": 21, "scl": 22},
        "default_digital": [4, 5, 13, 14, 27],
    },
    "esp32c3": {
        "label": "ESP32-C3",
        "family": "Espressif ESP32",
        "fqbn":  "esp32:esp32:esp32c3",
        "arch":  (
            "Target MCU: ESP32-C3 (RISC-V single-core, 160 MHz, 400 KB SRAM)\n"
            "Framework: Arduino-ESP32\n"
            "- Headers: Arduino.h | Wire.h | SPI.h\n"
            "- GPIO: digitalRead/Write; analogRead 12-bit (0-4095)\n"
            "- WiFi via WiFi.h | BLE only (no classic BT)\n"
            "- Default I2C: SDA=8, SCL=9 | fewer GPIO pins than ESP32\n"
            "- Avoid: GPIO 12-17 (FLASH/USB)"
        ),
        "default_i2c": {"sda": 8, "scl": 9},
        "default_digital": [4, 5, 6, 7],
    },
    # ── Arduino AVR ───────────────────────────────────────────────────────────
    "uno": {
        "label": "Arduino Uno / Nano (ATmega328P)",
        "family": "Arduino AVR",
        "fqbn":  "arduino:avr:uno",
        "arch":  (
            "Target MCU: ATmega328P (Arduino Uno/Nano) — 16 MHz, 2 KB SRAM, 32 KB Flash — VERY LIMITED\n"
            "Framework: Arduino AVR core\n"
            "- Headers: Arduino.h | Wire.h | SPI.h | SoftwareSerial.h\n"
            "- ONE hardware UART: Serial (pins 0/1) — do NOT use D0/D1 for other functions\n"
            "- GPIO: digitalRead/Write; analogRead 10-bit (0-1023)\n"
            "- NO WiFi, NO BT — bare MCU\n"
            "- CRITICAL memory rules: use F() macro for all string literals (F(\"text\")); "
            "avoid new/malloc; use uint8_t not int for pin vars; keep classes minimal\n"
            "- Default I2C: SDA=A4, SCL=A5 | SPI: MOSI=11, MISO=12, SCK=13\n"
            "- Common GPIO: D2-D7 (INT on D2,D3) | Analog: A0-A5"
        ),
        "default_i2c": {"sda": "A4", "scl": "A5"},
        "default_digital": [2, 3, 4, 5, 6, 7],
    },
    "mega": {
        "label": "Arduino Mega (ATmega2560)",
        "family": "Arduino AVR",
        "fqbn":  "arduino:avr:mega:cpu=atmega2560",
        "arch":  (
            "Target MCU: ATmega2560 (Arduino Mega) — 16 MHz, 8 KB SRAM, 256 KB Flash\n"
            "Framework: Arduino AVR core\n"
            "- Headers: Arduino.h | Wire.h | SPI.h\n"
            "- 4x HW UART: Serial(D0/D1), Serial1(D18/D19), Serial2(D16/D17), Serial3(D14/D15)\n"
            "- GPIO: digitalRead/Write; analogRead 10-bit (0-1023); 16 analog inputs (A0-A15)\n"
            "- NO WiFi, NO BT — bare MCU\n"
            "- Use F() macro for strings; avoid excessive heap allocation\n"
            "- Default I2C: SDA=20, SCL=21 | SPI: MOSI=51, MISO=50, SCK=52\n"
            "- Common GPIO: D22-D53 (high-current digital)"
        ),
        "default_i2c": {"sda": 20, "scl": 21},
        "default_digital": [22, 23, 24, 25, 26],
    },
    # ── STM32 ─────────────────────────────────────────────────────────────────
    "stm32f1": {
        "label": "STM32F103 Blue Pill",
        "family": "STM32",
        "fqbn":  "STMicroelectronics:stm32:GenF1:pnum=BLUEPILL_F103C8",
        "arch":  (
            "Target MCU: STM32F103C8T6 (ARM Cortex-M3, 72 MHz, 20 KB SRAM, 64 KB Flash)\n"
            "Framework: Arduino (STM32duino)\n"
            "- Headers: Arduino.h | Wire.h | SPI.h | HardwareSerial.h\n"
            "- 3x HW UART: Serial1(PA9/PA10), Serial2(PA2/PA3), Serial3(PB10/PB11)\n"
            "- GPIO: digitalRead/Write; analogRead 12-bit (0-4095); 3.3V ONLY logic\n"
            "- NO WiFi/BT onboard\n"
            "- HardwareTimer: HardwareTimer tim(TIM1); tim.setOverflow(1000, HERTZ_FORMAT);\n"
            "- Default I2C1: SDA=PB7, SCL=PB6 | SPI1: MOSI=PA7, MISO=PA6, SCK=PA5\n"
            "- Common GPIO: PA0-PA7, PB0-PB1 | 5V tolerant: PB3-PB5, PA15"
        ),
        "default_i2c": {"sda": "PB7", "scl": "PB6"},
        "default_digital": ["PA0", "PA1", "PB0", "PB1", "PC13"],
    },
    "stm32f4": {
        "label": "STM32F4 Nucleo-64",
        "family": "STM32",
        "fqbn":  "STMicroelectronics:stm32:Nucleo_64:pnum=NUCLEO_F401RE",
        "arch":  (
            "Target MCU: STM32F401RE Nucleo-64 (ARM Cortex-M4F+FPU, 84 MHz, 96 KB SRAM, 512 KB Flash)\n"
            "Framework: Arduino (STM32duino)\n"
            "- Headers: Arduino.h | Wire.h | SPI.h | HardwareSerial.h\n"
            "- GPIO: digitalRead/Write; analogRead 12-bit (0-4095); 3.3V logic (some pins 5V tolerant)\n"
            "- FPU available — use float/double freely; CMSIS DSP for signal processing\n"
            "- HardwareTimer: HardwareTimer tim(TIM2); | DAC: analogWrite(PA4, val)\n"
            "- Default I2C1: SDA=PB9, SCL=PB8 | SPI1: MOSI=PA7, MISO=PA6, SCK=PA5\n"
            "- NO WiFi/BT onboard"
        ),
        "default_i2c": {"sda": "PB9", "scl": "PB8"},
        "default_digital": ["PA0", "PA1", "PB0", "PC0", "PC1"],
    },
    # ── RP2040 ────────────────────────────────────────────────────────────────
    "pico": {
        "label": "Raspberry Pi Pico (RP2040)",
        "family": "RP2040",
        "fqbn":  "rp2040:rp2040:rpipico",
        "arch":  (
            "Target MCU: RP2040 (Raspberry Pi Pico) — ARM Cortex-M0+ dual-core, 133 MHz, 264 KB SRAM, 2 MB Flash\n"
            "Framework: Arduino (arduino-pico by Earle Philhower)\n"
            "- Headers: Arduino.h | Wire.h | SPI.h | EEPROM.h\n"
            "- Serial1/Serial2 for UART; GPIO numbered GP0-GP28\n"
            "- GPIO: digitalRead/Write; analogRead 12-bit (0-4095); 3.3V logic\n"
            "- NO WiFi/BT on base Pico\n"
            "- Multicore: rp2040/multicore.h; PIO for custom protocols\n"
            "- Default I2C0: SDA=GP4, SCL=GP5 | SPI0: MOSI=GP3, MISO=GP4, SCK=GP2\n"
            "- Common GPIO: GP6-GP22 | analogWrite for PWM on any GP pin"
        ),
        "default_i2c": {"sda": "GP4", "scl": "GP5"},
        "default_digital": ["GP6", "GP7", "GP8", "GP9", "GP10"],
    },
    "picow": {
        "label": "Raspberry Pi Pico W (RP2040+WiFi)",
        "family": "RP2040",
        "fqbn":  "rp2040:rp2040:rpipicow",
        "arch":  (
            "Target MCU: RP2040 Pico W (Cortex-M0+ dual-core, 133 MHz, 264 KB SRAM + CYW43439 WiFi/BT)\n"
            "Framework: Arduino (arduino-pico)\n"
            "- Headers: Arduino.h | Wire.h | SPI.h | WiFi.h\n"
            "- WiFi via WiFi.h; BLE via BTstack\n"
            "- GPIO: same as Pico — GP0-GP28; 3.3V logic\n"
            "- CRITICAL: GP23/GP24/GP25 reserved for WiFi chip — do NOT use\n"
            "- Default I2C0: SDA=GP4, SCL=GP5 | Common GPIO: GP6-GP22"
        ),
        "default_i2c": {"sda": "GP4", "scl": "GP5"},
        "default_digital": ["GP6", "GP7", "GP8", "GP9", "GP10"],
    },
    # ── Arduino ARM ───────────────────────────────────────────────────────────
    "due": {
        "label": "Arduino Due (SAM3X8E)",
        "family": "Arduino ARM",
        "fqbn":  "arduino:sam:arduino_due_x",
        "arch":  (
            "Target MCU: Atmel SAM3X8E (ARM Cortex-M3, 84 MHz, 96 KB SRAM, 512 KB Flash)\n"
            "Framework: Arduino SAM core\n"
            "- Headers: Arduino.h | Wire.h | Wire1.h | SPI.h\n"
            "- 4x HW UART: Serial(USB), Serial1(18/19), Serial2(16/17), Serial3(14/15)\n"
            "- GPIO: digitalRead/Write; analogRead 12-bit (0-4095); 3.3V ONLY — NOT 5V tolerant\n"
            "- NO WiFi/BT; DMA available for high-speed I/O\n"
            "- DAC: analogWrite(DAC0, val) and analogWrite(DAC1, val) (12-bit)\n"
            "- NO EEPROM — use DueFlashStorage or SD card\n"
            "- Default I2C (Wire): SDA=20, SCL=21 | Wire1: SDA1=70, SCL1=71\n"
            "- SPI: MOSI=75, MISO=74, SCK=76 | Common GPIO: D22-D53"
        ),
        "default_i2c": {"sda": 20, "scl": 21},
        "default_digital": [22, 23, 24, 25, 26],
    },
}

# Families for grouping in the selector
_MCU_FAMILIES = {
    "Espressif ESP32": ["esp32s3", "esp32", "esp32c3"],
    "Arduino AVR":     ["uno", "mega"],
    "STM32":           ["stm32f1", "stm32f4"],
    "RP2040":          ["pico", "picow"],
    "Arduino ARM":     ["due"],
}

def get_mcu_profile(mcu_key: str = None) -> dict:
    """Return the MCU profile dict for the given key (or 'esp32s3' default)."""
    if mcu_key is None:
        mcu_key = "esp32s3"
    return MCU_PROFILES.get(mcu_key, MCU_PROFILES["esp32s3"])


# ── Arduino-CLI board discovery ───────────────────────────────────────────────
import subprocess as _sp_boards
import json as _json_boards

@st.cache_data(ttl=120)
def get_arduino_boards_from_cli() -> list:
    """Run 'arduino-cli board listall --format json' → [{name, fqbn}].
    Returns empty list on failure (no arduino-cli, not installed, etc.)."""
    try:
        _r = _sp_boards.run(
            [_get_arduino_cli(), "board", "listall", "--format", "json"],
            capture_output=True, text=True, timeout=30,
        )
        if _r.returncode == 0 and _r.stdout.strip():
            _data = _json_boards.loads(_r.stdout)
            return [
                {"name": b.get("name", b.get("FQBN", "?")), "fqbn": b.get("fqbn", b.get("FQBN", ""))}
                for b in _data.get("boards", [])
                if b.get("fqbn") or b.get("FQBN")
            ]
    except Exception:
        pass
    return []


def get_arch_for_fqbn(fqbn: str, board_name: str = "") -> str:
    """Return architecture context string for a given FQBN.
    Matches MCU_PROFILES exactly, then by prefix, then returns a generic fallback."""
    # Exact FQBN match
    for _prof in MCU_PROFILES.values():
        if _prof["fqbn"] == fqbn:
            return _prof["arch"]
    # Prefix match  e.g. fqbn="esp32:esp32:esp32s3_psramocto"  → prefix "esp32:esp32"
    for _prof in MCU_PROFILES.values():
        _base = ":".join(_prof["fqbn"].split(":")[:2])
        if fqbn.startswith(_base):
            return _prof["arch"]
    # Generic fallback
    _pkg = fqbn.split(":")[0] if ":" in fqbn else fqbn
    return (
        f"Target Board: {board_name or fqbn}\n"
        f"FQBN: {fqbn}\n"
        f"Package/vendor: {_pkg}\n"
        f"Framework: Arduino\n"
        f"- Use standard Arduino.h APIs\n"
        f"- Wire.h for I2C, SPI.h for SPI, HardwareSerial for UART\n"
        f"- Adapt pin numbers to the board's pinout\n"
        f"- Serial.begin(115200) for debug\n"
        f"- Code must compile with: arduino-cli compile --fqbn {fqbn}"
    )


def generate_base_library_with_claude(
    lib_name: str,
    board_fqbn: str,
    board_name: str,
    mcu_arch: str,
    description: str = "",
) -> tuple:
    """Ask Claude to generate a complete Arduino HAL library (14 files).
    Returns (True, {rel_path: content_str}) or (False, error_str)."""
    import json as _jg
    _safe = re.sub(r"[^A-Za-z0-9_]", "_", lib_name).strip("_") or "myHAL"
    _desc = description or f"Hardware Abstraction Layer library for {board_name}"
    _client = anthropic.Anthropic(api_key=get_api_key())

    _prompt = f"""You are an expert embedded C++ developer. Generate a COMPLETE, compilable Arduino HAL library.

**Library Name:** {_safe}
**Description:** {_desc}
**Target Board:** {board_name}
**FQBN:** {board_fqbn}

**Platform Context:**
{mcu_arch}

Generate ALL 14 files below. Return ONLY a valid JSON object — no markdown fences, no explanation.
Keys = relative file paths. Values = full file content strings.

Files:
1. "library.properties"
2. "src/{_safe}.h"
3. "src/Node.h"
4. "src/Node.cpp"
5. "src/SensorNode.h"
6. "src/SensorNode.cpp"
7. "src/ActuatorNode.h"
8. "src/ActuatorNode.cpp"
9. "src/CommunicationNode.h"
10. "src/CommunicationNode.cpp"
11. "src/ControllerNode.h"
12. "src/ControllerNode.cpp"
13. "examples/HelloWorld/HelloWorld.ino"
14. "README.md"

**Rules:**
- library.properties: name={_safe}, version=1.0.0, author=medGPT, sentence={_desc}, paragraph=Arduino HAL library generated by medGPT, category=Other, url=, architectures=*
- All headers: #pragma once guard
- Node (abstract base): protected uint8_t _id; String _name; bool _initialized=false; pure-virtual: virtual bool init()=0; virtual void update()=0; virtual String getStatus()=0; public getter/setter helpers
- SensorNode extends Node: virtual float readValue()=0; virtual String getUnit()=0; virtual bool calibrate()
- ActuatorNode extends Node: virtual void setValue(float v)=0; virtual float getState()=0; virtual void enable()=0; virtual void disable()=0
- CommunicationNode extends Node: virtual bool send(const String& data)=0; virtual String receive()=0; virtual bool isConnected()=0
- ControllerNode extends Node: stores Node* _nodes[8]; uint8_t _nodeCount=0; void addNode(Node* n); void runAll(); bool init() overrides calling init on all nodes; void update() calls update on all; String getStatus() aggregates
- src/{_safe}.h: #pragma once + #include "Node.h" + #include "SensorNode.h" + #include "ActuatorNode.h" + #include "CommunicationNode.h" + #include "ControllerNode.h"
- HelloWorld.ino: concrete SensorNode subclass (e.g. a simple digital sensor) that compiles for {board_fqbn}; use correct pin numbers and Serial baud for this board
- README.md: brief description, install instructions, class hierarchy, quick example

Return the JSON object now:"""

    try:
        _resp = _client.messages.create(
            model="claude-sonnet-4-6",
            max_tokens=16000,
            messages=[{"role": "user", "content": _prompt}],
        )
        _raw = _resp.content[0].text.strip()
        # Strip optional markdown code fences
        if _raw.startswith("```"):
            _raw = re.sub(r"^```[^\n]*\n?", "", _raw)
            _raw = re.sub(r"\n?```$", "", _raw.strip())
        _files = _jg.loads(_raw)
        return True, _files
    except _jg.JSONDecodeError as _e:
        return False, f"JSON parse error: {_e}\n\nRaw snippet:\n{_raw[:600]}"
    except Exception as _e:
        return False, str(_e)


def save_generated_library(files_dict: dict, lib_name: str) -> tuple:
    """Save a dict of {rel_path: content} to ~/Arduino/libraries/{lib_name}/.
    Returns (lib_root_path, [saved_paths], error_str|None)."""
    _safe = re.sub(r"[^A-Za-z0-9_]", "_", lib_name).strip("_") or "myHAL"
    _lib_root = Path.home() / "Arduino" / "libraries" / _safe
    try:
        _lib_root.mkdir(parents=True, exist_ok=True)
        _saved = []
        for _rel, _content in files_dict.items():
            _full = _lib_root / _rel
            _full.parent.mkdir(parents=True, exist_ok=True)
            _full.write_text(_content, encoding="utf-8")
            _saved.append(str(_full))
        return _lib_root, _saved, None
    except Exception as _e:
        return _lib_root, [], str(_e)


# ─────────────────────────────────────────────────────────────────────────────

def get_api_key():
    """Return API key: session state → saved .key file → environment variable."""
    key = st.session_state.get("anthropic_api_key", "").strip()
    if key:
        return key
    # Try reading from persisted key file (do NOT set session_state here — widget already bound)
    key_file = Path(__file__).parent / ".hal_api_key"
    if key_file.exists():
        saved = key_file.read_text(encoding="utf-8").strip()
        if saved:
            return saved
    return os.getenv("ANTHROPIC_API_KEY", "")

def _save_api_key(key: str):
    """Persist API key to local .hal_api_key file."""
    key_file = Path(__file__).parent / ".hal_api_key"
    key_file.write_text(key.strip(), encoding="utf-8")



def main():
    st.set_page_config(
        page_title="Hardware Layer Generator",
        page_icon="⚡",
        layout="wide",
        initial_sidebar_state="expanded",
    )

    # ── CSS ────────────────────────────────────────────────────────────────────
    st.markdown("""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800&family=JetBrains+Mono:wght@400;500&display=swap');
    html,body,[class*="css"]{font-family:'Inter',sans-serif;}
    .stApp{background:#f0f4ff;color:#1e293b;}
    #MainMenu,footer,header{visibility:hidden;}
    [data-testid="stSidebar"]{background:linear-gradient(160deg,#4f46e5 0%,#7c3aed 100%);border-right:none;}
    [data-testid="stSidebar"] *{color:#fff !important;}
    [data-testid="stSidebar"] hr{border-color:rgba(255,255,255,.2) !important;}
    [data-testid="stSidebar"] input{background:rgba(255,255,255,.15) !important;border:1px solid rgba(255,255,255,.3) !important;border-radius:10px !important;color:#fff !important;font-family:'JetBrains Mono',monospace !important;font-size:.82rem !important;}
    [data-testid="stSidebar"] input::placeholder{color:rgba(255,255,255,.5) !important;}
    [data-testid="stSidebar"] input:focus{border-color:rgba(255,255,255,.7) !important;box-shadow:0 0 0 3px rgba(255,255,255,.2) !important;}
    [data-testid="stSidebar"] [data-testid="stSelectbox"]>div>div{background:rgba(255,255,255,.15) !important;border:1px solid rgba(255,255,255,.3) !important;border-radius:10px !important;color:#fff !important;}
    [data-testid="stSidebar"] [data-baseweb="select"] *{color:#fff !important;}
    [data-testid="stSidebar"] [data-testid="stCheckbox"] span{color:#fff !important;}
    .main .block-container{padding:1.5rem 2.5rem;max-width:1400px;}
    .hal-card{background:#fff;border:1px solid #e2e8f0;border-radius:14px;padding:1.25rem 1.5rem;margin-bottom:1rem;box-shadow:0 2px 8px rgba(79,70,229,.08);}
    .hal-card-title{font-size:.7rem;font-weight:700;text-transform:uppercase;letter-spacing:.1em;color:#94a3b8;margin-bottom:.75rem;padding-bottom:.5rem;border-bottom:1px solid #f1f5f9;}
    [data-testid="stBaseButton-primary"]{background:linear-gradient(135deg,#4f46e5,#7c3aed) !important;border:none !important;border-radius:10px !important;color:#fff !important;font-weight:600 !important;box-shadow:0 3px 12px rgba(79,70,229,.35) !important;transition:all .2s !important;}
    [data-testid="stBaseButton-primary"]:hover{box-shadow:0 6px 20px rgba(79,70,229,.55) !important;transform:translateY(-1px) !important;}
    [data-testid="stBaseButton-secondary"]{background:#fff !important;border:1.5px solid #e2e8f0 !important;border-radius:10px !important;color:#475569 !important;font-weight:500 !important;transition:all .2s !important;}
    [data-testid="stBaseButton-secondary"]:hover{border-color:#4f46e5 !important;color:#4f46e5 !important;background:#f5f3ff !important;}
    [data-testid="stTextInput"] input,[data-testid="stTextArea"] textarea{background:#fff !important;border:1.5px solid #e2e8f0 !important;border-radius:10px !important;color:#1e293b !important;font-family:'JetBrains Mono',monospace !important;}
    [data-testid="stTextInput"] input:focus,[data-testid="stTextArea"] textarea:focus{border-color:#4f46e5 !important;box-shadow:0 0 0 3px rgba(79,70,229,.12) !important;}
    [data-testid="stSelectbox"]>div>div{background:#fff !important;border:1.5px solid #e2e8f0 !important;border-radius:10px !important;color:#1e293b !important;}
    pre,code,.stCode{background:#1e1b4b !important;border:none !important;border-radius:10px !important;font-family:'JetBrains Mono',monospace !important;font-size:.82rem !important;}
    [data-testid="stAlert"]{border-radius:10px !important;border-left-width:4px !important;}
    [data-testid="stExpander"]{background:#fff !important;border:1.5px solid #e2e8f0 !important;border-radius:12px !important;box-shadow:0 2px 8px rgba(79,70,229,.06) !important;}
    [data-testid="stExpander"] summary{font-weight:600 !important;color:#1e293b !important;}
    [data-testid="stMetric"]{background:#fff;border:1.5px solid #e2e8f0;border-radius:12px;padding:14px 18px;box-shadow:0 2px 8px rgba(79,70,229,.06);}
    [data-testid="stMetricValue"]{color:#4f46e5 !important;font-weight:800 !important;}
    [data-testid="stMetricLabel"]{color:#94a3b8 !important;font-size:.75rem !important;text-transform:uppercase;letter-spacing:.06em;}
    hr{border-color:#e2e8f0 !important;}
    [data-testid="stTabs"] [data-baseweb="tab-list"]{background:#f1f5f9;border-radius:12px;padding:4px;border:1px solid #e2e8f0;gap:4px;}
    [data-testid="stTabs"] [data-baseweb="tab"]{background:transparent;border-radius:9px;color:#64748b;font-weight:500;padding:8px 18px;}
    [data-testid="stTabs"] [aria-selected="true"]{background:#fff !important;color:#4f46e5 !important;box-shadow:0 1px 4px rgba(79,70,229,.15) !important;font-weight:600 !important;}
    [data-testid="stFileUploader"]{background:#fff;border:2px dashed #c7d2fe;border-radius:14px;padding:1.2rem;}
    [data-testid="stFileUploader"]:hover{border-color:#4f46e5;background:#f5f3ff;}
    [data-testid="stDownloadButton"] button{background:#f0fdf4 !important;border:1.5px solid #bbf7d0 !important;border-radius:9px !important;color:#16a34a !important;font-size:.85rem !important;font-weight:500 !important;}
    [data-testid="stDownloadButton"] button:hover{background:#dcfce7 !important;border-color:#22c55e !important;}
    .step-bar{display:flex;gap:0;margin:.75rem 0 1rem;}
    .step{flex:1;padding:8px 4px;text-align:center;font-size:.7rem;font-weight:600;background:#f8fafc;color:#94a3b8;border:1.5px solid #e2e8f0;}
    .step:first-child{border-radius:10px 0 0 10px;}
    .step:last-child{border-radius:0 10px 10px 0;}
    .step.done{background:#f0fdf4;color:#16a34a;border-color:#86efac;}
    .step.active{background:#f5f3ff;color:#4f46e5;border-color:#a5b4fc;}
    .step.error{background:#fef2f2;color:#dc2626;border-color:#fca5a5;}
    .badge{display:inline-block;padding:3px 12px;border-radius:20px;font-size:.72rem;font-weight:600;text-transform:uppercase;letter-spacing:.06em;}
    .badge-sensor{background:#eff6ff;color:#2563eb;border:1.5px solid #bfdbfe;}
    .badge-actuator{background:#fff7ed;color:#ea580c;border:1.5px solid #fed7aa;}
    .badge-comm{background:#f0fdf4;color:#16a34a;border:1.5px solid #bbf7d0;}
    .badge-other{background:#faf5ff;color:#7c3aed;border:1.5px solid #ddd6fe;}
    ::-webkit-scrollbar{width:6px;height:6px;}
    ::-webkit-scrollbar-track{background:#f1f5f9;}
    ::-webkit-scrollbar-thumb{background:#c7d2fe;border-radius:4px;}
    ::-webkit-scrollbar-thumb:hover{background:#4f46e5;}
    </style>
    """, unsafe_allow_html=True)

    # ── Session state defaults ─────────────────────────────────────────────────
    # Pre-load saved API key BEFORE the widget is created (only if not already in state)
    if "anthropic_api_key" not in st.session_state:
        _kf = Path(__file__).parent / ".hal_api_key"
        if _kf.exists():
            _saved_key = _kf.read_text(encoding="utf-8").strip()
            if _saved_key:
                st.session_state["anthropic_api_key"] = _saved_key

    _defaults = {
        "hal_version":      1.1,
        "hal_mcu":          "esp32s3",
        "hal_port":         _get_default_port(),
        "hal_board":        "esp32:esp32:esp32s3",
        "pipeline_results": {},
        "single_toml":      "",
        "single_fname":     "",
    }
    for k, v in _defaults.items():
        if k not in st.session_state:
            st.session_state[k] = v

    # Pre-run: apply any pending port / lib-path / MCU-triggered FQBN sync
    # (must happen BEFORE widgets render so we don't hit "can't modify after instantiation")
    if "_apply_scanned_port" in st.session_state:
        st.session_state["hal_port"] = st.session_state.pop("_apply_scanned_port")
    if "_apply_browsed_lib" in st.session_state:
        st.session_state["hal_lib_path"] = st.session_state.pop("_apply_browsed_lib")
    if "_apply_mcu_fqbn" in st.session_state:
        st.session_state["hal_board"] = st.session_state.pop("_apply_mcu_fqbn")

    ver = st.session_state["hal_version"]

    # ── SIDEBAR ────────────────────────────────────────────────────────────────
    with st.sidebar:
        st.markdown("""
        <div style="text-align:center;padding:1.4rem 0 1rem">
          <div style="font-size:2.2rem">⚡</div>
          <div style="font-size:1.05rem;font-weight:800;color:#fff;letter-spacing:.02em">HARDWARE LAYER</div>
          <div style="font-size:.6rem;color:rgba(255,255,255,.6);letter-spacing:.18em;text-transform:uppercase;margin-top:2px">GENERATOR</div>
        </div>""", unsafe_allow_html=True)

        st.markdown('<div style="font-size:.7rem;font-weight:700;text-transform:uppercase;letter-spacing:.1em;color:#8b949e;margin-bottom:4px">🔑 Anthropic API Key</div>', unsafe_allow_html=True)
        st.text_input("", type="password", key="anthropic_api_key",
                      label_visibility="collapsed", placeholder="sk-ant-api03-...")
        api_key = get_api_key()
        # Auto-save when a new key is typed
        typed = st.session_state.get("anthropic_api_key", "").strip()
        if typed and typed.startswith("sk-"):
            _save_api_key(typed)
        if not api_key:
            st.error("⚠ API key required")
        else:
            key_file = (Path(__file__).parent / ".hal_api_key")
            saved_label = " 💾 Saved" if key_file.exists() else ""
            st.markdown(f'<div style="font-size:.72rem;color:rgba(255,255,255,.6);margin-top:-6px">✅ Key active{saved_label}</div>', unsafe_allow_html=True)

        st.divider()

        st.markdown('<div style="font-size:.7rem;font-weight:700;text-transform:uppercase;letter-spacing:.1em;color:#8b949e;margin-bottom:6px">📦 Library Version</div>', unsafe_allow_html=True)
        c1, c2, c3 = st.columns([4, 1, 1])
        with c1:
            st.markdown(f'<div style="font-size:1.8rem;font-weight:700;color:#58a6ff;line-height:1">v{ver:.1f}</div>', unsafe_allow_html=True)
        with c2:
            if st.button("➖", key="v_dn", use_container_width=True):
                st.session_state["hal_version"] = round(max(1.0, ver - 0.1), 1)
                st.rerun()
        with c3:
            if st.button("➕", key="v_up", use_container_width=True):
                st.session_state["hal_version"] = round(ver + 0.1, 1)
                st.rerun()

        st.markdown('<div style="margin-top:8px"></div>', unsafe_allow_html=True)
        if st.button("🚀 Bootstrap Library", use_container_width=True, type="primary"):
            with st.spinner("Installing framework files..."):
                ok, msg, files = bootstrap_medgpt_library(ver)
            if ok:
                st.success(f"✅ {len(files)} files installed to library v{ver:.1f}")
            else:
                st.error(msg)

        st.divider()

        # ── MCU / Board selector ──────────────────────────────────────────────
        st.markdown(
            '<div style="font-size:.7rem;font-weight:700;text-transform:uppercase;'
            'letter-spacing:.1em;color:#8b949e;margin-bottom:6px">🤖 Microcontroller</div>',
            unsafe_allow_html=True)

        # Source toggle: quick presets vs live arduino-cli list
        _bsrc = st.radio(
            "Board source", ["Quick Presets", "Arduino CLI"],
            horizontal=True, label_visibility="collapsed",
            key="hal_board_src",
        )

        _new_fqbn = st.session_state.get("hal_board", "esp32:esp32:esp32s3")
        _new_board_name = ""

        if _bsrc == "Quick Presets":
            # ── preset MCU_PROFILES dropdown ──
            _mcu_options   = []
            _mcu_labels    = {}
            for _fam, _keys in _MCU_FAMILIES.items():
                for _k in _keys:
                    _mcu_options.append(_k)
                    _mcu_labels[_k] = MCU_PROFILES[_k]["label"]

            _cur_mcu_idx = (
                _mcu_options.index(st.session_state.get("hal_mcu", "esp32s3"))
                if st.session_state.get("hal_mcu", "esp32s3") in _mcu_options else 0
            )
            _sel_mcu = st.selectbox(
                "MCU",
                options=_mcu_options,
                index=_cur_mcu_idx,
                format_func=lambda k: (
                    f"[ESP32]  {_mcu_labels[k]}"  if MCU_PROFILES[k]["family"] == "Espressif ESP32" else
                    f"[AVR]   {_mcu_labels[k]}"   if MCU_PROFILES[k]["family"] == "Arduino AVR" else
                    f"[STM32] {_mcu_labels[k]}"   if MCU_PROFILES[k]["family"] == "STM32" else
                    f"[RP2040]{_mcu_labels[k]}"   if MCU_PROFILES[k]["family"] == "RP2040" else
                    f"[ARM]   {_mcu_labels[k]}"
                ),
                key="hal_mcu",
                label_visibility="collapsed",
            )
            _mcu_prof_sb = MCU_PROFILES[_sel_mcu]
            _new_fqbn    = _mcu_prof_sb["fqbn"]
            _new_board_name = _mcu_prof_sb["label"]
            # arch card
            st.markdown(
                f'<div style="font-size:.68rem;color:rgba(255,255,255,.7);'
                f'background:rgba(255,255,255,.08);border-radius:8px;padding:6px 8px;'
                f'margin-bottom:4px;line-height:1.5">'
                f'<b>{_mcu_prof_sb["family"]}</b><br>'
                f'FQBN: <code style="color:#c4b5fd">{_new_fqbn}</code>'
                f'</div>',
                unsafe_allow_html=True)

        else:
            # ── arduino-cli board listall ──────────────────────────────────
            _cli_col1, _cli_col2 = st.columns([3, 1])
            with _cli_col2:
                st.markdown("<div style='margin-top:1.6rem'></div>", unsafe_allow_html=True)
                _do_load = st.button("🔄", key="load_cli_boards_btn",
                                     help="Load all installed boards from arduino-cli",
                                     use_container_width=True)
            with _cli_col1:
                _cli_search = st.text_input(
                    "Filter", placeholder="Search boards…",
                    key="cli_board_search", label_visibility="collapsed")

            if _do_load:
                with st.spinner("Loading boards from arduino-cli…"):
                    _loaded = get_arduino_boards_from_cli.clear()  # bust cache
                    _loaded = get_arduino_boards_from_cli()
                    st.session_state["cli_boards_cache"] = _loaded

            _cli_boards = st.session_state.get("cli_boards_cache", [])

            if not _cli_boards:
                st.info("Click 🔄 to load all installed boards from arduino-cli.")
                # fallback: show current fqbn
            else:
                _q = (_cli_search or "").lower()
                _filtered = [
                    b for b in _cli_boards
                    if not _q or _q in b["name"].lower() or _q in b["fqbn"].lower()
                ]
                if _filtered:
                    _fqbn_opts  = [b["fqbn"]  for b in _filtered]
                    _name_map   = {b["fqbn"]: b["name"] for b in _filtered}
                    _cur_f = st.session_state.get("hal_board", _fqbn_opts[0])
                    _cidx  = _fqbn_opts.index(_cur_f) if _cur_f in _fqbn_opts else 0
                    _sel_cli = st.selectbox(
                        "Board",
                        options=_fqbn_opts,
                        index=_cidx,
                        format_func=lambda f: f"{_name_map.get(f, f)}\n({f})",
                        key="cli_board_sel",
                        label_visibility="collapsed",
                    )
                    _new_fqbn    = _sel_cli
                    _new_board_name = _name_map.get(_sel_cli, _sel_cli)
                    st.markdown(
                        f'<div style="font-size:.68rem;color:rgba(255,255,255,.7);'
                        f'background:rgba(255,255,255,.08);border-radius:8px;'
                        f'padding:6px 8px;margin-bottom:4px;line-height:1.5">'
                        f'<b>{_new_board_name}</b><br>'
                        f'FQBN: <code style="color:#c4b5fd">{_new_fqbn}</code>'
                        f'</div>',
                        unsafe_allow_html=True)
                else:
                    st.warning("No boards match the filter.")

        # Sync FQBN into session when it changes
        if _new_fqbn and _new_fqbn != st.session_state.get("hal_board", ""):
            st.session_state["_apply_mcu_fqbn"] = _new_fqbn
            st.rerun()

        st.divider()

        st.markdown('<div style="font-size:.7rem;font-weight:700;text-transform:uppercase;letter-spacing:.1em;color:#8b949e;margin-bottom:6px">🔌 Upload Settings</div>', unsafe_allow_html=True)

        # Port row: text input + Scan button
        _prc1, _prc2 = st.columns([4, 1])
        with _prc1:
            st.text_input("Serial Port", key="hal_port", placeholder="COM3  or  /dev/ttyUSB0",
                          label_visibility="visible")
        with _prc2:
            st.markdown("<div style='margin-top:1.75rem'></div>", unsafe_allow_html=True)
            _do_scan = st.button("🔍", key="scan_ports_btn", use_container_width=True,
                                 help="Scan for connected boards via arduino-cli board list")

        if _do_scan:
            import subprocess as _sp_scan, json as _json_scan
            _cli_exe  = _get_arduino_cli()
            # {port_addr: {name, fqbn}}  — stores full board info per port
            _scan_map = {}
            _scan_err = ""
            try:
                _r = _sp_scan.run(
                    [_cli_exe, "board", "list", "--format", "json"],
                    capture_output=True, text=True, timeout=15,
                )
                if _r.returncode == 0 and _r.stdout.strip():
                    _bd = _json_scan.loads(_r.stdout)
                    # Shape A: list  [{address, matching_boards:[{name,fqbn}]}]
                    if isinstance(_bd, list):
                        for _item in _bd:
                            _addr = _item.get("address") or \
                                    (_item.get("port") or {}).get("address", "")
                            if not _addr:
                                continue
                            _mb = _item.get("matching_boards") or []
                            _bname = _mb[0].get("name", "")  if _mb else ""
                            _bfqbn = _mb[0].get("fqbn", "")  if _mb else ""
                            _scan_map[_addr] = {"name": _bname, "fqbn": _bfqbn}
                    # Shape B: dict  {detected_ports:[{port:{address}, matching_boards}]}
                    elif isinstance(_bd, dict):
                        for _item in _bd.get("detected_ports", []):
                            _addr = (_item.get("port") or {}).get("address", "")
                            if not _addr:
                                continue
                            _mb = _item.get("matching_boards") or []
                            _bname = _mb[0].get("name", "")  if _mb else ""
                            _bfqbn = _mb[0].get("fqbn", "")  if _mb else ""
                            _scan_map[_addr] = {"name": _bname, "fqbn": _bfqbn}
            except Exception:
                pass

            if not _scan_map:
                # Fallback: plain text (no board info, port only)
                try:
                    _r2 = _sp_scan.run(
                        [_cli_exe, "board", "list"],
                        capture_output=True, text=True, timeout=15,
                    )
                    for _ln in _r2.stdout.splitlines()[1:]:
                        _tok = _ln.split()
                        if _tok and ("COM" in _tok[0] or "/dev/" in _tok[0]):
                            _scan_map[_tok[0]] = {"name": "", "fqbn": ""}
                except Exception as _se:
                    _scan_err = str(_se)

            if _scan_map:
                st.session_state["_scanned_ports_map"] = _scan_map
                _first_port = next(iter(_scan_map))
                st.session_state["_apply_scanned_port"] = _first_port
                # Auto-set Board FQBN if detected board has one
                _first_fqbn = _scan_map[_first_port].get("fqbn", "")
                if _first_fqbn:
                    st.session_state["_apply_mcu_fqbn"] = _first_fqbn
                st.rerun()
            else:
                st.session_state["_scanned_ports_map"] = {}
                st.warning("No boards detected — check USB cable & drivers."
                           + (f"\n`{_scan_err}`" if _scan_err else ""))

        # Detected port pills (with board name + FQBN badge)
        _sport_map = st.session_state.get("_scanned_ports_map", {})
        if _sport_map:
            st.markdown(
                '<div style="font-size:.72rem;color:rgba(255,255,255,.65);'
                'margin:3px 0 4px">📡 Detected boards — click to select port:</div>',
                unsafe_allow_html=True)
            for _sp_addr, _sp_info in _sport_map.items():
                _active   = (_sp_addr == st.session_state.get("hal_port", ""))
                _sp_name  = _sp_info.get("name", "")
                _sp_fqbn  = _sp_info.get("fqbn", "")
                _btn_label = (
                    f"{'✅ ' if _active else '🔌 '}{_sp_addr}"
                    + (f"  ·  {_sp_name}" if _sp_name else "")
                )
                _btn_help  = (
                    f"Port: {_sp_addr}" +
                    (f"\nBoard: {_sp_name}" if _sp_name else "") +
                    (f"\nFQBN: {_sp_fqbn}"  if _sp_fqbn  else "")
                )
                if st.button(_btn_label, key=f"pick_port_{_sp_addr}",
                             use_container_width=True, help=_btn_help):
                    st.session_state["_apply_scanned_port"] = _sp_addr
                    if _sp_fqbn:
                        st.session_state["_apply_mcu_fqbn"] = _sp_fqbn
                    st.session_state["_scanned_ports_map"] = {}
                    st.rerun()

        # Board FQBN selectbox — MCU_PROFILES + CLI-loaded boards + current
        _fqbn_label_map = {}   # fqbn → display label
        for _pk, _pv in MCU_PROFILES.items():
            _fqbn_label_map[_pv["fqbn"]] = f"{_pv['label']}  ({_pv['fqbn']})"
        # Add arduino-cli loaded boards (from sidebar or create-tab cache)
        for _cb in st.session_state.get("cli_boards_cache", []) + \
                   st.session_state.get("cr_boards", []):
            _cf = _cb.get("fqbn", "")
            if _cf and _cf not in _fqbn_label_map:
                _fqbn_label_map[_cf] = f"{_cb.get('name',_cf)}  ({_cf})"
        # Add any auto-detected board from port scan
        for _sp_info in st.session_state.get("_scanned_ports_map", {}).values():
            _cf = _sp_info.get("fqbn", "")
            _cn = _sp_info.get("name", "")
            if _cf and _cf not in _fqbn_label_map:
                _fqbn_label_map[_cf] = f"{_cn or _cf}  ({_cf})  🔌 detected"
        _all_fqbns = list(_fqbn_label_map.keys())
        _cur_fqbn  = st.session_state.get("hal_board", _new_fqbn)
        if _cur_fqbn and _cur_fqbn not in _all_fqbns:
            _fqbn_label_map[_cur_fqbn] = _cur_fqbn
            _all_fqbns.insert(0, _cur_fqbn)
        _fqbn_idx = _all_fqbns.index(_cur_fqbn) if _cur_fqbn in _all_fqbns else 0
        st.selectbox(
            "Board FQBN",
            _all_fqbns,
            index=_fqbn_idx,
            format_func=lambda f: _fqbn_label_map.get(f, f),
            key="hal_board",
        )

        st.divider()

        default_lib = str(Path.home() / "Arduino" / "libraries" / f"medgpt_v{ver:.1f}" / "src")
        st.markdown('<div style="font-size:.7rem;font-weight:700;text-transform:uppercase;letter-spacing:.1em;color:#8b949e;margin-bottom:4px">📁 Library Path (src/)</div>', unsafe_allow_html=True)
        _lpc1, _lpc2 = st.columns([4, 1])
        with _lpc1:
            st.text_input("", value=default_lib, key="hal_lib_path", label_visibility="collapsed")
        with _lpc2:
            st.markdown("<div style='margin-top:.25rem'></div>", unsafe_allow_html=True)
            if st.button("📂", key="browse_lib_btn", use_container_width=True,
                         help="Browse for library src/ folder"):
                try:
                    import tkinter as _tk
                    from tkinter import filedialog as _fd
                    _root = _tk.Tk()
                    _root.withdraw()
                    _root.wm_attributes("-topmost", True)
                    _chosen = _fd.askdirectory(
                        title="Select library src/ folder",
                        initialdir=str(Path.home() / "Arduino" / "libraries")
                    )
                    _root.destroy()
                    if _chosen:
                        st.session_state["_apply_browsed_lib"] = _chosen
                        st.rerun()
                except Exception as _be:
                    st.error(f"Browse failed: {_be}")

        st.divider()

        if st.button("🗑 Clear All Results", use_container_width=True):
            st.session_state["pipeline_results"] = {}
            st.session_state["single_toml"] = ""
            st.session_state["single_fname"] = ""
            st.rerun()

    # Re-read session values after sidebar
    ver       = st.session_state["hal_version"]
    api_key   = get_api_key()
    port      = st.session_state.get("hal_port", _get_default_port())
    board     = st.session_state.get("hal_board", "esp32:esp32:esp32s3")
    lib_path  = st.session_state.get("hal_lib_path", "")
    _mcu_key  = st.session_state.get("hal_mcu", "esp32s3")
    _mcu_prof = get_mcu_profile(_mcu_key)
    # If user selected a CLI board, use arch derived from FQBN; else use profile arch
    _active_fqbn = st.session_state.get("hal_board", _mcu_prof["fqbn"])
    _cli_board_name = (
        next((b["name"] for b in st.session_state.get("cli_boards_cache", [])
              if b["fqbn"] == _active_fqbn), "") )
    if st.session_state.get("hal_board_src") == "Arduino CLI" and _cli_board_name:
        mcu_ctx = get_arch_for_fqbn(_active_fqbn, _cli_board_name)
        _mcu_label_display = _cli_board_name
    else:
        mcu_ctx = _mcu_prof["arch"]   # injected into every Claude prompt
        _mcu_label_display = _mcu_prof["label"]

    # ── HERO HEADER ────────────────────────────────────────────────────────────
    st.markdown(f"""
    <div style="background:linear-gradient(135deg,#fff,#f5f3ff);border:1px solid #e2e8f0;
                border-radius:16px;padding:1.4rem 2rem;margin-bottom:1.5rem;position:relative;overflow:hidden;">
      <div style="position:absolute;top:0;left:0;right:0;height:3px;
                  background:linear-gradient(90deg,#f43f5e,#f97316,#eab308,#22c55e,#3b82f6,#8b5cf6);"></div>
      <div style="display:flex;align-items:center;gap:1.2rem;flex-wrap:wrap">
        <div style="font-size:3rem;line-height:1">⚡</div>
        <div>
          <div style="font-size:1.7rem;font-weight:700;color:#1e293b">
            HARDWARE <span style="background:linear-gradient(90deg,#4f46e5,#7c3aed);
            -webkit-background-clip:text;-webkit-text-fill-color:transparent;">LAYER GENERATOR</span>
          </div>
          <div style="font-size:.85rem;color:#64748b;margin-top:3px">
            Upload INO files &nbsp;→&nbsp; Extract TOML &nbsp;→&nbsp; Generate C++ HAL
            &nbsp;→&nbsp; Library &nbsp;→&nbsp; Refine &nbsp;→&nbsp; Upload &nbsp;·&nbsp; v{ver:.1f}
          </div>
        </div>
        <div style="margin-left:auto;display:flex;gap:.6rem;flex-wrap:wrap;align-items:center">
          <span class="badge badge-sensor">AI-Powered</span>
          <span class="badge badge-comm">INO → HAL</span>
          <span class="badge badge-actuator">{_mcu_label_display}</span>
        </div>
      </div>
    </div>""", unsafe_allow_html=True)

    # ── PIPELINE HELPERS ───────────────────────────────────────────────────────
    def _parse_comp_type(toml_str):
        try:
            d = toml.loads(toml_str)
            return d.get("component", {}).get("type", "other").lower()
        except Exception:
            return "other"

    def _step_bar(steps):
        labels = [("toml", "1 · INO→TOML"), ("code", "2 · Gen Code"),
                  ("library", "3 · Library"), ("test", "4 · Test")]
        icons  = {"done": "✅", "active": "⟳", "error": "❌", "pending": "○"}
        html   = '<div class="step-bar">'
        for k, label in labels:
            s = steps.get(k, "pending")
            html += f'<div class="step {s}">{icons.get(s,"○")} {label}</div>'
        return html + "</div>"

    def _run_pipeline(fname, ino_content, ph):
        import re as _re
        comp = _re.sub(r'[^A-Za-z0-9]', '', Path(fname).stem)
        res = {
            "component_name": comp, "filename": fname,
            "toml": "", "header_code": "", "cpp_code": "", "test_code": "",
            "component_type": "other",
            "header_path": None, "cpp_path": None, "test_path": None,
            "steps": {"toml":"pending","code":"pending","library":"pending","test":"pending"},
            "errors": [], "done": False,
        }

        # Step 1 — INO → TOML
        res["steps"]["toml"] = "active"
        ph.info(f"⟳ **{comp}** · Step 1/4 — Extracting TOML...")
        try:
            toml_str = _ino_call_claude(api_key, ino_content, fname)
            valid, err = _ino_validate_toml(toml_str)
            if not valid:
                res["steps"]["toml"] = "error"
                res["errors"].append(f"TOML invalid: {err}")
                ph.error(f"❌ **{comp}** · TOML error: {err}")
                return res
            res["toml"] = toml_str
            res["component_type"] = _parse_comp_type(toml_str)
            res["steps"]["toml"] = "done"
        except Exception as ex:
            res["steps"]["toml"] = "error"
            res["errors"].append(f"INO→TOML: {ex}")
            ph.error(f"❌ **{comp}** · {ex}")
            return res

        # Step 2 — Generate .h + .cpp
        res["steps"]["code"] = "active"
        ph.info(f"⟳ **{comp}** · Step 2/4 — Generating .h and .cpp...")
        try:
            h_path, c_path, gen_msg = generate_code_objects_with_claude(
                comp, res["toml"], mcu_context=mcu_ctx)
            if not h_path:
                res["steps"]["code"] = "error"
                res["errors"].append(f"Code gen: {gen_msg}")
                ph.error(f"❌ **{comp}** · {gen_msg}")
                return res
            res["header_path"] = h_path
            res["cpp_path"]    = c_path
            res["header_code"] = Path(h_path).read_text(encoding="utf-8")
            res["cpp_code"]    = Path(c_path).read_text(encoding="utf-8")
            res["steps"]["code"] = "done"
        except Exception as ex:
            res["steps"]["code"] = "error"
            res["errors"].append(f"Code gen: {ex}")
            ph.error(f"❌ **{comp}** · {ex}")
            return res

        # Step 3 — Copy to Library
        res["steps"]["library"] = "active"
        ph.info(f"⟳ **{comp}** · Step 3/4 — Adding to library...")
        try:
            ok, lib_msg, _ = copy_to_makegpt_library(
                component_name=comp,
                component_type=res["component_type"],
                header_path=res["header_path"],
                cpp_path=res["cpp_path"],
                version=ver,
                toml_content=res["toml"],
                library_path=lib_path or None,
            )
            res["steps"]["library"] = "done" if ok else "error"
            if not ok:
                res["errors"].append(f"Library: {lib_msg}")
        except Exception as ex:
            res["steps"]["library"] = "error"
            res["errors"].append(f"Library: {ex}")

        # Step 4 — Generate Test
        res["steps"]["test"] = "active"
        ph.info(f"⟳ **{comp}** · Step 4/4 — Generating test sketch...")
        try:
            ok, test_or_err, config_str = generate_test_ino_code(
                comp, res["component_type"], ver,
                res["header_path"], toml_content=res["toml"],
                mcu_context=mcu_ctx
            )
            if ok:
                res["test_code"] = test_or_err
                t_path, _ = save_test_ino_to_workspace(comp, test_or_err, config_str or "",
                                                       library_src_path=lib_path)
                res["test_path"] = str(t_path) if t_path else None
                res["steps"]["test"] = "done"
            else:
                res["steps"]["test"] = "error"
                res["errors"].append(f"Test: {test_or_err}")
        except Exception as ex:
            res["steps"]["test"] = "error"
            res["errors"].append(f"Test: {ex}")

        res["done"] = not any(v == "error" for v in res["steps"].values())
        ph.empty()
        return res


    def _refine_component(comp_name, current_h, current_cpp, current_toml, request, ph):
        """Ask Claude to modify .h/.cpp based on user request. Returns (header_code, cpp_code, err)."""
        try:
            client = anthropic.Anthropic(api_key=api_key)
            prompt = (
                f"You are modifying an existing Arduino C++ HAL component called `{comp_name}`."
                f"\n\n**Target Platform:**\n{mcu_ctx}"
                f"\n\nAdapt any platform-specific code to match the target platform above."
                f"\n\nCurrent TOML config:\n```toml\n{current_toml}\n```"
                f"\n\nCurrent Header ({comp_name}.h):\n```cpp\n{current_h}\n```"
                f"\n\nCurrent Source ({comp_name}.cpp):\n```cpp\n{current_cpp}\n```"
                f"\n\nUser requested change:\n{request}"
                f"\n\nApply the requested change. Return ONLY the two files in this exact format:"
                f"\n\n=== HEADER ===\n```cpp\n[updated .h here]\n```"
                f"\n\n=== CPP ===\n```cpp\n[updated .cpp here]\n```"
            )
            msg = client.messages.create(
                model="claude-sonnet-4-6",
                max_tokens=8096,
                messages=[{"role": "user", "content": prompt}]
            )
            raw = msg.content[0].text
            import re as _re2
            h_match   = _re2.search(r'=== HEADER ===.*?```cpp\n(.*?)```', raw, _re2.DOTALL)
            cpp_match = _re2.search(r'=== CPP ===.*?```cpp\n(.*?)```', raw, _re2.DOTALL)
            if not h_match or not cpp_match:
                # Fallback: try raw code blocks
                blocks = _re2.findall(r'```(?:cpp|c\+\+)?\n(.*?)```', raw, _re2.DOTALL)
                if len(blocks) >= 2:
                    return blocks[0].strip(), blocks[1].strip(), None
                return None, None, "Could not parse Claude response into header + cpp."
            return h_match.group(1).strip(), cpp_match.group(1).strip(), None
        except Exception as ex:
            return None, None, str(ex)

    def _global_library_edit(request, all_components, ph):
        """Apply LLM change across every component in the library. Returns list of (name, ok, msg)."""
        results_list = []
        try:
            client = anthropic.Anthropic(api_key=api_key)
        except Exception as ex:
            return [(c.get("component_name","?"), False, str(ex)) for c in all_components]
        import re as _re3
        for i, res in enumerate(all_components):
            comp = res.get("component_name", "Unknown")
            ph.info(f"Global edit [{i+1}/{len(all_components)}]: {comp}...")
            try:
                h = res.get("header_code", "")
                cpp = res.get("cpp_code", "")
                prompt = (
                    f"You are globally modifying Arduino HAL component `{comp}`."
                    f"\n\n**Target Platform:**\n{mcu_ctx}"
                    f"\n\nHeader:\n```cpp\n{h}\n```"
                    f"\n\nSource:\n```cpp\n{cpp}\n```"
                    f"\n\nGlobal change to apply:\n{request}"
                    f"\n\nReturn ONLY:\n=== HEADER ===\n```cpp\n[header]\n```\n=== CPP ===\n```cpp\n[cpp]\n```"
                )
                msg = client.messages.create(
                    model="claude-sonnet-4-6", max_tokens=8096,
                    messages=[{"role": "user", "content": prompt}]
                )
                raw = msg.content[0].text
                h_m   = _re3.search(r'=== HEADER ===.*?```cpp\n(.*?)```', raw, _re3.DOTALL)
                cpp_m = _re3.search(r'=== CPP ===.*?```cpp\n(.*?)```', raw, _re3.DOTALL)
                if h_m and cpp_m:
                    new_h   = h_m.group(1).strip()
                    new_cpp = cpp_m.group(1).strip()
                    # Save back
                    if res.get("header_path"):
                        Path(res["header_path"]).write_text(new_h,   encoding="utf-8")
                        Path(res["cpp_path"]).write_text(new_cpp, encoding="utf-8")
                    res["header_code"] = new_h
                    res["cpp_code"]    = new_cpp
                    results_list.append((comp, True, "Updated"))
                else:
                    results_list.append((comp, False, "Parse error"))
            except Exception as ex:
                results_list.append((comp, False, str(ex)))
        ph.empty()
        return results_list

    # ── TABS — UPLOAD ──────────────────────────────────────────────────────────
    tab_batch, tab_single, tab_lib, tab_global, tab_create = st.tabs([
        "📦  Batch — Multiple INO / ZIP",
        "📄  Single INO File",
        "📚  Existing Library",
        "🌐  Global Library Edit",
        "🏗  Create Library",
    ])

    # ─── BATCH TAB ────────────────────────────────────────────────────────────
    with tab_batch:
        st.markdown("""
        <div class="hal-card">
          <div class="hal-card-title">📁 Upload Hardware INO Files</div>
          <p style="color:#8b949e;font-size:.9rem;margin:0">
            Drop multiple <code>.ino</code> files or a <code>.zip</code> folder.
            The full pipeline runs automatically for every component:
            <b>INO → TOML → .h/.cpp → Library → Test Sketch</b>.
          </p>
        </div>""", unsafe_allow_html=True)

        batch_files = st.file_uploader(
            "Drop files here",
            type=["ino", "zip"],
            accept_multiple_files=True,
            key="batch_uploader",
            label_visibility="collapsed",
        )

        ino_list = []
        if batch_files:
            import zipfile, io as _io
            for f in batch_files:
                raw = f.read()
                if f.name.lower().endswith(".zip"):
                    try:
                        zf = zipfile.ZipFile(_io.BytesIO(raw))
                        for zname in zf.namelist():
                            if zname.endswith(".ino") and "__MACOSX" not in zname:
                                ino_list.append((zname.split("/")[-1],
                                                 zf.read(zname).decode("utf-8", errors="replace")))
                    except Exception as ze:
                        st.error(f"ZIP error: {ze}")
                elif f.name.lower().endswith(".ino"):
                    ino_list.append((f.name, raw.decode("utf-8", errors="replace")))

        if ino_list:
            ic, bc = st.columns([4, 1])
            with ic:
                st.success(f"✅ {len(ino_list)} file(s): **{', '.join(n for n,_ in ino_list)}**")
            with bc:
                gen_all = st.button("⚡ Generate All", type="primary",
                                     use_container_width=True,
                                     disabled=not api_key, key="batch_gen")
            if gen_all:
                prog = st.progress(0, text="Starting...")
                ph   = st.empty()
                for i, (fn, code) in enumerate(ino_list):
                    r = _run_pipeline(fn, code, ph)
                    st.session_state["pipeline_results"][fn] = r
                    prog.progress((i + 1) / len(ino_list), text=f"Processed {i+1}/{len(ino_list)}: {fn}")
                ph.success("✅ All components processed!")
                st.rerun()

    # ─── SINGLE TAB ───────────────────────────────────────────────────────────
    with tab_single:
        st.markdown("""
        <div class="hal-card">
          <div class="hal-card-title">📄 Single INO File</div>
          <p style="color:#8b949e;font-size:.9rem;margin:0">
            Upload one <code>.ino</code> file. Review and optionally edit the extracted TOML
            before generating code.
          </p>
        </div>""", unsafe_allow_html=True)

        single_file = st.file_uploader(
            "Upload .ino", type=["ino"], key="single_uploader",
            label_visibility="collapsed",
        )

        if single_file:
            fname   = single_file.name
            content = single_file.read().decode("utf-8", errors="replace")
            if st.session_state.get("single_fname") != fname:
                st.session_state["single_fname"] = fname
                st.session_state["single_toml"]  = ""

            left, right = st.columns(2, gap="large")
            with left:
                st.markdown("**📥 INO Source**")
                preview = content if len(content) <= 4000 else content[:4000] + "\n… (truncated)"
                st.code(preview, language="cpp")

            with right:
                st.markdown("**📝 TOML Configuration**")
                if not st.session_state["single_toml"]:
                    st.info("Click **Extract TOML** to analyse the INO with Claude AI.")
                    if st.button("🔍 Extract TOML", type="primary",
                                  disabled=not api_key, key="extract_btn"):
                        with st.spinner("Analysing with Claude..."):
                            try:
                                ts = _ino_call_claude(api_key, content, fname)
                                st.session_state["single_toml"] = ts
                                st.rerun()
                            except Exception as ex:
                                st.error(f"❌ {ex}")
                else:
                    edited = st.text_area("", value=st.session_state["single_toml"],
                                           height=360, key="toml_editor",
                                           label_visibility="collapsed")
                    st.session_state["single_toml"] = edited
                    ca, cb = st.columns(2)
                    with ca:
                        if st.button("🔄 Re-extract", use_container_width=True, key="re_extract"):
                            st.session_state["single_toml"] = ""
                            st.rerun()
                    with cb:
                        gen_s = st.button("⚡ Generate Code", type="primary",
                                           use_container_width=True,
                                           disabled=not api_key, key="gen_single")
                    if gen_s:
                        ph = st.empty()
                        r  = _run_pipeline(fname, content, ph)
                        r["toml"] = st.session_state["single_toml"]
                        st.session_state["pipeline_results"][fname] = r
                        st.rerun()



    # ─── EXISTING LIBRARY TAB ────────────────────────────────────────────────
    with tab_lib:
        st.markdown("""
        <div class="hal-card">
          <div class="hal-card-title">📚 Existing Library Components</div>
          <p style="color:#64748b;font-size:.9rem;margin:0">
            Browse and edit <code>.h</code>/<code>.cpp</code> files already in your
            Arduino library. Refine code with AI, generate / re-generate tests,
            and upload directly to your board.
          </p>
        </div>""", unsafe_allow_html=True)

        # ── Library path selector row ────────────────────────────────────────
        _el_c1, _el_c2, _el_c3 = st.columns([5, 1, 1])
        with _el_c1:
            _lib_path_display = lib_path or str(
                Path.home() / "Arduino" / "libraries" / f"medgpt_v{ver:.1f}" / "src")
            _lib_input = st.text_input(
                "Library src/ path",
                value=_lib_path_display,
                key="lib_path_inline",
                placeholder="C:/Users/…/Arduino/libraries/medgpt_v1.1/src",
                label_visibility="collapsed",
            )
            # Sync inline input back to session state (next run picks it up)
            if _lib_input != st.session_state.get("hal_lib_path", ""):
                st.session_state["hal_lib_path"] = _lib_input
        with _el_c2:
            if st.button("📂 Browse", key="el_browse_btn", use_container_width=True,
                         help="Browse for library src/ folder"):
                try:
                    import tkinter as _tk2
                    from tkinter import filedialog as _fd2
                    _root2 = _tk2.Tk(); _root2.withdraw()
                    _root2.wm_attributes("-topmost", True)
                    _chosen2 = _fd2.askdirectory(
                        title="Select medgpt library src/ folder",
                        initialdir=str(Path.home() / "Arduino" / "libraries")
                    )
                    _root2.destroy()
                    if _chosen2:
                        st.session_state["_apply_browsed_lib"] = _chosen2
                        st.rerun()
                except Exception as _be2:
                    st.error(f"Browse error: {_be2}")
        with _el_c3:
            _do_lib_refresh = st.button("🔄 Reload", key="el_reload_btn",
                                         use_container_width=True, help="Rescan library folder")

        # Determine lib src path (use inline override if present)
        _lib_src = Path(st.session_state.get("hal_lib_path", _lib_path_display))

        # ── medgpt library validation ────────────────────────────────────────
        _MEDGPT_BASE = {
            "medgpt", "Node", "SensorNode", "ActuatorNode",
            "CommunicationNode", "ControllerNode", "NodeManager",
            "AutomationController",
        }
        _MEDGPT_SIGNATURES = {
            "medgpt.h", "Node.h", "SensorNode.h", "ActuatorNode.h",
            "CommunicationNode.h", "ControllerNode.h", "NodeManager.h",
        }

        def _is_medgpt_lib(path: Path) -> tuple:
            """Return (is_valid: bool, found_files: list, missing: list)."""
            if not path.exists():
                return False, [], list(_MEDGPT_SIGNATURES)
            present = {f.name for f in path.glob("*.h")}
            found   = [s for s in _MEDGPT_SIGNATURES if s in present]
            # Valid if ≥ 2 base headers found (covers partial bootstraps)
            return len(found) >= 2, found, [s for s in _MEDGPT_SIGNATURES if s not in present]

        if not _lib_src.exists():
            st.error(
                f"**Path not found:** `{_lib_src}`  \n"
                "Use the 📂 Browse button or run **🚀 Bootstrap Library** in the sidebar."
            )
        else:
            _lib_valid, _lib_found, _lib_missing = _is_medgpt_lib(_lib_src)
            if _lib_valid:
                st.success(
                    f"✅ **Valid medgpt library** at `{_lib_src}`  \n"
                    f"Base headers present: {', '.join(f'`{x}`' for x in _lib_found)}"
                )
            else:
                st.warning(
                    f"⚠️ **Not a medgpt library** — expected base headers not found in `{_lib_src}`  \n"
                    f"Missing: {', '.join(f'`{x}`' for x in _lib_missing[:4])}  \n"
                    "Run **🚀 Bootstrap Library** in the sidebar to install the framework."
                )

            # Scan for component .h files (skip base classes)
            _h_files = [f for f in sorted(_lib_src.glob("*.h"))
                        if f.stem not in _MEDGPT_BASE]

            if not _h_files:
                st.info(f"No component files found in `{_lib_src}`.  \n"
                        "Generate some components first or check the library path.")
            else:
                st.success(f"✅ Found **{len(_h_files)}** component(s) in `{_lib_src}`")

                # "Test All" top-level button
                ta_col1, ta_col2 = st.columns([5, 1])
                with ta_col2:
                    test_all_lib = st.button("🧪 Test All", type="primary",
                                              use_container_width=True, key="lib_test_all",
                                              disabled=not api_key)

                if test_all_lib:
                    ta_ph = st.empty()
                    ta_prog = st.progress(0, text="Running tests...")
                    ta_log = []
                    for _i, _hf in enumerate(_h_files):
                        _cn = _hf.stem
                        ta_ph.info(f"⟳ Testing **{_cn}** ({_i+1}/{len(_h_files)})...")
                        # Check if test .ino already exists
                        _base_dir = Path(__file__).resolve().parent
                        _test_ino = _base_dir / "workdirectory_v1" / "objects" / _cn / f"{_cn}.ino"
                        if not _test_ino.exists():
                            # Generate test first
                            _h_code = _hf.read_text(encoding="utf-8")
                            _ok_t, _tc, _cc = generate_test_ino_code(
                                _cn, "sensor", ver, str(_hf),
                                mcu_context=mcu_ctx)
                            if _ok_t:
                                save_test_ino_to_workspace(_cn, _tc, _cc or "",
                                                           library_src_path=str(_lib_src))
                        if _test_ino.exists():
                            _ok_u, _um, _ = compile_and_upload_arduino_cli(
                                ino_file_path=str(_test_ino),
                                port=port, board_fqbn=board, makegpt_version=ver)
                            ta_log.append(f"{'✅' if _ok_u else '❌'} {_cn}: {_um}")
                        else:
                            ta_log.append(f"⚠ {_cn}: no test sketch")
                        ta_prog.progress((_i+1)/len(_h_files))
                    ta_ph.success("✅ Test All complete")
                    with st.expander("📋 Test All Results"):
                        st.text("\n".join(ta_log))

                st.markdown("---")

                for _hf in _h_files:
                    _cn   = _hf.stem
                    _cf   = _lib_src / f"{_cn}.cpp"
                    _h_code   = _hf.read_text(encoding="utf-8")
                    _cpp_code = _cf.read_text(encoding="utf-8") if _cf.exists() else ""

                    with st.expander(f"📄  {_cn}", expanded=False):
                        # Code tabs
                        _lt1, _lt2, _lt3 = st.tabs(["📄 Header .h", "⚙️ Source .cpp", "✏️ Refine / Modify"])

                        with _lt1:
                            st.code(_h_code, language="cpp")
                            st.download_button(f"⬇ {_cn}.h", _h_code,
                                                file_name=f"{_cn}.h", mime="text/plain",
                                                key=f"lib_dl_h_{_cn}")

                        with _lt2:
                            st.code(_cpp_code or "— .cpp not found —", language="cpp")
                            if _cpp_code:
                                st.download_button(f"⬇ {_cn}.cpp", _cpp_code,
                                                    file_name=f"{_cn}.cpp", mime="text/plain",
                                                    key=f"lib_dl_cpp_{_cn}")

                        with _lt3:
                            st.markdown("""<div style="font-size:.8rem;color:#64748b;margin-bottom:.75rem">
                              Describe the change you want — Claude will modify the .h and .cpp files
                              and save directly to the library.
                            </div>""", unsafe_allow_html=True)

                            _lib_req = st.text_area(
                                "Change request:",
                                height=120,
                                placeholder=(
                                    "Examples:\n"
                                    "• Add a calibrate() method\n"
                                    "• Add error handling — return false if I2C fails\n"
                                    "• Add getTemperatureF() converting Celsius to Fahrenheit\n"
                                    "• Add Serial.println debug logging to every method"
                                ),
                                key=f"lib_ref_req_{_cn}",
                                label_visibility="collapsed",
                            )
                            _lr1, _lr2 = st.columns(2)
                            with _lr1:
                                _do_lib_refine = st.button(
                                    "🔧 Apply Modification", type="primary",
                                    key=f"lib_ref_btn_{_cn}",
                                    use_container_width=True,
                                    disabled=not api_key or not _lib_req.strip()
                                )
                            with _lr2:
                                _do_lib_test_gen = st.button(
                                    "🧪 Generate Test", type="secondary",
                                    key=f"lib_gen_test_{_cn}",
                                    use_container_width=True,
                                    disabled=not api_key
                                )

                            if _do_lib_refine and _lib_req.strip():
                                _rph = st.empty()
                                _rph.info(f"⟳ Refining **{_cn}** with Claude...")
                                _nh, _nc, _rerr = _refine_component(
                                    _cn, _h_code, _cpp_code, "", _lib_req, _rph)
                                _rph.empty()
                                if _rerr:
                                    st.error(f"❌ {_rerr}")
                                else:
                                    _hf.write_text(_nh, encoding="utf-8")
                                    if _cf.exists():
                                        _cf.write_text(_nc, encoding="utf-8")
                                    st.success(f"✅ **{_cn}** modified and saved to library!")
                                    st.rerun()

                            if _do_lib_test_gen:
                                with st.spinner(f"Generating test for {_cn}..."):
                                    _tok, _tc, _tcc = generate_test_ino_code(
                                        _cn, "sensor", ver, str(_hf),
                                        mcu_context=mcu_ctx)
                                if _tok:
                                    save_test_ino_to_workspace(_cn, _tc, _tcc or "",
                                                               library_src_path=str(_lib_src))
                                    st.success(f"✅ Test sketch generated for **{_cn}**! "
                                               f"Also saved to `examples/{_cn}/`")
                                    st.session_state[f"lib_test_ready_{_cn}"] = True
                                    st.rerun()
                                else:
                                    st.error(f"❌ Test generation failed: {_tc}")

                        # ── Upload & Test section ──────────────────────────────
                        st.markdown("""<div style="margin-top:1rem;padding-top:1rem;
                            border-top:1px solid #e2e8f0">
                          <div style="font-size:.7rem;font-weight:700;text-transform:uppercase;
                                      letter-spacing:.1em;color:#64748b;margin-bottom:.75rem">
                            🚀 Upload &amp; Test
                          </div>
                        </div>""", unsafe_allow_html=True)

                        _base_dir2    = Path(__file__).resolve().parent
                        _test_ino_dir = _base_dir2 / "workdirectory_v1" / "objects" / _cn
                        _test_ino_path = _test_ino_dir / f"{_cn}.ino"
                        _test_exists  = _test_ino_path.exists()

                        # Port / Board row (always shown)
                        _up1, _up2 = st.columns([3, 3])
                        with _up1:
                            _lp = st.text_input("Port", value=port,
                                                 key=f"lib_port_{_cn}", placeholder="COM3")
                        with _up2:
                            _lb = st.selectbox("Board", [
                                "esp32:esp32:esp32s3", "esp32:esp32:esp32",
                                "esp32:esp32:esp32c3", "esp32:esp32:esp32s2",
                            ], key=f"lib_board_{_cn}")

                        # ── Custom .ino uploader (always visible) ──────────────
                        st.markdown(
                            '<div style="font-size:.78rem;color:#64748b;margin:.4rem 0 .2rem">'
                            '📎 Upload your own <code>.ino</code> sketch '
                            '(or use AI to generate one below):</div>',
                            unsafe_allow_html=True)
                        _custom_ino_file = st.file_uploader(
                            "Upload .ino", type=["ino"],
                            key=f"custom_ino_{_cn}",
                            label_visibility="collapsed")
                        if _custom_ino_file is not None:
                            _test_ino_dir.mkdir(parents=True, exist_ok=True)
                            _test_ino_path.write_bytes(_custom_ino_file.read())
                            st.success(f"✅ Custom sketch saved → `{_test_ino_path.name}`")
                            st.rerun()

                        # Refresh after possible upload
                        _test_exists = _test_ino_path.exists()

                        if _test_exists:
                            # Show what sketch will be used
                            _ino_src = _test_ino_path.read_text(encoding="utf-8")
                            _show_ino = st.toggle(
                                f"📄 View test sketch  `{_cn}.ino`",
                                key=f"show_ino_{_cn}", value=False)
                            if _show_ino:
                                st.code(_ino_src, language="cpp")
                                _dc1, _dc2 = st.columns(2)
                                with _dc1:
                                    st.download_button(
                                        f"⬇ {_cn}.ino", _ino_src,
                                        file_name=f"{_cn}.ino", mime="text/plain",
                                        key=f"dl_ino_{_cn}")
                                with _dc2:
                                    if st.button("🗑 Delete sketch", key=f"del_ino_{_cn}",
                                                 help="Remove cached test sketch"):
                                        _test_ino_path.unlink(missing_ok=True)
                                        st.rerun()

                            # Test + Upload buttons
                            _tb1, _tb2, _tb3 = st.columns([3, 1, 1])
                            with _tb2:
                                _do_test_only = st.button(
                                    "🧪 Test", type="secondary",
                                    key=f"lib_test_{_cn}", use_container_width=True)
                            with _tb3:
                                _do_upload_only = st.button(
                                    "📤 Upload", type="primary",
                                    key=f"lib_upload_{_cn}", use_container_width=True)

                            def _run_cli(_ino, _port, _board, _spin_msg):
                                _log = []
                                def _cb(k, m): _log.append(str(m))
                                with st.spinner(_spin_msg):
                                    _ok, _msg, _ = compile_and_upload_arduino_cli(
                                        ino_file_path=str(_ino),
                                        port=_port, board_fqbn=_board,
                                        makegpt_version=ver,
                                        progress_callback=_cb)
                                return _ok, _msg, _log

                            if _do_test_only:
                                _ok2, _msg2, _ul2 = _run_cli(
                                    _test_ino_path, _lp, _lb,
                                    f"Compiling & testing {_cn}...")
                                if _ok2:
                                    st.success(f"✅ **{_cn}** compiled & running on board!")
                                else:
                                    st.error(f"❌ {_msg2}")
                                if _ul2:
                                    with st.expander("📋 Build Log"):
                                        st.text("\n".join(_ul2))

                            if _do_upload_only:
                                _ok3, _msg3, _ul3 = _run_cli(
                                    _test_ino_path, _lp, _lb,
                                    f"Compiling & uploading {_cn}...")
                                if _ok3:
                                    st.success(f"✅ **{_cn}** uploaded successfully!")
                                else:
                                    st.error(f"❌ {_msg3}")
                                if _ul3:
                                    with st.expander("📋 Build Log"):
                                        st.text("\n".join(_ul3))

                        else:
                            # No sketch yet — offer 1-click AI generation
                            st.info(
                                "**No test sketch yet.**  \n"
                                "Click **⚡ Generate & Test** — Claude will write an `.ino` "
                                "sketch from the component header and immediately compile it.  \n"
                                "Or upload your own `.ino` using the uploader above.")

                            _ga1, _ga2 = st.columns(2)
                            with _ga1:
                                _do_gen_test = st.button(
                                    "⚡ Generate & Test", type="primary",
                                    key=f"lib_gen_test_auto_{_cn}",
                                    use_container_width=True,
                                    disabled=not api_key)
                            with _ga2:
                                _do_gen_upload = st.button(
                                    "⚡ Generate & Upload", type="secondary",
                                    key=f"lib_gen_upload_auto_{_cn}",
                                    use_container_width=True,
                                    disabled=not api_key)

                            for _auto_action, _action_label in [
                                (_do_gen_test,   "test"),
                                (_do_gen_upload, "upload"),
                            ]:
                                if not _auto_action:
                                    continue
                                _rph2 = st.empty()
                                _rph2.info(f"⟳ Generating test sketch for **{_cn}** with Claude...")
                                _tok2, _tc2, _tcc2 = generate_test_ino_code(
                                    _cn, "sensor", ver, str(_hf),
                                    mcu_context=mcu_ctx)
                                if not _tok2:
                                    _rph2.empty()
                                    st.error(f"❌ Test generation failed: {_tc2}")
                                else:
                                    save_test_ino_to_workspace(_cn, _tc2, _tcc2 or "",
                                                               library_src_path=str(_lib_src))
                                    _rph2.success(
                                        f"✅ Test sketch generated for **{_cn}** "
                                        f"→ also saved to `examples/{_cn}/`")
                                    # Now compile / upload
                                    if _test_ino_path.exists():
                                        _log4 = []
                                        def _cb4(k, m): _log4.append(str(m))
                                        _spin = (f"Compiling & testing {_cn}..."
                                                 if _action_label == "test"
                                                 else f"Compiling & uploading {_cn}...")
                                        with st.spinner(_spin):
                                            _ok4, _msg4, _ = compile_and_upload_arduino_cli(
                                                ino_file_path=str(_test_ino_path),
                                                port=_lp, board_fqbn=_lb,
                                                makegpt_version=ver,
                                                progress_callback=_cb4)
                                        if _ok4:
                                            st.success(f"✅ **{_cn}** {_action_label} succeeded!")
                                        else:
                                            st.error(f"❌ {_msg4}")
                                        if _log4:
                                            with st.expander("📋 Build Log"):
                                                st.text("\n".join(_log4))
                                    st.rerun()

    # ─── GLOBAL LIBRARY EDIT TAB ─────────────────────────────────────────────
    with tab_global:
        st.markdown("""
        <div class="hal-card">
          <div class="hal-card-title">🌐 Global Library Edit with AI</div>
          <p style="color:#64748b;font-size:.9rem;margin:0">
            Describe a change to apply across <b>all generated components</b> at once.
            Claude will modify every component's <code>.h</code> and <code>.cpp</code>
            files and update the library automatically.
          </p>
        </div>""", unsafe_allow_html=True)

        existing = list(st.session_state.get("pipeline_results", {}).values())
        if not existing:
            st.info("⚠ No components generated yet. Run the pipeline first, then come back here.")
        else:
            st.success(f"✅ {len(existing)} component(s) in session: "
                       f"**{', '.join(r.get('component_name','?') for r in existing)}**")

            global_request = st.text_area(
                "Describe the global change to apply to ALL components:",
                height=140,
                placeholder=(
                    "Examples:\n"
                    "• Add a getStatus() method that returns a string summary\n"
                    "• Add #pragma once header guard to all headers\n"
                    "• Rename 'init' to 'begin' across all components\n"
                    "• Add error logging via Serial.println to every method"
                ),
                key="global_edit_request",
            )
            if st.button("🤖 Apply to All Components", type="primary",
                          disabled=not api_key or not global_request.strip(),
                          key="global_apply_btn"):
                g_ph = st.empty()
                g_results = _global_library_edit(global_request, existing, g_ph)
                ok_count  = sum(1 for _, ok, _ in g_results if ok)
                st.success(f"✅ Updated {ok_count}/{len(g_results)} components")
                for name, ok, msg in g_results:
                    if ok:
                        st.markdown(f"✅ **{name}** — {msg}")
                    else:
                        st.error(f"❌ **{name}** — {msg}")
                if ok_count:
                    st.info("💡 Results updated in session. Scroll down to see changes.")
                    st.rerun()

    # ─── CREATE LIBRARY TAB ────────────────────────────────────────────────────
    with tab_create:
        st.markdown("""
        <div class="hal-card">
          <div class="hal-card-title">🏗 Create a New HAL Library from Scratch</div>
          <p style="color:#8b949e;font-size:.9rem;margin:0">
            Pick any installed Arduino board → name your library → Claude generates the complete
            HAL skeleton (Node, SensorNode, ActuatorNode, CommunicationNode, ControllerNode +
            examples + README) fully adapted to your target microcontroller.
          </p>
        </div>""", unsafe_allow_html=True)

        # ── STEP 1 — Board selection ───────────────────────────────────────────
        st.markdown("""<div style="font-size:.75rem;font-weight:700;text-transform:uppercase;
            letter-spacing:.08em;color:#6366f1;margin:1rem 0 .5rem">
            ① Select Target Board</div>""", unsafe_allow_html=True)

        _cr_col_load, _cr_col_search = st.columns([1, 3])
        with _cr_col_load:
            _cr_load = st.button("🔄 Load Boards", key="cr_load_boards",
                                 help="Fetch all installed boards from arduino-cli",
                                 use_container_width=True)
        with _cr_col_search:
            _cr_search = st.text_input("Search", placeholder="Filter by name or FQBN…",
                                       key="cr_board_search", label_visibility="collapsed")

        if _cr_load:
            with st.spinner("Running `arduino-cli board listall`…"):
                get_arduino_boards_from_cli.clear()
                _cr_boards_raw = get_arduino_boards_from_cli()
                st.session_state["cr_boards"] = _cr_boards_raw
            if _cr_boards_raw:
                st.success(f"✅ Found {len(_cr_boards_raw)} boards")
            else:
                st.warning("No boards found — make sure arduino-cli is installed and board packages are added.")

        _cr_boards = st.session_state.get("cr_boards", [])

        if not _cr_boards:
            # Fallback: offer MCU_PROFILES as quick start
            st.info("ℹ️ Click **Load Boards** to fetch all installed boards, or choose a quick preset below.")
            _cr_preset_opts = list(MCU_PROFILES.keys())
            _cr_preset_sel  = st.selectbox(
                "Quick preset board",
                _cr_preset_opts,
                format_func=lambda k: f"{MCU_PROFILES[k]['label']} ({MCU_PROFILES[k]['fqbn']})",
                key="cr_preset_board",
            )
            _cr_fqbn       = MCU_PROFILES[_cr_preset_sel]["fqbn"]
            _cr_board_name = MCU_PROFILES[_cr_preset_sel]["label"]
            _cr_arch       = MCU_PROFILES[_cr_preset_sel]["arch"]
        else:
            _q2 = (_cr_search or "").lower()
            _cr_filtered = [b for b in _cr_boards
                            if not _q2 or _q2 in b["name"].lower() or _q2 in b["fqbn"].lower()]
            if not _cr_filtered:
                st.warning("No boards match the filter.")
                _cr_filtered = _cr_boards  # show all as fallback

            _cr_fqbn_opts = [b["fqbn"] for b in _cr_filtered]
            _cr_name_map  = {b["fqbn"]: b["name"] for b in _cr_filtered}

            _cr_sel_fqbn = st.selectbox(
                "Board",
                _cr_fqbn_opts,
                format_func=lambda f: f"{_cr_name_map.get(f, f)}   —   {f}",
                key="cr_board_sel",
                label_visibility="collapsed",
            )
            _cr_fqbn       = _cr_sel_fqbn
            _cr_board_name = _cr_name_map.get(_cr_sel_fqbn, _cr_sel_fqbn)
            _cr_arch       = get_arch_for_fqbn(_cr_fqbn, _cr_board_name)

        # Show selected board info
        st.markdown(
            f'<div style="background:#f0fdf4;border:1px solid #86efac;border-radius:8px;'
            f'padding:8px 12px;font-size:.8rem;margin:.5rem 0 1rem">'
            f'✅ <b>{_cr_board_name}</b> &nbsp;·&nbsp; <code>{_cr_fqbn}</code></div>',
            unsafe_allow_html=True)

        # ── STEP 2 — Library details ───────────────────────────────────────────
        st.markdown("""<div style="font-size:.75rem;font-weight:700;text-transform:uppercase;
            letter-spacing:.08em;color:#6366f1;margin:1rem 0 .5rem">
            ② Library Details</div>""", unsafe_allow_html=True)

        _cr_c1, _cr_c2 = st.columns([2, 3])
        with _cr_c1:
            _cr_lib_name = st.text_input(
                "Library Name *",
                placeholder="e.g.  myHAL  or  robotSensors",
                key="cr_lib_name",
                help="Will become the folder name under ~/Arduino/libraries/",
            )
            _safe_cr_name = re.sub(r"[^A-Za-z0-9_]", "_", _cr_lib_name).strip("_")
            if _cr_lib_name and _safe_cr_name != _cr_lib_name:
                st.caption(f"Will be saved as: `{_safe_cr_name}`")
        with _cr_c2:
            _cr_lib_desc = st.text_input(
                "Description",
                placeholder="e.g.  HAL for robot sensor suite",
                key="cr_lib_desc",
            )

        # ── STEP 3 — Generate ─────────────────────────────────────────────────
        st.markdown("""<div style="font-size:.75rem;font-weight:700;text-transform:uppercase;
            letter-spacing:.08em;color:#6366f1;margin:1rem 0 .5rem">
            ③ Generate & Install</div>""", unsafe_allow_html=True)

        _gen_disabled = not (_cr_lib_name and _cr_lib_name.strip() and api_key)
        _gen_hint = (
            "Enter a library name above" if not _cr_lib_name else
            "Add your Anthropic API key in the sidebar" if not api_key else ""
        )

        _do_generate = st.button(
            "✨ Generate Base Library with AI",
            type="primary",
            key="cr_gen_btn",
            disabled=_gen_disabled,
            help=_gen_hint or "Claude will generate 14 files: headers, sources, examples, README",
            use_container_width=False,
        )

        if _do_generate:
            _gen_ph = st.empty()
            _gen_ph.info("⟳ Claude is generating your library (this may take 20–40 seconds)…")
            _gen_prog = st.progress(0, text="Sending prompt to Claude…")

            _gen_ok, _gen_result = generate_base_library_with_claude(
                lib_name    = _cr_lib_name.strip(),
                board_fqbn  = _cr_fqbn,
                board_name  = _cr_board_name,
                mcu_arch    = _cr_arch,
                description = (_cr_lib_desc or "").strip(),
            )
            _gen_prog.progress(60, text="Processing Claude response…")

            if not _gen_ok:
                _gen_ph.empty()
                _gen_prog.empty()
                st.error(f"❌ Generation failed: {_gen_result}")
            else:
                _gen_prog.progress(100, text="Done!")
                _gen_ph.success(f"✅ Claude generated {len(_gen_result)} files for **{_safe_cr_name}**!")
                st.session_state["cr_generated_files"]  = _gen_result
                st.session_state["cr_generated_libname"] = _cr_lib_name.strip()
                st.session_state["cr_generated_fqbn"]   = _cr_fqbn
                st.rerun()

        # ── Show generated files ───────────────────────────────────────────────
        _gen_files   = st.session_state.get("cr_generated_files", {})
        _gen_libname = st.session_state.get("cr_generated_libname", "")
        _gen_libfqbn = st.session_state.get("cr_generated_fqbn", "")

        if _gen_files:
            st.markdown("""<div style="font-size:.75rem;font-weight:700;text-transform:uppercase;
                letter-spacing:.08em;color:#6366f1;margin:1.2rem 0 .5rem">
                📁 Generated File Tree</div>""", unsafe_allow_html=True)

            _gen_safe = re.sub(r"[^A-Za-z0-9_]", "_", _gen_libname).strip("_")
            st.markdown(
                f'<div style="background:#eff6ff;border:1px solid #93c5fd;border-radius:8px;'
                f'padding:10px 14px;font-size:.82rem;margin-bottom:.8rem">'
                f'📦 <b>{_gen_safe}</b> &nbsp;·&nbsp; '
                f'<code>{_gen_libfqbn}</code> &nbsp;·&nbsp; '
                f'{len(_gen_files)} files generated</div>',
                unsafe_allow_html=True)

            _sorted_paths = sorted(_gen_files.keys())
            for _fp in _sorted_paths:
                _content = _gen_files[_fp]
                _ext = Path(_fp).suffix.lower()
                _lang = "cpp" if _ext in (".h", ".cpp", ".ino") else \
                        "toml" if _ext == ".toml" else \
                        "ini" if _fp == "library.properties" else "markdown"
                with st.expander(f"📄 `{_fp}`  ({len(_content)} chars)", expanded=False):
                    st.code(_content, language=_lang)
                    st.download_button(
                        f"⬇ Download {Path(_fp).name}",
                        data=_content.encode("utf-8"),
                        file_name=Path(_fp).name,
                        mime="text/plain",
                        key=f"cr_dl_{_fp.replace('/','_').replace('.','_')}",
                    )

            st.divider()

            _inst_col1, _inst_col2, _inst_col3 = st.columns([2, 2, 1])
            with _inst_col1:
                _do_install = st.button(
                    "💾 Install to Arduino Libraries",
                    type="primary", key="cr_install_btn", use_container_width=True,
                )
            with _inst_col2:
                _do_clear_gen = st.button(
                    "🗑 Clear & Start Over",
                    key="cr_clear_btn", use_container_width=True,
                )
            with _inst_col3:
                import io as _io_cr, zipfile as _zf_cr
                _zip_buf = _io_cr.BytesIO()
                with _zf_cr.ZipFile(_zip_buf, "w", _zf_cr.ZIP_DEFLATED) as _zf:
                    for _fp, _fc in _gen_files.items():
                        _zf.writestr(f"{_gen_safe}/{_fp}", _fc)
                _zip_buf.seek(0)
                st.download_button(
                    "📦 ZIP",
                    data=_zip_buf,
                    file_name=f"{_gen_safe}.zip",
                    mime="application/zip",
                    key="cr_zip_btn",
                    use_container_width=True,
                )

            if _do_clear_gen:
                for _k in ["cr_generated_files", "cr_generated_libname", "cr_generated_fqbn"]:
                    st.session_state.pop(_k, None)
                st.rerun()

            if _do_install:
                _lib_root, _saved, _err = save_generated_library(_gen_files, _gen_libname)
                if _err:
                    st.error(f"❌ Install failed: {_err}")
                else:
                    _lib_src_path = _lib_root / "src"
                    st.session_state["hal_lib_path"] = str(_lib_src_path)
                    st.success(
                        f"✅ **{_gen_safe}** installed to `{_lib_root}`  "
                        f"({len(_saved)} files)\n\n"
                        f"📌 Library path auto-set to `{_lib_src_path}`  \n"
                        f"Switch to the **📦 Batch** or **📄 Single INO** tab to start adding components!"
                    )
                    st.balloons()

    # ── RESULTS ────────────────────────────────────────────────────────────────
    results = st.session_state.get("pipeline_results", {})
    if not results:
        st.markdown("""
        <div style="text-align:center;padding:3rem 0 2rem;color:#484f58">
          <div style="font-size:3rem">📭</div>
          <div style="font-size:1rem;margin-top:.5rem">No components yet</div>
          <div style="font-size:.8rem;margin-top:.3rem">Upload INO files above to get started</div>
        </div>""", unsafe_allow_html=True)
        return

    st.divider()
    total = len(results)
    done  = sum(1 for r in results.values() if r.get("done"))
    _mc1, _mc2, _mc3, _mc4, _mc5 = st.columns([2,2,2,2,2])
    _mc1.metric("📦 Components", total)
    _mc2.metric("✅ Successful", done)
    _mc3.metric("❌ Errors", total - done)
    _mc4.metric("📚 Library", f"v{ver:.1f}")
    with _mc5:
        st.markdown("<div style='margin-top:8px'></div>", unsafe_allow_html=True)
        if st.button("🧪 Test All", type="primary",
                      use_container_width=True, key="test_all_btn",
                      disabled=not api_key):
            _ta_ph = st.empty()
            _ta_log = []
            _items = list(results.values())
            _ta_prog = st.progress(0, text="Running all tests...")
            for _ti, _tr in enumerate(_items):
                _tc_name = _tr.get("component_name", "?")
                _ta_ph.info(f"⟳ Testing **{_tc_name}** ({_ti+1}/{len(_items)})...")
                _tp = _tr.get("test_path")
                if not _tp:
                    # Try to generate test
                    if _tr.get("header_path"):
                        _tok, _tcode, _tcc = generate_test_ino_code(
                            _tc_name, _tr.get("component_type","sensor"),
                            ver, _tr["header_path"], toml_content=_tr.get("toml",""),
                            mcu_context=mcu_ctx)
                        if _tok:
                            _saved_tp, _ = save_test_ino_to_workspace(
                                _tc_name, _tcode, _tcc or "",
                                library_src_path=lib_path)
                            _tp = str(_saved_tp) if _saved_tp else None
                            _tr["test_path"] = _tp
                            _tr["test_code"] = _tcode
                if _tp:
                    _tok2, _tm2, _ = compile_and_upload_arduino_cli(
                        ino_file_path=_tp, port=port, board_fqbn=board,
                        makegpt_version=ver)
                    _ta_log.append(f"{'✅' if _tok2 else '❌'} {_tc_name}: {_tm2}")
                else:
                    _ta_log.append(f"⚠ {_tc_name}: no test sketch")
                _ta_prog.progress((_ti+1)/len(_items))
            _ta_ph.success("✅ All tests complete!")
            with st.expander("📋 Test All Results", expanded=True):
                st.text("\n".join(_ta_log))

    st.markdown("### 🔧 Generated Components")

    for fname, res in results.items():
        comp  = res.get("component_name", fname)
        ctype = res.get("component_type", "other")
        icon  = "✅" if res.get("done") else "❌"
        badge = {"sensor":"badge-sensor","actuator":"badge-actuator",
                 "communication":"badge-comm","controller":"badge-comm"}.get(ctype, "badge-other")

        with st.expander(f"{icon}  {comp}", expanded=True):
            st.markdown(res.get("steps") and
                        __import__("builtins").__dict__.get("_sb") or
                        _step_bar(res.get("steps", {})), unsafe_allow_html=True)

            st.markdown(
                f'<span class="badge {badge}">{ctype}</span> '
                f'<span style="color:#484f58;font-size:.8rem;margin-left:8px">{fname}</span>',
                unsafe_allow_html=True
            )

            for err in res.get("errors", []):
                st.warning(f"⚠ {err}")

            t_toml, t_h, t_cpp, t_test = st.tabs(
                ["📋 TOML", "📄 .h Header", "⚙️ .cpp Source", "🧪 Test .ino"]
            )
            with t_toml:
                st.code(res.get("toml") or "— not generated —", language="toml")
            with t_h:
                h = res.get("header_code", "")
                st.code(h or "— not generated —", language="cpp")
                if h:
                    st.download_button(f"⬇ {comp}.h", h,
                                        file_name=f"{comp}.h", mime="text/plain",
                                        key=f"dl_h_{comp}")
            with t_cpp:
                c = res.get("cpp_code", "")
                st.code(c or "— not generated —", language="cpp")
                if c:
                    st.download_button(f"⬇ {comp}.cpp", c,
                                        file_name=f"{comp}.cpp", mime="text/plain",
                                        key=f"dl_cpp_{comp}")
            with t_test:
                t = res.get("test_code", "")
                st.code(t or "— not generated —", language="cpp")
                if t:
                    st.download_button(f"⬇ {comp}_test.ino", t,
                                        file_name=f"{comp}_test.ino", mime="text/plain",
                                        key=f"dl_ino_{comp}")

            # Upload & Test
            st.markdown("""<div style="margin-top:1rem;padding-top:1rem;border-top:1px solid #30363d">
              <div style="font-size:.7rem;font-weight:700;text-transform:uppercase;
                          letter-spacing:.1em;color:#8b949e;margin-bottom:.75rem">
                🚀 Upload & Test
              </div>
            </div>""", unsafe_allow_html=True)

            pc1, pc2, pc3 = st.columns([3, 2, 1])
            with pc1:
                up_port = st.text_input("Serial Port", value=port,
                                         key=f"p_{comp}", placeholder="COM3")
            with pc2:
                up_board = st.selectbox("Board", [
                    "esp32:esp32:esp32s3","esp32:esp32:esp32",
                    "esp32:esp32:esp32c3","esp32:esp32:esp32s2",
                ], key=f"b_{comp}")
            with pc3:
                st.markdown("<div style='margin-top:1.6rem'></div>", unsafe_allow_html=True)
                do_upload = st.button("📤 Upload", type="primary",
                                       key=f"up_{comp}", use_container_width=True,
                                       disabled=not bool(res.get("test_path")))

            if do_upload and res.get("test_path"):
                build_log = []
                def _cb(kind, msg): build_log.append(str(msg))
                with st.spinner(f"Compiling & uploading {comp}..."):
                    ok, msg, _ = compile_and_upload_arduino_cli(
                        ino_file_path=res["test_path"],
                        port=up_port,
                        board_fqbn=up_board,
                        progress_callback=_cb,
                        makegpt_version=ver,
                    )
                if ok:
                    st.success(f"✅ {comp} uploaded!")
                else:
                    st.error(f"❌ Upload failed: {msg}")
                if build_log:
                    with st.expander("📋 Build Log"):
                        st.text("\n".join(build_log))



            st.markdown("""<div style="margin-top:1rem;padding-top:1rem;border-top:1px solid #e2e8f0">
              <div style="font-size:.7rem;font-weight:700;text-transform:uppercase;
                          letter-spacing:.1em;color:#94a3b8;margin-bottom:.75rem">
                ✏️ Refine / Modify Component
              </div>
            </div>""", unsafe_allow_html=True)

            ref_request = st.text_area(
                "Describe what to add, change or fix:",
                height=110,
                placeholder=(
                    "Examples:\n"
                    "• Add a calibrate() method that reads 10 samples and averages them\n"
                    "• Add error handling — return false if I2C fails\n"
                    "• Change sampling rate from 100ms to 50ms\n"
                    "• Add a getTemperatureF() that converts Celsius to Fahrenheit"
                ),
                key=f"refine_req_{comp}",
            )
            if st.button("🔧 Apply Refinement", type="primary",
                          key=f"refine_btn_{comp}",
                          disabled=not api_key or not ref_request.strip()):
                r_ph = st.empty()
                r_ph.info(f"⟳ Asking Claude to refine **{comp}**...")
                new_h, new_cpp, r_err = _refine_component(
                    comp,
                    res.get("header_code", ""),
                    res.get("cpp_code", ""),
                    res.get("toml", ""),
                    ref_request,
                    r_ph,
                )
                r_ph.empty()
                if r_err:
                    st.error(f"❌ Refinement failed: {r_err}")
                else:
                    # Save refined files
                    if res.get("header_path"):
                        Path(res["header_path"]).write_text(new_h,   encoding="utf-8")
                        Path(res["cpp_path"]).write_text(new_cpp, encoding="utf-8")
                    # Update session results
                    res["header_code"] = new_h
                    res["cpp_code"]    = new_cpp
                    # Also copy to library
                    if res.get("header_path"):
                        try:
                            copy_to_makegpt_library(
                                component_name=comp,
                                component_type=res.get("component_type","other"),
                                header_path=res["header_path"],
                                cpp_path=res["cpp_path"],
                                version=ver,
                                toml_content=res.get("toml",""),
                                library_path=lib_path or None,
                            )
                        except Exception:
                            pass
                    st.success(f"✅ **{comp}** refined and library updated!")
                    st.rerun()
    # Footer
    st.markdown("""
    <div style="text-align:center;padding:2.5rem 0 1rem;color:#484f58;font-size:.75rem">
      ⚡ Hardware Layer Generator &nbsp;·&nbsp; ESP32-S3 Arduino HAL &nbsp;·&nbsp; Powered by Claude AI
    </div>""", unsafe_allow_html=True)


if __name__ == "__main__":
    main()
