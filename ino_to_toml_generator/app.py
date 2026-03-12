import os
import re
import streamlit as st
import anthropic
try:
    import tomllib          # Python 3.11+
except ImportError:
    import tomli as tomllib  # backport for Python 3.10
import io

# ─── Page config ────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="INO → TOML Converter",
    page_icon="⚙️",
    layout="wide",
)

st.title("⚙️ Arduino INO → TOML Converter")
st.caption("Upload a `.ino` sketch — Claude analyses it and generates a structured TOML config.")

# ─── Constants ──────────────────────────────────────────────────────────────
TOML_EXAMPLE = """\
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

SYSTEM_PROMPT = f"""\
You are an embedded-systems expert and code analyser.

Your job is to read Arduino `.ino` source code and produce a TOML configuration \
file that precisely captures every important detail of the sketch.

## Output rules
- Output ONLY valid TOML — no markdown fences, no prose, no comments outside TOML.
- Follow this exact section layout (add extra keys as needed, never omit a section):

{TOML_EXAMPLE}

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


# ─── Helpers ────────────────────────────────────────────────────────────────

def extract_toml_block(text: str) -> str:
    """Strip any accidental markdown fences Claude might add."""
    # Remove ```toml ... ``` or ``` ... ```
    text = re.sub(r"^```(?:toml)?\s*\n", "", text.strip(), flags=re.MULTILINE)
    text = re.sub(r"\n```\s*$", "", text.strip(), flags=re.MULTILINE)
    return text.strip()


def validate_toml(toml_text: str) -> tuple[bool, str]:
    """Return (is_valid, error_message)."""
    try:
        tomllib.loads(toml_text)
        return True, ""
    except tomllib.TOMLDecodeError as e:
        return False, str(e)


def call_claude(api_key: str, ino_code: str, filename: str) -> str:
    """Call Claude and return the raw TOML string."""
    client = anthropic.Anthropic(api_key=api_key)
    message = client.messages.create(
        model="claude-sonnet-4-6",
        max_tokens=4096,
        system=SYSTEM_PROMPT,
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
    return extract_toml_block(raw)


# ─── Sidebar – settings ─────────────────────────────────────────────────────
with st.sidebar:
    st.header("Settings")

    api_key = st.text_input(
        "Anthropic API Key",
        value=os.environ.get("ANTHROPIC_API_KEY", ""),
        type="password",
        help="Your key is used only for this request and never stored.",
    )

    st.divider()
    st.subheader("Save options")
    save_path = st.text_input(
        "Save directory (optional)",
        placeholder="/path/to/output",
        help="Leave blank to only download. The TOML will be saved as <sketch_name>.toml",
    )

    st.divider()
    st.subheader("TOML structure reference")
    with st.expander("Show example TOML"):
        st.code(TOML_EXAMPLE, language="toml")


# ─── Main area ──────────────────────────────────────────────────────────────
uploaded = st.file_uploader(
    "Upload your `.ino` sketch",
    type=["ino"],
    help="Only Arduino `.ino` files are accepted.",
)

if uploaded:
    ino_bytes = uploaded.read()
    ino_code = ino_bytes.decode("utf-8", errors="replace")
    fname = uploaded.name
    stem = os.path.splitext(fname)[0]

    # Clear stale TOML whenever a different file is uploaded
    file_id = f"{fname}_{len(ino_bytes)}"
    if st.session_state.get("_current_file_id") != file_id:
        st.session_state["_current_file_id"] = file_id
        for key in ("toml_text", "toml_stem"):
            st.session_state.pop(key, None)

    col_left, col_right = st.columns(2)

    with col_left:
        st.subheader(f"Source: `{fname}`")
        st.code(ino_code, language="cpp", line_numbers=True)

    with col_right:
        st.subheader("Generated TOML")

        generate_btn = st.button("Generate TOML ✨", type="primary", use_container_width=True)

        if generate_btn:
            if not api_key:
                st.error("Please enter your Anthropic API Key in the sidebar.")
            else:
                with st.spinner("Claude is analysing the sketch…"):
                    try:
                        toml_text = call_claude(api_key, ino_code, fname)
                        st.session_state["toml_text"] = toml_text
                        st.session_state["toml_stem"] = stem
                    except anthropic.AuthenticationError:
                        st.error("Invalid API key. Please check and try again.")
                    except anthropic.APIConnectionError as e:
                        st.error(f"Connection error: {e}")
                    except Exception as e:
                        st.error(f"Unexpected error: {e}")

        # ── Display result if available ──────────────────────────────────
        if "toml_text" in st.session_state:
            toml_text = st.session_state["toml_text"]
            toml_stem = st.session_state["toml_stem"]
            toml_filename = f"{toml_stem}.toml"

            # Validate
            is_valid, err = validate_toml(toml_text)
            if is_valid:
                st.success("Valid TOML generated successfully.")
            else:
                st.warning(f"TOML parse warning: {err}")

            # Show editable text area so user can tweak before saving
            edited_toml = st.text_area(
                "Edit before saving (optional)",
                value=toml_text,
                height=480,
                key="toml_editor",
            )

            # Re-validate if edited
            is_valid_edit, err_edit = validate_toml(edited_toml)
            if not is_valid_edit:
                st.error(f"Current TOML has errors: {err_edit}")

            st.divider()

            # ── Download button ──────────────────────────────────────────
            st.download_button(
                label=f"⬇ Download `{toml_filename}`",
                data=edited_toml.encode("utf-8"),
                file_name=toml_filename,
                mime="application/toml",
                use_container_width=True,
            )

            # ── Save to path button ──────────────────────────────────────
            if save_path:
                save_btn = st.button(
                    f"💾 Save to `{save_path}`",
                    use_container_width=True,
                    disabled=not is_valid_edit,
                )
                if save_btn:
                    try:
                        os.makedirs(save_path, exist_ok=True)
                        full_path = os.path.join(save_path, toml_filename)
                        with open(full_path, "w", encoding="utf-8") as f:
                            f.write(edited_toml)
                        st.success(f"Saved to `{full_path}`")
                    except OSError as e:
                        st.error(f"Could not save file: {e}")
            else:
                st.info("Enter a save directory in the sidebar to also save locally.")

else:
    st.info("Upload a `.ino` file above to get started.")
