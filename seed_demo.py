"""
Demo seed script — run once from the Equipment Manager folder:
    python seed_demo.py
"""
import os, sys
from datetime import datetime, timezone, timedelta

# ── Bootstrap Flask app ────────────────────────────────────────────────────
sys.path.insert(0, os.path.dirname(__file__))
from app import create_app
from app.models import db, Item, ItemCategory

app = create_app('development')


# ── Helpers ────────────────────────────────────────────────────────────────
import re

def slugify(text):
    text = text.lower().strip()
    text = re.sub(r'[^\w\s-]', '', text)
    text = re.sub(r'[\s_-]+', '-', text)
    return text

def unique_slug(base):
    slug = slugify(base)
    n, candidate = 1, slug
    while Item.query.filter_by(slug=candidate).first():
        candidate = f'{slug}-{n}'
        n += 1
    return candidate

def get_cat(name):
    c = ItemCategory.query.filter_by(name=name).first()
    if not c:
        raise RuntimeError(f'Category not found: {name}')
    return c

def add_item(**kwargs):
    if Item.query.filter_by(name=kwargs['name']).first():
        print(f'  ⚠  Skipping (already exists): {kwargs["name"]}')
        return
    slug = unique_slug(kwargs['name'])
    item = Item(slug=slug, **kwargs)
    db.session.add(item)
    print(f'  ✓  Added: {kwargs["name"]}')


# ══════════════════════════════════════════════════════════════════════════
# SEED DATA
# ══════════════════════════════════════════════════════════════════════════
with app.app_context():

    # ── SENSORS ───────────────────────────────────────────────────────────
    sensors_cat = get_cat('Sensors')

    add_item(
        name='E18-D80NK Proximity Sensor',
        description='Adjustable infrared obstacle/proximity sensor, 3–80 cm range. '
                    'NPN normally-open output. Great for line-following robots and obstacle avoidance.',
        category_id=sensors_cat.id,
        item_type='loanable',
        location='Sensor Shelf A1',
        status='available',
        quantity_total=6,
        quantity_available=6,
        manufacturer='Generic',
        model_number='E18-D80NK',
        external_docs_url='https://www.makerguides.com/e18-d80nk-ir-sensor-arduino/',
        documentation="""## E18-D80NK Infrared Proximity Sensor

**Type:** Diffuse-reflective infrared sensor
**Range:** 3 – 80 cm (adjustable via potentiometer on back)
**Output:** Digital NPN (LOW when object detected)
**Supply Voltage:** 5V
**Current Draw:** ~25 mA

### Pinout
| Wire Color | Function |
|------------|----------|
| Brown | VCC (5V) |
| Blue | GND |
| Black | Signal OUT (NPN, active LOW) |

### Wiring to Arduino
- Brown → 5V
- Blue → GND
- Black → Digital pin (use INPUT_PULLUP)

### Adjusting range
Turn the small potentiometer on the back of the sensor clockwise to increase range, counter-clockwise to decrease.

### Notes
- Output goes **LOW** when an object is detected (active LOW)
- Sunlight and shiny/dark surfaces can affect readings
- Works great for obstacle avoidance on mobile robots
""",
        code_examples="""// E18-D80NK Proximity Sensor — Arduino Example

const int SENSOR_PIN = 2;  // Connect black wire here

void setup() {
  pinMode(SENSOR_PIN, INPUT_PULLUP);
  Serial.begin(9600);
}

void loop() {
  int state = digitalRead(SENSOR_PIN);

  if (state == LOW) {
    // Object detected (signal is active LOW)
    Serial.println("Object detected!");
  } else {
    Serial.println("Clear");
  }

  delay(100);
}""",
    )

    add_item(
        name='VL6180X Time-of-Flight Sensor',
        description='ST VL6180X ToF ranging sensor with ambient light sensing. '
                    'I2C interface, 0–10 cm precise range, 3.3V. Works great with Arduino and Raspberry Pi.',
        category_id=sensors_cat.id,
        item_type='loanable',
        location='Sensor Shelf A1',
        status='available',
        quantity_total=4,
        quantity_available=4,
        manufacturer='Adafruit / ST Microelectronics',
        model_number='VL6180X',
        external_docs_url='https://learn.adafruit.com/adafruit-vl6180x-time-of-flight-micro-lidar-distance-sensor-breakout',
        documentation="""## VL6180X Time-of-Flight Distance Sensor

**Interface:** I2C (default address 0x29)
**Range:** 0 – 100 mm (precise), up to ~200 mm (less accurate)
**Supply Voltage:** 2.6V – 3.0V (3.3V with onboard regulator on breakout)
**Extra Features:** Ambient light sensor (ALS)

### Pinout (Adafruit breakout)
| Pin | Function |
|-----|----------|
| VIN | 3.3V or 5V |
| GND | Ground |
| SDA | I2C Data |
| SCL | I2C Clock |
| GPIO | Interrupt (optional) |
| SHDN | Shutdown (active LOW) |

### Wiring to Arduino Uno
- VIN → 3.3V
- GND → GND
- SDA → A4
- SCL → A5

### Library
Install **Adafruit_VL6180X** from the Arduino Library Manager.

### Notes
- Measures using laser ranging — not affected by target color or reflectivity
- Best for short-range precise measurement (conveyor detection, liquid level, etc.)
- Multiple sensors on same I2C bus need the SHDN pin to change addresses
""",
        code_examples="""// VL6180X ToF Sensor — Arduino Example
// Requires: Adafruit VL6180X library (install via Library Manager)

#include <Wire.h>
#include "Adafruit_VL6180X.h"

Adafruit_VL6180X vl = Adafruit_VL6180X();

void setup() {
  Serial.begin(9600);
  Serial.println("VL6180X Test");

  if (!vl.begin()) {
    Serial.println("Failed to find sensor. Check wiring!");
    while (1);
  }
  Serial.println("Sensor found!");
}

void loop() {
  uint8_t range = vl.readRange();
  uint8_t status = vl.readRangeStatus();

  if (status == VL6180X_ERROR_NONE) {
    Serial.print("Range: ");
    Serial.print(range);
    Serial.println(" mm");
  } else {
    Serial.println("Range error");
  }

  // Ambient light
  float lux = vl.readLux(VL6180X_ALS_GAIN_5);
  Serial.print("Lux: ");
  Serial.println(lux);

  delay(500);
}""",
    )

    add_item(
        name='GP2Y0A21YK0F IR Distance Sensor',
        description='Sharp analog infrared distance sensor, 10–80 cm range. '
                    'Analog voltage output proportional to distance. No library needed.',
        category_id=sensors_cat.id,
        item_type='loanable',
        location='Sensor Shelf A1',
        status='available',
        quantity_total=8,
        quantity_available=8,
        manufacturer='Sharp',
        model_number='GP2Y0A21YK0F',
        external_docs_url='https://global.sharp/products/device/lineup/data/pdf/datasheet/gp2y0a21yk_e.pdf',
        documentation="""## Sharp GP2Y0A21YK0F IR Distance Sensor

**Type:** Analog infrared distance sensor
**Range:** 10 – 80 cm
**Output:** Analog voltage (non-linear — see chart below)
**Supply Voltage:** 4.5V – 5.5V
**Current Draw:** ~30 mA

### Pinout (3-pin JST connector)
| Wire | Function |
|------|----------|
| Red | VCC (5V) |
| Black | GND |
| Yellow/White | Signal (Analog) |

### Important: Output is non-linear
The voltage output does NOT scale linearly with distance. Use the formula or lookup table from the datasheet. A capacitor (100µF) across VCC/GND reduces noise.

### Approximate voltage → distance
| Voltage | Distance |
|---------|----------|
| 2.5V | ~10 cm |
| 1.4V | ~20 cm |
| 0.8V | ~40 cm |
| 0.6V | ~80 cm |

### Notes
- Add a 100µF capacitor between VCC and GND near the sensor
- Average multiple readings to reduce noise
- Does not work well on black/very dark surfaces
""",
        code_examples="""// Sharp GP2Y0A21YK0F IR Sensor — Arduino Example

const int IR_PIN = A0;

void setup() {
  Serial.begin(9600);
}

void loop() {
  // Average 10 readings to reduce noise
  long sum = 0;
  for (int i = 0; i < 10; i++) {
    sum += analogRead(IR_PIN);
    delay(2);
  }
  float avgRaw = sum / 10.0;

  // Convert ADC value to voltage
  float voltage = avgRaw * (5.0 / 1023.0);

  // Approximate distance in cm using Sharp's curve
  // This formula works for 10-80cm range
  float distance = 27.728 * pow(voltage, -1.2045);

  Serial.print("Voltage: "); Serial.print(voltage); Serial.print("V  ");
  Serial.print("Distance: "); Serial.print(distance); Serial.println(" cm");

  delay(200);
}""",
    )

    add_item(
        name='HC-SR04 Ultrasonic Sensor',
        description='Popular ultrasonic ranging module, 2–400 cm range. '
                    '5V, two digital pins (Trig + Echo). Extremely common in maker projects.',
        category_id=sensors_cat.id,
        item_type='loanable',
        location='Sensor Shelf A2',
        status='available',
        quantity_total=12,
        quantity_available=12,
        manufacturer='Generic',
        model_number='HC-SR04',
        external_docs_url='https://www.sparkfun.com/products/15569',
        documentation="""## HC-SR04 Ultrasonic Distance Sensor

**Range:** 2 – 400 cm
**Accuracy:** ±3 mm
**Supply Voltage:** 5V
**Interface:** 2 digital pins (Trig + Echo)

### Pinout
| Pin | Function |
|-----|----------|
| VCC | 5V |
| GND | Ground |
| Trig | Trigger pulse (OUTPUT from Arduino) |
| Echo | Echo response (INPUT to Arduino) |

### How it works
1. Arduino sends a 10µs HIGH pulse on Trig
2. Sensor emits 8 ultrasonic pulses at 40 kHz
3. Echo pin goes HIGH for the duration the sound takes to return
4. Distance = (pulse duration × speed of sound) / 2

### Notes
- Minimum range is 2 cm — closer objects won't register
- Objects at steep angles may not reflect back
- Works poorly with soft/fabric surfaces
- Use `pulseIn()` with a timeout to avoid hanging
""",
        code_examples="""// HC-SR04 Ultrasonic Sensor — Arduino Example

const int TRIG_PIN = 9;
const int ECHO_PIN = 10;

void setup() {
  Serial.begin(9600);
  pinMode(TRIG_PIN, OUTPUT);
  pinMode(ECHO_PIN, INPUT);
}

float getDistance() {
  // Send trigger pulse
  digitalWrite(TRIG_PIN, LOW);
  delayMicroseconds(2);
  digitalWrite(TRIG_PIN, HIGH);
  delayMicroseconds(10);
  digitalWrite(TRIG_PIN, LOW);

  // Read echo (timeout after 30ms = ~5m max)
  long duration = pulseIn(ECHO_PIN, HIGH, 30000);

  if (duration == 0) return -1;  // No echo received

  // Speed of sound = 343 m/s = 0.0343 cm/µs
  // Divide by 2 for round trip
  return duration * 0.0343 / 2.0;
}

void loop() {
  float dist = getDistance();

  if (dist < 0) {
    Serial.println("Out of range");
  } else {
    Serial.print("Distance: ");
    Serial.print(dist);
    Serial.println(" cm");
  }

  delay(200);
}""",
    )


    # ── MICROCONTROLLERS ──────────────────────────────────────────────────
    mcu_cat = get_cat('Microcontrollers & SBCs')

    mcus = [
        dict(
            name='Arduino Uno R3',
            description='The classic Arduino. ATmega328P, 14 digital I/O, 6 analog inputs, 5V logic, USB-B. '
                        'The most beginner-friendly board in the lab.',
            manufacturer='Arduino',
            model_number='A000066',
            quantity_total=10,
            external_docs_url='https://docs.arduino.cc/hardware/uno-rev3/',
            documentation="""## Arduino Uno R3

**Microcontroller:** ATmega328P
**Operating Voltage:** 5V
**Digital I/O Pins:** 14 (6 PWM)
**Analog Inputs:** 6
**Flash Memory:** 32 KB
**SRAM:** 2 KB
**Clock Speed:** 16 MHz
**USB:** USB-B (standard Arduino USB cable)

### Pinout highlights
- Pins 3, 5, 6, 9, 10, 11 → PWM (`analogWrite`)
- Pins A0–A5 → Analog input (also usable as digital)
- Pin 13 → Built-in LED
- Pins 0/1 → Serial TX/RX (avoid using if using Serial monitor)
- Pins 10–13 → SPI, Pins A4/A5 → I2C

### Getting Started
1. Install [Arduino IDE](https://www.arduino.cc/en/software)
2. Connect via USB-B cable
3. Tools → Board → Arduino Uno
4. Tools → Port → select your port
5. Upload Blink example to test
""",
            code_examples="""// Arduino Uno — Blink + Serial Hello World

void setup() {
  pinMode(LED_BUILTIN, OUTPUT);  // Pin 13
  Serial.begin(9600);
  Serial.println("Hello from Arduino Uno!");
}

void loop() {
  digitalWrite(LED_BUILTIN, HIGH);
  Serial.println("LED ON");
  delay(500);

  digitalWrite(LED_BUILTIN, LOW);
  Serial.println("LED OFF");
  delay(500);
}""",
        ),
        dict(
            name='Arduino Mega 2560',
            description='Larger Arduino with ATmega2560. 54 digital I/O, 16 analog inputs, 4 hardware serial ports. '
                        'Ideal for complex projects needing lots of pins.',
            manufacturer='Arduino',
            model_number='A000067',
            quantity_total=4,
            external_docs_url='https://docs.arduino.cc/hardware/mega-2560/',
            documentation="""## Arduino Mega 2560

**Microcontroller:** ATmega2560
**Operating Voltage:** 5V
**Digital I/O Pins:** 54 (15 PWM)
**Analog Inputs:** 16
**Flash Memory:** 256 KB
**SRAM:** 8 KB
**Clock Speed:** 16 MHz
**Hardware Serial:** 4 ports (Serial, Serial1, Serial2, Serial3)

### When to use the Mega over the Uno
- Need more than 14 digital pins
- Driving many servos simultaneously
- Need multiple hardware serial ports (GPS + Bluetooth + Serial monitor)
- Large programs that exceed Uno's 32KB flash

### Pinout highlights
- Pins 2–13, 44–46 → PWM
- Pins A0–A15 → Analog input
- Pins 0/1, 19/18, 17/16, 15/14 → Serial 0/1/2/3
- Pins 50–52 → SPI, Pins 20/21 → I2C
""",
            code_examples="""// Arduino Mega — Multi-Serial Example
// Receive from Serial1 (pins 19/18), echo to USB Serial

void setup() {
  Serial.begin(9600);    // USB to computer
  Serial1.begin(9600);   // Hardware serial 1 (pins 18/19)
  Serial.println("Mega ready. Waiting for Serial1 data...");
}

void loop() {
  if (Serial1.available()) {
    char c = Serial1.read();
    Serial.print("Received: ");
    Serial.println(c);
  }
}""",
        ),
        dict(
            name='Arduino Nano',
            description='Compact Arduino on a breadboard-friendly DIP form factor. ATmega328P, same as Uno but tiny. '
                        'Mini-USB connector.',
            manufacturer='Arduino',
            model_number='A000005',
            quantity_total=15,
            external_docs_url='https://docs.arduino.cc/hardware/nano/',
            documentation="""## Arduino Nano

**Microcontroller:** ATmega328P
**Operating Voltage:** 5V
**Digital I/O:** 14 (6 PWM)
**Analog Inputs:** 8 (A0–A7, vs 6 on Uno)
**Flash:** 32 KB
**USB:** Mini-USB
**Form factor:** 18 × 45 mm, breadboard compatible

### Key differences from Uno
- Breadboard-friendly (0.1" pin spacing)
- Mini-USB (not USB-B)
- Two extra analog pins (A6, A7) — **analog input only**, not digital
- No power barrel jack

### Board Selection in Arduino IDE
- Older Nanos: Tools → Board → Arduino Nano, Processor → ATmega328P (Old Bootloader)
- If upload fails, try switching between the two bootloader options
""",
            code_examples="""// Arduino Nano — Analog read all 8 pins

void setup() {
  Serial.begin(9600);
}

void loop() {
  for (int pin = A0; pin <= A7; pin++) {
    Serial.print("A"); Serial.print(pin - A0);
    Serial.print(": "); Serial.print(analogRead(pin));
    Serial.print("  ");
  }
  Serial.println();
  delay(500);
}""",
        ),
        dict(
            name='Arduino Pro Micro',
            description='ATmega32U4-based board with native USB HID. Can act as keyboard, mouse, or joystick. '
                        '3.3V or 5V versions available.',
            manufacturer='SparkFun / Clone',
            model_number='DEV-12640',
            quantity_total=6,
            external_docs_url='https://learn.sparkfun.com/tutorials/pro-micro--fio-v3-hookup-guide',
            documentation="""## Arduino Pro Micro

**Microcontroller:** ATmega32U4
**Operating Voltage:** 3.3V or 5V (check label — we have both)
**Digital I/O:** 18
**Analog Inputs:** 9
**Native USB HID:** Yes — can be keyboard, mouse, gamepad
**Flash:** 32 KB

### Key feature: Native USB HID
Unlike the Uno/Nano, the Pro Micro can *be* a USB device — no extra library needed for basic HID.

### Important: Check your voltage!
⚠️ Check the label on the board. We have **3.3V/8MHz** and **5V/16MHz** versions. The 3.3V version cannot safely run 5V sensors directly.

### Board selection
Install SparkFun boards package, then select:
- Tools → Board → SparkFun AVR Boards → SparkFun Pro Micro

### Bricking recovery
If you accidentally upload bad code that kills USB, double-tap the reset button to enter bootloader for 8 seconds, then immediately re-upload.
""",
            code_examples="""// Pro Micro — USB HID Keyboard Example
// Type "Hello!" when pin 2 is connected to GND

#include <Keyboard.h>

const int BUTTON_PIN = 2;

void setup() {
  pinMode(BUTTON_PIN, INPUT_PULLUP);
  Keyboard.begin();
}

void loop() {
  if (digitalRead(BUTTON_PIN) == LOW) {
    Keyboard.print("Hello!");
    delay(500);  // Debounce
  }
}""",
        ),
        dict(
            name='Digispark (ATtiny85)',
            description='Tiny USB microcontroller board based on ATtiny85. Only 6 usable I/O pins but fits anywhere. '
                        'USB built in, no serial converter needed.',
            manufacturer='Digistump',
            model_number='Digispark Rev 3',
            quantity_total=8,
            external_docs_url='https://digistump.com/wiki/digispark/tutorials/connecting',
            documentation="""## Digispark (ATtiny85)

**Microcontroller:** ATtiny85
**Operating Voltage:** 5V
**Usable I/O Pins:** 6 (P0–P5; P3/P4 used for USB, P5 is reset)
**Flash:** 6 KB (2 KB used by bootloader)
**SRAM:** 512 bytes
**Clock:** 16.5 MHz

### Usable Pins
| Pin | Notes |
|-----|-------|
| P0 | PWM, I2C SDA |
| P1 | PWM, Built-in LED |
| P2 | I2C SCL |
| P3 | USB- (avoid if possible) |
| P4 | USB+ (avoid if possible) |
| P5 | RESET (avoid — bricking risk) |

### Setup (one-time)
1. Add board URL to Arduino IDE preferences:
   `http://digistump.com/package_digistump_index.json`
2. Install "Digistump AVR Boards"
3. Select: Tools → Board → Digispark (Default - 16.5MHz)

### Upload process
⚠️ Do NOT plug in before clicking Upload. Click Upload, then plug in the Digispark when prompted.

### Limitations
- No Serial monitor (no USB serial)
- Use `DigiUSB` library or blink LEDs for debugging
- Very limited memory — keep sketches small
""",
            code_examples="""// Digispark — Blink built-in LED (Pin 1)

void setup() {
  pinMode(1, OUTPUT);
}

void loop() {
  digitalWrite(1, HIGH);
  delay(500);
  digitalWrite(1, LOW);
  delay(500);
}

// ── Button controlled LED ──────────────────────
// const int BTN = 0;
// const int LED = 1;
// void setup() { pinMode(LED, OUTPUT); pinMode(BTN, INPUT_PULLUP); }
// void loop() { digitalWrite(LED, !digitalRead(BTN)); }""",
        ),
        dict(
            name='ESPDuino (ESP8266 Arduino Shield)',
            description='ESP8266-based board in Arduino Uno form factor with built-in Wi-Fi. '
                        'Drop-in Uno replacement with wireless capability.',
            manufacturer='DFRobot / Generic',
            model_number='ESPDuino',
            quantity_total=4,
            external_docs_url='https://wiki.dfrobot.com/WiFi_Bee-ESP8266_SKU_TEL0089',
            documentation="""## ESPDuino (ESP8266-based Arduino)

**Core:** ESP8266 (Tensilica L106)
**Operating Voltage:** 3.3V (5V tolerant on most pins via regulator)
**Wi-Fi:** 802.11 b/g/n built in
**Flash:** 4 MB
**Clock:** 80 MHz (or 160 MHz)
**Form Factor:** Arduino Uno shield-compatible

### Setup
1. Add ESP8266 board URL to Arduino IDE preferences:
   `http://arduino.esp8266.com/stable/package_esp8266com_index.json`
2. Install "esp8266 by ESP8266 Community"
3. Select: Tools → Board → Generic ESP8266 Module (or ESPDuino)

### Important 3.3V note
⚠️ GPIO pins are **3.3V logic**. Do not connect 5V signals directly.

### Wi-Fi basics
Use the `ESP8266WiFi` library — it's included with the board package.
""",
            code_examples="""// ESPDuino — Connect to Wi-Fi and fetch a URL

#include <ESP8266WiFi.h>
#include <ESP8266HTTPClient.h>
#include <WiFiClient.h>

const char* ssid     = "YOUR_WIFI_SSID";
const char* password = "YOUR_WIFI_PASSWORD";

void setup() {
  Serial.begin(115200);
  WiFi.begin(ssid, password);

  Serial.print("Connecting");
  while (WiFi.status() != WL_CONNECTED) {
    delay(500); Serial.print(".");
  }
  Serial.println("\nConnected! IP: " + WiFi.localIP().toString());

  WiFiClient client;
  HTTPClient http;
  http.begin(client, "http://api.ipify.org");
  int code = http.GET();
  if (code == 200) {
    Serial.println("Public IP: " + http.getString());
  }
  http.end();
}

void loop() {}""",
        ),
        dict(
            name='ESP8266 NodeMCU',
            description='ESP8266-based Wi-Fi development board with USB-serial built in. '
                        'Breadboard-friendly, 3.3V, 80MHz. Great for IoT projects.',
            manufacturer='Generic / NodeMCU',
            model_number='NodeMCU v3 (ESP-12E)',
            quantity_total=10,
            external_docs_url='https://nodemcu.readthedocs.io/en/release/',
            documentation="""## ESP8266 NodeMCU

**Core:** ESP8266EX
**Operating Voltage:** 3.3V
**Wi-Fi:** 802.11 b/g/n
**Digital I/O:** 11 (GPIO0–GPIO16, some reserved)
**Analog Input:** 1 (A0, 0–1V range)
**Flash:** 4 MB
**Clock:** 80 / 160 MHz
**USB:** Micro-USB (CH340 or CP2102 USB-serial)

### Pin Notes
| Pin | Notes |
|-----|-------|
| D0 (GPIO16) | No PWM, no I2C, used for deep sleep wake |
| D1 (GPIO5) | I2C SCL |
| D2 (GPIO4) | I2C SDA |
| D3 (GPIO0) | Boot mode — avoid pulling LOW at boot |
| D4 (GPIO2) | Built-in LED (active LOW), must be HIGH at boot |
| D8 (GPIO15) | Must be LOW at boot |
| A0 | Analog input, **max 1.0V** |

### Board setup
Same as ESPDuino — add ESP8266 board package, select NodeMCU 1.0 (ESP-12E Module).

### Driver
May need CH340 driver on Mac/Windows: https://www.wch-ic.com/downloads/CH341SER_ZIP.html
""",
            code_examples="""// ESP8266 NodeMCU — Simple Web Server

#include <ESP8266WiFi.h>
#include <ESP8266WebServer.h>

const char* ssid     = "YOUR_SSID";
const char* password = "YOUR_PASSWORD";

ESP8266WebServer server(80);

void handleRoot() {
  server.send(200, "text/html",
    "<h1>Hello from ESP8266!</h1>"
    "<p>Uptime: " + String(millis() / 1000) + " seconds</p>"
  );
}

void setup() {
  Serial.begin(115200);
  WiFi.begin(ssid, password);
  while (WiFi.status() != WL_CONNECTED) delay(500);
  Serial.println("IP: " + WiFi.localIP().toString());

  server.on("/", handleRoot);
  server.begin();
}

void loop() {
  server.handleClient();
}""",
        ),
        dict(
            name='ESP32 DevKit',
            description='Powerful dual-core 240MHz Wi-Fi + Bluetooth SoC. '
                        '34 GPIO, 12-bit ADC, DAC, touch pins, hardware PWM on any pin. '
                        'The workhorse of modern maker IoT projects.',
            manufacturer='Espressif / Generic',
            model_number='ESP32-WROOM-32',
            quantity_total=10,
            external_docs_url='https://docs.espressif.com/projects/arduino-esp32/en/latest/',
            documentation="""## ESP32 DevKit (WROOM-32)

**Core:** Xtensa dual-core LX6, 240 MHz
**Wireless:** Wi-Fi 802.11 b/g/n + Bluetooth 4.2 (Classic + BLE)
**Operating Voltage:** 3.3V
**GPIO:** 34 pins (not all exposed on DevKit)
**ADC:** 12-bit, 18 channels
**DAC:** 2 channels (GPIO25, GPIO26)
**Touch:** 10 capacitive touch pins
**Flash:** 4 MB

### Board Setup
1. Add URL to Arduino IDE preferences:
   `https://raw.githubusercontent.com/espressif/arduino-esp32/gh-pages/package_esp32_index.json`
2. Install "esp32 by Espressif Systems"
3. Select: Tools → Board → ESP32 Arduino → ESP32 Dev Module

### Key GPIO Notes
| Pin | Function |
|-----|----------|
| GPIO0 | Boot button — LOW during upload |
| GPIO2 | Built-in LED on most DevKits |
| GPIO34–39 | Input only — no OUTPUT |
| GPIO25/26 | DAC output |

### Upload tip
If upload fails, hold BOOT button, click Upload, release BOOT when "Connecting..." appears.
""",
            code_examples="""// ESP32 — Wi-Fi + BLE + Dual Core example

#include <WiFi.h>

const char* ssid = "YOUR_SSID";
const char* pass = "YOUR_PASSWORD";

// Task running on Core 0
void wifiTask(void* param) {
  WiFi.begin(ssid, pass);
  while (WiFi.status() != WL_CONNECTED) delay(500);
  Serial.println("WiFi connected: " + WiFi.localIP().toString());

  while (1) {
    // Your network code here
    delay(10000);
  }
}

// Task running on Core 1 (default Arduino loop core)
void setup() {
  Serial.begin(115200);
  pinMode(2, OUTPUT);  // Built-in LED

  // Launch Wi-Fi task on Core 0
  xTaskCreatePinnedToCore(wifiTask, "WiFi", 10000, NULL, 1, NULL, 0);
}

void loop() {
  // Blink LED on Core 1 independently
  digitalWrite(2, HIGH); delay(500);
  digitalWrite(2, LOW);  delay(500);
}""",
        ),
    ]

    for mcu in mcus:
        add_item(
            category_id=mcu_cat.id,
            item_type='loanable',
            location='MCU Drawer B1',
            status='available',
            quantity_available=mcu['quantity_total'],
            **mcu,
        )


    # ── TOOLS / MACHINES ──────────────────────────────────────────────────
    power_tools_cat = get_cat('Power Tools')
    cnc_cat         = get_cat('Laser & CNC')
    soldering_cat   = get_cat('Soldering')

    add_item(
        name='WEN 9" Band Saw',
        description='9-inch benchtop band saw with a 2.5-amp motor. '
                    'Adjustable fence and miter gauge included. Used for straight and curved cuts in wood.',
        category_id=power_tools_cat.id,
        item_type='tool',
        location='Wood Shop',
        status='available',
        manufacturer='WEN',
        model_number='BA3962',
        serial_number='12113106327',
        notes='Blade is 1/4" skip-tooth. Check blade tension before each use. '
              'Safety glasses required. No unsupervised use by students.',
        documentation="""## WEN 9" Band Saw (Model BA3962)

**Blade Speed:** 2,500 FPM
**Blade Length:** 56.5"
**Throat Capacity:** 9"
**Max Cut Height:** 3.5"
**Motor:** 2.5A, 120V
**Table Tilt:** 0°–45°
**Serial Number:** 12113106327

### Safety Rules
⚠️ **Safety glasses required at all times.**
⚠️ **No loose clothing, jewelry, or gloves.**
⚠️ Students must be checked off before unsupervised use.

### Before Each Use
1. Check blade tension — it should deflect ~1/4" with moderate finger pressure
2. Confirm blade tracking is centered on wheels
3. Set blade guide bearings to just behind the blade gullet
4. Set upper blade guide 1/4" above the material
5. Ensure fence or miter gauge is locked before cutting

### Allowed Materials
- Softwood and hardwood (up to 3.5" thick)
- Plywood and MDF
- Some plastics (check with staff)

### NOT Allowed
- Metal (wrong blade type)
- Material thicker than 3.5"
- Freehand curves on material wider than 6" without training

### After Use
1. Power off and wait for blade to stop
2. Sweep sawdust from table and into dustpan
3. Return fence to zero position
""",
    )

    add_item(
        name='Shapeoko Pro XXL CNC Router',
        description='Carbide3D Shapeoko Pro XXL CNC router. 33"×33" cutting area, rigid steel frame, '
                    'HDZ Z-axis. Runs Carbide Motion, compatible with Fusion 360 and VCarve.',
        category_id=cnc_cat.id,
        item_type='tool',
        location='CNC Room',
        status='available',
        manufacturer='Carbide3D',
        model_number='Shapeoko Pro XXL',
        external_docs_url='https://docs.carbide3d.com/shapeoko-pro/',
        notes='Requires mandatory training before use. Sign up on the training board. '
              'Router bit inventory is in the red cabinet. Always run an air cut before cutting material.',
        documentation="""## Shapeoko Pro XXL CNC Router

**Cutting Area:** 33" × 33" × 4" (X × Y × Z)
**Frame:** Welded steel
**Z-Axis:** HDZ (heavy-duty)
**Controller:** Carbide Motion (USB)
**Software:** Carbide Create (free) or Fusion 360, VCarve, Easel
**Spindle:** Makita RT0701C router (included)

### ⚠️ TRAINING REQUIRED
This machine requires a sign-off before unsupervised use. See staff to schedule training.

### Workflow Overview
1. **Design** — Create toolpaths in Carbide Create or Fusion 360 CAM
2. **Post-process** — Export `.nc` / `.gcode` file (use Carbide 3D post-processor)
3. **Setup** — Load material, secure with clamps or tape/CA glue
4. **Zero** — Set X/Y/Z zero using the BitSetter and touch probe (or paper method)
5. **Run** — Load file in Carbide Motion, run air cut first
6. **Cut** — Monitor first pass, adjust feed rate if needed

### Speeds & Feeds Quick Reference
| Material | RPM | Feed Rate | DOC |
|----------|-----|-----------|-----|
| Plywood (1/4" EM) | 18,000 | 60 ipm | 0.05" |
| MDF (1/4" EM) | 18,000 | 50 ipm | 0.04" |
| HDPE (1/4" EM) | 10,000 | 40 ipm | 0.05" |
| Aluminum (1/8" EM) | 10,000 | 20 ipm | 0.01" |

### After Use
1. Jog machine to front-left, raise Z
2. Vacuum all chips from table, rails, and enclosure
3. Wipe rails with clean cloth
4. Log your job in the CNC logbook
""",
    )

    add_item(
        name='YIHUA 992DA Soldering Station',
        description='Digital display soldering + hot air rework station. '
                    '90W soldering iron (200–480°C) + 700W hot air gun (100–500°C). '
                    'Used for PCB assembly, SMD rework, and wire soldering.',
        category_id=soldering_cat.id,
        item_type='tool',
        location='Electronics Bench',
        status='available',
        manufacturer='YIHUA',
        model_number='992DA',
        notes='Lead-free solder only. Tip tinner is in the small black tin next to the station. '
              'Clean tip before and after every use. Turn off when not in use.',
        external_docs_url='https://www.yihua-technology.com/',
        documentation="""## YIHUA 992DA Soldering + Hot Air Station

### Iron Specs
- **Power:** 90W
- **Temperature Range:** 200°C – 480°C
- **Tip:** Standard 900M series (replacements in drawer)
- **Display:** Digital °C readout

### Hot Air Specs
- **Power:** 700W
- **Temperature Range:** 100°C – 500°C
- **Airflow:** Adjustable (1–8 on dial)
- **Nozzles:** Round (standard), flat, SMD (in accessory tray)

### Recommended Temperatures
| Task | Iron Temp | Notes |
|------|-----------|-------|
| General through-hole | 330°C | Most common setting |
| Fine SMD work | 300°C | Lower to reduce bridging risk |
| Thick wire / ground planes | 370°C | More thermal mass |
| Lead-free solder | 350–380°C | Higher melting point |

| Task | Air Temp | Airflow |
|------|----------|---------|
| SMD component removal | 350°C | 4 |
| Heat shrink | 200°C | 3 |
| QFP/QFN reflow | 380°C | 3 |
| BGA rework | 400°C | 2 |

### Safety
⚠️ **Never touch the tip or nozzle** — they reach 400°C+
⚠️ **Use the stand** — always return the iron to its holder
⚠️ **Wash hands** after use (even with lead-free solder, flux is an irritant)
⚠️ Work under the fume extractor fan

### Tip Care
1. Tin the tip before and after every session (dip in tip tinner)
2. Wipe on damp brass wool — not wet sponge (thermal shock)
3. Never leave iron hot for more than 10 minutes idle
4. If tip is black/corroded: heat to 400°C, apply tip tinner, wipe repeatedly

### Shutdown
1. Press power button — station cools to 200°C standby automatically
2. Wait 60 seconds, then switch off at the power strip
""",
    )

    db.session.commit()
    print('\n✅ All items seeded successfully!')
    print(f'   Total items in DB: {Item.query.count()}')
