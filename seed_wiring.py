"""
Seed wiring diagram data for all common items.
Run from Equipment Manager folder (venv active):
    python seed_wiring.py

Wiring data is stored as JSON on the item's wiring_data field.
Format:
  {
    "Arduino": [
      {"from": "VCC",  "to": "5V",       "color": "red",   "note": "Power"},
      {"from": "GND",  "to": "GND",      "color": "black"},
      {"from": "DATA", "to": "D2",       "color": "blue",  "note": "Signal"}
    ],
    "Raspberry Pi": [
      {"from": "VCC",  "to": "3.3V (Pin 1)", "color": "red"},
      ...
    ]
  }

Colors: red, black, blue, yellow, green, orange, white, purple, brown, gray
"""
from __future__ import annotations
import os, sys, json
sys.path.insert(0, os.path.dirname(__file__))

from app import create_app
from app.models import db, Item

app = create_app('development')

updated = 0
skipped = 0

def wire(pattern: str, wiring: dict, overwrite: bool = False):
    """Set wiring_data on all items whose name contains pattern."""
    global updated, skipped
    with app.app_context():
        items = Item.query.filter(Item.name.ilike(f'%{pattern}%')).all()
        for item in items:
            if item.wiring_data and not overwrite:
                skipped += 1
                continue
            item.wiring_data = json.dumps(wiring)
            print(f'  ✓  {item.name}')
            updated += 1
        db.session.commit()


# ════════════════════════════════════════════════════════
# DISTANCE / PROXIMITY SENSORS
# ════════════════════════════════════════════════════════

wire('HC-SR04', {
    "Arduino": [
        {"from": "VCC",     "to": "5V",    "color": "red"},
        {"from": "GND",     "to": "GND",   "color": "black"},
        {"from": "TRIG",    "to": "D9",    "color": "orange", "note": "Trigger pulse"},
        {"from": "ECHO",    "to": "D10",   "color": "blue",   "note": "Echo return"}
    ],
    "Raspberry Pi": [
        {"from": "VCC",     "to": "5V (Pin 2)",          "color": "red"},
        {"from": "GND",     "to": "GND (Pin 6)",         "color": "black"},
        {"from": "TRIG",    "to": "GPIO23 (Pin 16)",     "color": "orange", "note": "Trigger pulse"},
        {"from": "ECHO",    "to": "GPIO24 (Pin 18)",     "color": "blue",   "note": "Echo — use 1kΩ+2kΩ divider to 3.3V"}
    ]
})

wire('E18-D80NK', {
    "Arduino": [
        {"from": "Brown (VCC)",  "to": "5V",   "color": "red"},
        {"from": "Blue (GND)",   "to": "GND",  "color": "black"},
        {"from": "Black (OUT)",  "to": "D2",   "color": "blue", "note": "Active LOW — use INPUT_PULLUP"}
    ],
    "Raspberry Pi": [
        {"from": "Brown (VCC)",  "to": "5V (Pin 2)",      "color": "red"},
        {"from": "Blue (GND)",   "to": "GND (Pin 6)",     "color": "black"},
        {"from": "Black (OUT)",  "to": "GPIO17 (Pin 11)", "color": "blue", "note": "Active LOW — enable pull-up"}
    ]
})

wire('GP2Y0', {
    "Arduino": [
        {"from": "VCC",  "to": "5V",   "color": "red"},
        {"from": "GND",  "to": "GND",  "color": "black"},
        {"from": "VO",   "to": "A0",   "color": "yellow", "note": "Analog voltage output"}
    ],
    "Raspberry Pi": [
        {"from": "VCC",  "to": "5V (Pin 2)",      "color": "red"},
        {"from": "GND",  "to": "GND (Pin 6)",     "color": "black"},
        {"from": "VO",   "to": "MCP3008 CH0",     "color": "yellow", "note": "Analog — needs ADC chip"}
    ]
})

wire('VL6180X', {
    "Arduino": [
        {"from": "VIN",  "to": "5V",   "color": "red"},
        {"from": "GND",  "to": "GND",  "color": "black"},
        {"from": "SDA",  "to": "A4",   "color": "blue",   "note": "I2C data"},
        {"from": "SCL",  "to": "A5",   "color": "yellow", "note": "I2C clock"}
    ],
    "Raspberry Pi": [
        {"from": "VIN",  "to": "3.3V (Pin 1)",    "color": "red"},
        {"from": "GND",  "to": "GND (Pin 6)",     "color": "black"},
        {"from": "SDA",  "to": "GPIO2/SDA (Pin 3)", "color": "blue",   "note": "I2C data"},
        {"from": "SCL",  "to": "GPIO3/SCL (Pin 5)", "color": "yellow", "note": "I2C clock"}
    ]
})

wire('VL53', {
    "Arduino": [
        {"from": "VCC",  "to": "3.3V",  "color": "red"},
        {"from": "GND",  "to": "GND",   "color": "black"},
        {"from": "SDA",  "to": "A4",    "color": "blue",   "note": "I2C data"},
        {"from": "SCL",  "to": "A5",    "color": "yellow", "note": "I2C clock"}
    ],
    "Raspberry Pi": [
        {"from": "VCC",  "to": "3.3V (Pin 1)",      "color": "red"},
        {"from": "GND",  "to": "GND (Pin 6)",        "color": "black"},
        {"from": "SDA",  "to": "GPIO2/SDA (Pin 3)",  "color": "blue",   "note": "I2C data"},
        {"from": "SCL",  "to": "GPIO3/SCL (Pin 5)",  "color": "yellow", "note": "I2C clock"}
    ]
})


# ════════════════════════════════════════════════════════
# ENVIRONMENT SENSORS
# ════════════════════════════════════════════════════════

_dht_arduino = [
    {"from": "VCC",  "to": "5V",   "color": "red"},
    {"from": "GND",  "to": "GND",  "color": "black"},
    {"from": "DATA", "to": "D2",   "color": "blue", "note": "10kΩ pull-up to VCC"}
]
_dht_pi = [
    {"from": "VCC",  "to": "3.3V (Pin 1)",      "color": "red"},
    {"from": "GND",  "to": "GND (Pin 6)",        "color": "black"},
    {"from": "DATA", "to": "GPIO4 (Pin 7)",      "color": "blue", "note": "10kΩ pull-up to 3.3V"}
]
wire('DHT11', {"Arduino": _dht_arduino, "Raspberry Pi": _dht_pi})
wire('DHT22', {"Arduino": _dht_arduino, "Raspberry Pi": _dht_pi})

wire('BME280', {
    "Arduino": [
        {"from": "VCC",  "to": "3.3V",  "color": "red"},
        {"from": "GND",  "to": "GND",   "color": "black"},
        {"from": "SDA",  "to": "A4",    "color": "blue",   "note": "I2C data"},
        {"from": "SCL",  "to": "A5",    "color": "yellow", "note": "I2C clock"},
        {"from": "SDO",  "to": "GND",   "color": "gray",   "note": "Address select: GND = 0x76"}
    ],
    "Raspberry Pi": [
        {"from": "VCC",  "to": "3.3V (Pin 1)",      "color": "red"},
        {"from": "GND",  "to": "GND (Pin 6)",        "color": "black"},
        {"from": "SDA",  "to": "GPIO2/SDA (Pin 3)",  "color": "blue",   "note": "I2C data"},
        {"from": "SCL",  "to": "GPIO3/SCL (Pin 5)",  "color": "yellow", "note": "I2C clock"}
    ]
})

wire('BMP', {
    "Arduino": [
        {"from": "VCC",  "to": "3.3V",  "color": "red"},
        {"from": "GND",  "to": "GND",   "color": "black"},
        {"from": "SDA",  "to": "A4",    "color": "blue",   "note": "I2C data"},
        {"from": "SCL",  "to": "A5",    "color": "yellow", "note": "I2C clock"}
    ],
    "Raspberry Pi": [
        {"from": "VCC",  "to": "3.3V (Pin 1)",      "color": "red"},
        {"from": "GND",  "to": "GND (Pin 6)",        "color": "black"},
        {"from": "SDA",  "to": "GPIO2/SDA (Pin 3)",  "color": "blue",   "note": "I2C data"},
        {"from": "SCL",  "to": "GPIO3/SCL (Pin 5)",  "color": "yellow", "note": "I2C clock"}
    ]
})

wire('DS18B20', {
    "Arduino": [
        {"from": "Red (VCC)",    "to": "5V",   "color": "red"},
        {"from": "Black (GND)",  "to": "GND",  "color": "black"},
        {"from": "Yellow (DATA)","to": "D2",   "color": "yellow", "note": "4.7kΩ pull-up to VCC"}
    ],
    "Raspberry Pi": [
        {"from": "Red (VCC)",    "to": "3.3V (Pin 1)",    "color": "red"},
        {"from": "Black (GND)",  "to": "GND (Pin 6)",     "color": "black"},
        {"from": "Yellow (DATA)","to": "GPIO4 (Pin 7)",   "color": "yellow", "note": "4.7kΩ pull-up to 3.3V"}
    ]
})

wire('LM35', {
    "Arduino": [
        {"from": "VCC",  "to": "5V",   "color": "red"},
        {"from": "GND",  "to": "GND",  "color": "black"},
        {"from": "VOUT", "to": "A0",   "color": "yellow", "note": "10mV per °C"}
    ],
    "Raspberry Pi": [
        {"from": "VCC",  "to": "3.3V (Pin 1)", "color": "red"},
        {"from": "GND",  "to": "GND (Pin 6)",  "color": "black"},
        {"from": "VOUT", "to": "MCP3008 CH0",  "color": "yellow", "note": "Analog — needs ADC chip"}
    ]
})

wire('MQ-', {
    "Arduino": [
        {"from": "VCC",  "to": "5V",   "color": "red"},
        {"from": "GND",  "to": "GND",  "color": "black"},
        {"from": "AO",   "to": "A0",   "color": "yellow", "note": "Analog concentration level"},
        {"from": "DO",   "to": "D7",   "color": "blue",   "note": "Digital threshold trigger"}
    ],
    "Raspberry Pi": [
        {"from": "VCC",  "to": "5V (Pin 2)",      "color": "red"},
        {"from": "GND",  "to": "GND (Pin 6)",     "color": "black"},
        {"from": "AO",   "to": "MCP3008 CH0",     "color": "yellow", "note": "Analog — needs ADC chip"},
        {"from": "DO",   "to": "GPIO17 (Pin 11)", "color": "blue",   "note": "Digital threshold output"}
    ]
})

wire('BH1750', {
    "Arduino": [
        {"from": "VCC",  "to": "3.3V",  "color": "red"},
        {"from": "GND",  "to": "GND",   "color": "black"},
        {"from": "SDA",  "to": "A4",    "color": "blue",   "note": "I2C data"},
        {"from": "SCL",  "to": "A5",    "color": "yellow", "note": "I2C clock"},
        {"from": "ADDR", "to": "GND",   "color": "gray",   "note": "Address: GND = 0x23"}
    ],
    "Raspberry Pi": [
        {"from": "VCC",  "to": "3.3V (Pin 1)",      "color": "red"},
        {"from": "GND",  "to": "GND (Pin 6)",        "color": "black"},
        {"from": "SDA",  "to": "GPIO2/SDA (Pin 3)",  "color": "blue",   "note": "I2C data"},
        {"from": "SCL",  "to": "GPIO3/SCL (Pin 5)",  "color": "yellow", "note": "I2C clock"}
    ]
})

wire('CCS811', {
    "Arduino": [
        {"from": "VCC",   "to": "3.3V",  "color": "red"},
        {"from": "GND",   "to": "GND",   "color": "black"},
        {"from": "SDA",   "to": "A4",    "color": "blue",   "note": "I2C data"},
        {"from": "SCL",   "to": "A5",    "color": "yellow", "note": "I2C clock"},
        {"from": "WAKE",  "to": "GND",   "color": "gray",   "note": "Pull LOW to enable"}
    ],
    "Raspberry Pi": [
        {"from": "VCC",   "to": "3.3V (Pin 1)",      "color": "red"},
        {"from": "GND",   "to": "GND (Pin 6)",        "color": "black"},
        {"from": "SDA",   "to": "GPIO2/SDA (Pin 3)",  "color": "blue",   "note": "I2C data"},
        {"from": "SCL",   "to": "GPIO3/SCL (Pin 5)",  "color": "yellow", "note": "I2C clock"},
        {"from": "WAKE",  "to": "GND (Pin 6)",        "color": "gray",   "note": "Pull LOW to enable"}
    ]
})


# ════════════════════════════════════════════════════════
# HUMAN INTERFACE
# ════════════════════════════════════════════════════════

wire('Keypad', {
    "Arduino": [
        {"from": "Row 1",  "to": "D9",   "color": "blue"},
        {"from": "Row 2",  "to": "D8",   "color": "blue"},
        {"from": "Row 3",  "to": "D7",   "color": "blue"},
        {"from": "Row 4",  "to": "D6",   "color": "blue"},
        {"from": "Col 1",  "to": "D5",   "color": "green"},
        {"from": "Col 2",  "to": "D4",   "color": "green"},
        {"from": "Col 3",  "to": "D3",   "color": "green"},
        {"from": "Col 4",  "to": "D2",   "color": "green"}
    ],
    "Raspberry Pi": [
        {"from": "Row 1",  "to": "GPIO5 (Pin 29)",   "color": "blue"},
        {"from": "Row 2",  "to": "GPIO6 (Pin 31)",   "color": "blue"},
        {"from": "Row 3",  "to": "GPIO13 (Pin 33)",  "color": "blue"},
        {"from": "Row 4",  "to": "GPIO19 (Pin 35)",  "color": "blue"},
        {"from": "Col 1",  "to": "GPIO12 (Pin 32)",  "color": "green"},
        {"from": "Col 2",  "to": "GPIO16 (Pin 36)",  "color": "green"},
        {"from": "Col 3",  "to": "GPIO20 (Pin 38)",  "color": "green"},
        {"from": "Col 4",  "to": "GPIO21 (Pin 40)",  "color": "green"}
    ]
})

wire('Joystick', {
    "Arduino": [
        {"from": "VCC",  "to": "5V",    "color": "red"},
        {"from": "GND",  "to": "GND",   "color": "black"},
        {"from": "VRx",  "to": "A0",    "color": "blue",   "note": "X-axis analog"},
        {"from": "VRy",  "to": "A1",    "color": "green",  "note": "Y-axis analog"},
        {"from": "SW",   "to": "D2",    "color": "yellow", "note": "Button — use INPUT_PULLUP"}
    ],
    "Raspberry Pi": [
        {"from": "VCC",  "to": "3.3V (Pin 1)",      "color": "red"},
        {"from": "GND",  "to": "GND (Pin 6)",        "color": "black"},
        {"from": "VRx",  "to": "MCP3008 CH0",        "color": "blue",   "note": "X-axis — needs ADC"},
        {"from": "VRy",  "to": "MCP3008 CH1",        "color": "green",  "note": "Y-axis — needs ADC"},
        {"from": "SW",   "to": "GPIO17 (Pin 11)",    "color": "yellow", "note": "Button — enable pull-up"}
    ]
})

wire('Rotary Encoder', {
    "Arduino": [
        {"from": "VCC",  "to": "5V",    "color": "red"},
        {"from": "GND",  "to": "GND",   "color": "black"},
        {"from": "CLK",  "to": "D2",    "color": "blue",   "note": "Interrupt pin"},
        {"from": "DT",   "to": "D3",    "color": "green",  "note": "Direction signal"},
        {"from": "SW",   "to": "D4",    "color": "yellow", "note": "Push button"}
    ],
    "Raspberry Pi": [
        {"from": "VCC",  "to": "3.3V (Pin 1)",      "color": "red"},
        {"from": "GND",  "to": "GND (Pin 6)",        "color": "black"},
        {"from": "CLK",  "to": "GPIO17 (Pin 11)",    "color": "blue",   "note": "Clock signal"},
        {"from": "DT",   "to": "GPIO18 (Pin 12)",    "color": "green",  "note": "Direction signal"},
        {"from": "SW",   "to": "GPIO27 (Pin 13)",    "color": "yellow", "note": "Push button"}
    ]
})

wire('RFID', {
    "Arduino": [
        {"from": "3.3V",  "to": "3.3V",  "color": "red",    "note": "Do NOT use 5V"},
        {"from": "GND",   "to": "GND",   "color": "black"},
        {"from": "SDA",   "to": "D10",   "color": "blue",   "note": "SPI chip select (SS)"},
        {"from": "SCK",   "to": "D13",   "color": "yellow", "note": "SPI clock"},
        {"from": "MOSI",  "to": "D11",   "color": "green",  "note": "SPI data in"},
        {"from": "MISO",  "to": "D12",   "color": "purple", "note": "SPI data out"},
        {"from": "RST",   "to": "D9",    "color": "orange", "note": "Reset"}
    ],
    "Raspberry Pi": [
        {"from": "3.3V",  "to": "3.3V (Pin 1)",      "color": "red"},
        {"from": "GND",   "to": "GND (Pin 6)",        "color": "black"},
        {"from": "SDA",   "to": "GPIO8/CE0 (Pin 24)", "color": "blue",   "note": "SPI chip select"},
        {"from": "SCK",   "to": "GPIO11/CLK (Pin 23)","color": "yellow", "note": "SPI clock"},
        {"from": "MOSI",  "to": "GPIO10/MOSI (Pin 19)","color": "green", "note": "SPI data in"},
        {"from": "MISO",  "to": "GPIO9/MISO (Pin 21)","color": "purple", "note": "SPI data out"},
        {"from": "RST",   "to": "GPIO25 (Pin 22)",    "color": "orange", "note": "Reset"}
    ]
})

wire('Fingerprint', {
    "Arduino": [
        {"from": "VCC",    "to": "5V",    "color": "red"},
        {"from": "GND",    "to": "GND",   "color": "black"},
        {"from": "TX",     "to": "D2",    "color": "blue",   "note": "SoftwareSerial RX"},
        {"from": "RX",     "to": "D3",    "color": "green",  "note": "SoftwareSerial TX — via 1kΩ resistor"}
    ],
    "Raspberry Pi": [
        {"from": "VCC",    "to": "5V (Pin 2)",      "color": "red"},
        {"from": "GND",    "to": "GND (Pin 6)",     "color": "black"},
        {"from": "TX",     "to": "GPIO15/RXD (Pin 10)", "color": "blue",  "note": "UART RX"},
        {"from": "RX",     "to": "GPIO14/TXD (Pin 8)",  "color": "green", "note": "UART TX"}
    ]
})

wire('Pulse', {
    "Arduino": [
        {"from": "VCC",    "to": "5V",    "color": "red"},
        {"from": "GND",    "to": "GND",   "color": "black"},
        {"from": "Signal", "to": "A0",    "color": "purple", "note": "Analog pulse signal"}
    ],
    "Raspberry Pi": [
        {"from": "VCC",    "to": "3.3V (Pin 1)",  "color": "red"},
        {"from": "GND",    "to": "GND (Pin 6)",   "color": "black"},
        {"from": "Signal", "to": "MCP3008 CH0",   "color": "purple", "note": "Analog — needs ADC chip"}
    ]
})


# ════════════════════════════════════════════════════════
# DISPLAYS
# ════════════════════════════════════════════════════════

wire('OLED', {
    "Arduino": [
        {"from": "VCC",  "to": "3.3V or 5V", "color": "red"},
        {"from": "GND",  "to": "GND",         "color": "black"},
        {"from": "SDA",  "to": "A4",          "color": "blue",   "note": "I2C data"},
        {"from": "SCL",  "to": "A5",          "color": "yellow", "note": "I2C clock"}
    ],
    "Raspberry Pi": [
        {"from": "VCC",  "to": "3.3V (Pin 1)",      "color": "red"},
        {"from": "GND",  "to": "GND (Pin 6)",        "color": "black"},
        {"from": "SDA",  "to": "GPIO2/SDA (Pin 3)",  "color": "blue",   "note": "I2C data"},
        {"from": "SCL",  "to": "GPIO3/SCL (Pin 5)",  "color": "yellow", "note": "I2C clock"}
    ]
})

wire('LCD 16', {
    "Arduino": [
        {"from": "VCC",  "to": "5V",   "color": "red"},
        {"from": "GND",  "to": "GND",  "color": "black"},
        {"from": "SDA",  "to": "A4",   "color": "blue",   "note": "I2C data (backpack)"},
        {"from": "SCL",  "to": "A5",   "color": "yellow", "note": "I2C clock (backpack)"}
    ],
    "Raspberry Pi": [
        {"from": "VCC",  "to": "5V (Pin 2)",          "color": "red"},
        {"from": "GND",  "to": "GND (Pin 6)",          "color": "black"},
        {"from": "SDA",  "to": "GPIO2/SDA (Pin 3)",    "color": "blue",   "note": "I2C data"},
        {"from": "SCL",  "to": "GPIO3/SCL (Pin 5)",    "color": "yellow", "note": "I2C clock"}
    ]
})

wire('LCD 20', {
    "Arduino": [
        {"from": "VCC",  "to": "5V",   "color": "red"},
        {"from": "GND",  "to": "GND",  "color": "black"},
        {"from": "SDA",  "to": "A4",   "color": "blue",   "note": "I2C data (backpack)"},
        {"from": "SCL",  "to": "A5",   "color": "yellow", "note": "I2C clock (backpack)"}
    ],
    "Raspberry Pi": [
        {"from": "VCC",  "to": "5V (Pin 2)",          "color": "red"},
        {"from": "GND",  "to": "GND (Pin 6)",          "color": "black"},
        {"from": "SDA",  "to": "GPIO2/SDA (Pin 3)",    "color": "blue",   "note": "I2C data"},
        {"from": "SCL",  "to": "GPIO3/SCL (Pin 5)",    "color": "yellow", "note": "I2C clock"}
    ]
})

wire('TFT', {
    "Arduino": [
        {"from": "VCC",   "to": "3.3V",  "color": "red"},
        {"from": "GND",   "to": "GND",   "color": "black"},
        {"from": "CS",    "to": "D10",   "color": "blue",   "note": "Chip select"},
        {"from": "RST",   "to": "D9",    "color": "orange", "note": "Reset"},
        {"from": "DC",    "to": "D8",    "color": "green",  "note": "Data/command"},
        {"from": "MOSI",  "to": "D11",   "color": "purple", "note": "SPI data"},
        {"from": "CLK",   "to": "D13",   "color": "yellow", "note": "SPI clock"},
        {"from": "MISO",  "to": "D12",   "color": "gray",   "note": "SPI data back"},
        {"from": "LED",   "to": "3.3V",  "color": "red",    "note": "Backlight power"}
    ],
    "Raspberry Pi": [
        {"from": "VCC",   "to": "3.3V (Pin 1)",       "color": "red"},
        {"from": "GND",   "to": "GND (Pin 6)",         "color": "black"},
        {"from": "CS",    "to": "GPIO8/CE0 (Pin 24)",  "color": "blue",   "note": "Chip select"},
        {"from": "RST",   "to": "GPIO24 (Pin 18)",     "color": "orange", "note": "Reset"},
        {"from": "DC",    "to": "GPIO25 (Pin 22)",     "color": "green",  "note": "Data/command"},
        {"from": "MOSI",  "to": "GPIO10/MOSI (Pin 19)","color": "purple", "note": "SPI data"},
        {"from": "CLK",   "to": "GPIO11/CLK (Pin 23)", "color": "yellow", "note": "SPI clock"},
        {"from": "LED",   "to": "3.3V (Pin 1)",        "color": "red",    "note": "Backlight"}
    ]
})

wire('MAX7219', {
    "Arduino": [
        {"from": "VCC",  "to": "5V",   "color": "red"},
        {"from": "GND",  "to": "GND",  "color": "black"},
        {"from": "DIN",  "to": "D11",  "color": "blue",   "note": "SPI MOSI"},
        {"from": "CS",   "to": "D10",  "color": "green",  "note": "SPI chip select"},
        {"from": "CLK",  "to": "D13",  "color": "yellow", "note": "SPI clock"}
    ],
    "Raspberry Pi": [
        {"from": "VCC",  "to": "5V (Pin 2)",           "color": "red"},
        {"from": "GND",  "to": "GND (Pin 6)",           "color": "black"},
        {"from": "DIN",  "to": "GPIO10/MOSI (Pin 19)",  "color": "blue",   "note": "SPI MOSI"},
        {"from": "CS",   "to": "GPIO8/CE0 (Pin 24)",    "color": "green",  "note": "SPI chip select"},
        {"from": "CLK",  "to": "GPIO11/CLK (Pin 23)",   "color": "yellow", "note": "SPI clock"}
    ]
})

wire('7-Segment', {
    "Arduino": [
        {"from": "VCC",  "to": "5V",   "color": "red"},
        {"from": "GND",  "to": "GND",  "color": "black"},
        {"from": "CLK",  "to": "D2",   "color": "yellow", "note": "TM1637 clock"},
        {"from": "DIO",  "to": "D3",   "color": "blue",   "note": "TM1637 data"}
    ],
    "Raspberry Pi": [
        {"from": "VCC",  "to": "3.3V (Pin 1)",      "color": "red"},
        {"from": "GND",  "to": "GND (Pin 6)",        "color": "black"},
        {"from": "CLK",  "to": "GPIO23 (Pin 16)",    "color": "yellow", "note": "TM1637 clock"},
        {"from": "DIO",  "to": "GPIO24 (Pin 18)",    "color": "blue",   "note": "TM1637 data"}
    ]
})


# ════════════════════════════════════════════════════════
# ACTUATION
# ════════════════════════════════════════════════════════

_servo_arduino = [
    {"from": "Brown/Black (GND)",  "to": "GND",             "color": "black"},
    {"from": "Red (VCC)",          "to": "5V external",     "color": "red",    "note": "Use dedicated 5V — not Arduino 5V pin"},
    {"from": "Orange/Yellow (SIG)","to": "D9 (PWM)",        "color": "orange", "note": "PWM signal pin"}
]
_servo_pi = [
    {"from": "Brown/Black (GND)",  "to": "GND (Pin 6)",     "color": "black"},
    {"from": "Red (VCC)",          "to": "5V (Pin 2)",      "color": "red",    "note": "Use dedicated 5V supply for multiple servos"},
    {"from": "Orange/Yellow (SIG)","to": "GPIO18 (Pin 12)", "color": "orange", "note": "Hardware PWM pin"}
]
wire('Servo',  {"Arduino": _servo_arduino, "Raspberry Pi": _servo_pi})
wire('SG90',   {"Arduino": _servo_arduino, "Raspberry Pi": _servo_pi})
wire('MG90S',  {"Arduino": _servo_arduino, "Raspberry Pi": _servo_pi})
wire('MG996R', {"Arduino": _servo_arduino, "Raspberry Pi": _servo_pi})

wire('28BYJ', {
    "Arduino": [
        {"from": "VCC (+5V)",  "to": "5V external", "color": "red",    "note": "Use external 5V — not Arduino"},
        {"from": "GND",        "to": "GND",         "color": "black"},
        {"from": "IN1",        "to": "D8",          "color": "blue"},
        {"from": "IN2",        "to": "D9",          "color": "green"},
        {"from": "IN3",        "to": "D10",         "color": "yellow"},
        {"from": "IN4",        "to": "D11",         "color": "orange"}
    ],
    "Raspberry Pi": [
        {"from": "VCC (+5V)",  "to": "5V (Pin 2)",         "color": "red"},
        {"from": "GND",        "to": "GND (Pin 6)",         "color": "black"},
        {"from": "IN1",        "to": "GPIO18 (Pin 12)",     "color": "blue"},
        {"from": "IN2",        "to": "GPIO23 (Pin 16)",     "color": "green"},
        {"from": "IN3",        "to": "GPIO24 (Pin 18)",     "color": "yellow"},
        {"from": "IN4",        "to": "GPIO25 (Pin 22)",     "color": "orange"}
    ]
})

wire('NEMA 17', {
    "Arduino": [
        {"from": "2B",    "to": "A4988 2B",  "color": "blue",   "note": "Motor coil B"},
        {"from": "2A",    "to": "A4988 2A",  "color": "red",    "note": "Motor coil B"},
        {"from": "1A",    "to": "A4988 1A",  "color": "green",  "note": "Motor coil A"},
        {"from": "1B",    "to": "A4988 1B",  "color": "black",  "note": "Motor coil A"},
        {"from": "A4988 STEP", "to": "D3",   "color": "orange", "note": "Step pulse"},
        {"from": "A4988 DIR",  "to": "D2",   "color": "yellow", "note": "Direction"},
        {"from": "A4988 VMOT", "to": "12V",  "color": "red",    "note": "Motor supply 9-12V"},
        {"from": "A4988 GND",  "to": "GND",  "color": "black"}
    ],
    "Raspberry Pi": [
        {"from": "A4988 STEP", "to": "GPIO20 (Pin 38)", "color": "orange", "note": "Step pulse"},
        {"from": "A4988 DIR",  "to": "GPIO21 (Pin 40)", "color": "yellow", "note": "Direction"},
        {"from": "A4988 VMOT", "to": "12V supply",      "color": "red",    "note": "Separate 12V supply"},
        {"from": "A4988 GND",  "to": "GND (Pin 6)",     "color": "black",  "note": "Shared ground"},
        {"from": "A4988 VDD",  "to": "3.3V (Pin 1)",    "color": "red",    "note": "Logic supply"}
    ]
})

wire('L298N', {
    "Arduino": [
        {"from": "12V",   "to": "9-12V external", "color": "red",    "note": "Motor supply"},
        {"from": "GND",   "to": "GND",            "color": "black",  "note": "Shared ground"},
        {"from": "5V",    "to": "5V (or Arduino)","color": "red",    "note": "Logic supply (jumper on = draws from 12V)"},
        {"from": "ENA",   "to": "D5 (PWM)",       "color": "orange", "note": "Motor A speed"},
        {"from": "IN1",   "to": "D6",             "color": "blue",   "note": "Motor A direction"},
        {"from": "IN2",   "to": "D7",             "color": "green",  "note": "Motor A direction"},
        {"from": "OUT1/2","to": "Motor A",         "color": "gray",   "note": "Motor A terminals"}
    ],
    "Raspberry Pi": [
        {"from": "12V",   "to": "12V external",   "color": "red",    "note": "Motor supply"},
        {"from": "GND",   "to": "GND (Pin 6)",    "color": "black",  "note": "Shared ground"},
        {"from": "ENA",   "to": "GPIO12 (Pin 32)","color": "orange", "note": "PWM speed control"},
        {"from": "IN1",   "to": "GPIO20 (Pin 38)","color": "blue",   "note": "Direction"},
        {"from": "IN2",   "to": "GPIO21 (Pin 40)","color": "green",  "note": "Direction"}
    ]
})

wire('Relay', {
    "Arduino": [
        {"from": "VCC",  "to": "5V",   "color": "red"},
        {"from": "GND",  "to": "GND",  "color": "black"},
        {"from": "IN",   "to": "D7",   "color": "blue",   "note": "Active LOW — LOW = relay ON"}
    ],
    "Raspberry Pi": [
        {"from": "VCC",  "to": "5V (Pin 2)",       "color": "red"},
        {"from": "GND",  "to": "GND (Pin 6)",       "color": "black"},
        {"from": "IN",   "to": "GPIO17 (Pin 11)",   "color": "blue",   "note": "Active LOW — LOW = relay ON"}
    ]
})


# ════════════════════════════════════════════════════════
# COMMUNICATION
# ════════════════════════════════════════════════════════

wire('HC-05', {
    "Arduino": [
        {"from": "VCC",  "to": "5V",   "color": "red"},
        {"from": "GND",  "to": "GND",  "color": "black"},
        {"from": "TXD",  "to": "D10",  "color": "blue",   "note": "SoftwareSerial RX"},
        {"from": "RXD",  "to": "D11",  "color": "green",  "note": "SoftwareSerial TX via 1kΩ+2kΩ divider"}
    ],
    "Raspberry Pi": [
        {"from": "VCC",  "to": "5V (Pin 2)",          "color": "red"},
        {"from": "GND",  "to": "GND (Pin 6)",          "color": "black"},
        {"from": "TXD",  "to": "GPIO15/RXD (Pin 10)", "color": "blue",  "note": "UART RX"},
        {"from": "RXD",  "to": "GPIO14/TXD (Pin 8)",  "color": "green", "note": "UART TX"}
    ]
})

wire('HC-06', {
    "Arduino": [
        {"from": "VCC",  "to": "5V",   "color": "red"},
        {"from": "GND",  "to": "GND",  "color": "black"},
        {"from": "TXD",  "to": "D10",  "color": "blue",   "note": "SoftwareSerial RX"},
        {"from": "RXD",  "to": "D11",  "color": "green",  "note": "SoftwareSerial TX via 1kΩ+2kΩ divider"}
    ],
    "Raspberry Pi": [
        {"from": "VCC",  "to": "5V (Pin 2)",          "color": "red"},
        {"from": "GND",  "to": "GND (Pin 6)",          "color": "black"},
        {"from": "TXD",  "to": "GPIO15/RXD (Pin 10)", "color": "blue"},
        {"from": "RXD",  "to": "GPIO14/TXD (Pin 8)",  "color": "green"}
    ]
})

wire('nRF24', {
    "Arduino": [
        {"from": "VCC",   "to": "3.3V",  "color": "red",    "note": "Must be 3.3V — not 5V"},
        {"from": "GND",   "to": "GND",   "color": "black"},
        {"from": "CE",    "to": "D9",    "color": "orange", "note": "Chip enable"},
        {"from": "CSN",   "to": "D10",   "color": "blue",   "note": "SPI chip select"},
        {"from": "SCK",   "to": "D13",   "color": "yellow", "note": "SPI clock"},
        {"from": "MOSI",  "to": "D11",   "color": "green",  "note": "SPI data in"},
        {"from": "MISO",  "to": "D12",   "color": "purple", "note": "SPI data out"}
    ],
    "Raspberry Pi": [
        {"from": "VCC",   "to": "3.3V (Pin 1)",        "color": "red"},
        {"from": "GND",   "to": "GND (Pin 6)",          "color": "black"},
        {"from": "CE",    "to": "GPIO17 (Pin 11)",      "color": "orange"},
        {"from": "CSN",   "to": "GPIO8/CE0 (Pin 24)",   "color": "blue"},
        {"from": "SCK",   "to": "GPIO11/CLK (Pin 23)",  "color": "yellow"},
        {"from": "MOSI",  "to": "GPIO10/MOSI (Pin 19)", "color": "green"},
        {"from": "MISO",  "to": "GPIO9/MISO (Pin 21)",  "color": "purple"}
    ]
})

wire('GPS', {
    "Arduino": [
        {"from": "VCC",  "to": "5V",   "color": "red"},
        {"from": "GND",  "to": "GND",  "color": "black"},
        {"from": "TX",   "to": "D4",   "color": "blue",   "note": "SoftwareSerial RX"},
        {"from": "RX",   "to": "D3",   "color": "green",  "note": "SoftwareSerial TX"}
    ],
    "Raspberry Pi": [
        {"from": "VCC",  "to": "3.3V (Pin 1)",        "color": "red"},
        {"from": "GND",  "to": "GND (Pin 6)",          "color": "black"},
        {"from": "TX",   "to": "GPIO15/RXD (Pin 10)",  "color": "blue",  "note": "UART RX"},
        {"from": "RX",   "to": "GPIO14/TXD (Pin 8)",   "color": "green", "note": "UART TX"}
    ]
})


# ════════════════════════════════════════════════════════
# COMBO / MULTI-FUNCTION
# ════════════════════════════════════════════════════════

_imu_i2c_arduino = [
    {"from": "VCC",  "to": "3.3V or 5V", "color": "red"},
    {"from": "GND",  "to": "GND",         "color": "black"},
    {"from": "SDA",  "to": "A4",          "color": "blue",   "note": "I2C data"},
    {"from": "SCL",  "to": "A5",          "color": "yellow", "note": "I2C clock"}
]
_imu_i2c_pi = [
    {"from": "VCC",  "to": "3.3V (Pin 1)",      "color": "red"},
    {"from": "GND",  "to": "GND (Pin 6)",        "color": "black"},
    {"from": "SDA",  "to": "GPIO2/SDA (Pin 3)",  "color": "blue",   "note": "I2C data"},
    {"from": "SCL",  "to": "GPIO3/SCL (Pin 5)",  "color": "yellow", "note": "I2C clock"}
]
wire('MPU-6050', {"Arduino": _imu_i2c_arduino, "Raspberry Pi": _imu_i2c_pi})
wire('MPU6050',  {"Arduino": _imu_i2c_arduino, "Raspberry Pi": _imu_i2c_pi})
wire('BNO055',   {"Arduino": _imu_i2c_arduino, "Raspberry Pi": _imu_i2c_pi})

wire('SD Card', {
    "Arduino": [
        {"from": "VCC",   "to": "5V",   "color": "red"},
        {"from": "GND",   "to": "GND",  "color": "black"},
        {"from": "CS",    "to": "D10",  "color": "blue",   "note": "Chip select"},
        {"from": "MOSI",  "to": "D11",  "color": "green",  "note": "SPI data in"},
        {"from": "MISO",  "to": "D12",  "color": "purple", "note": "SPI data out"},
        {"from": "CLK",   "to": "D13",  "color": "yellow", "note": "SPI clock"}
    ],
    "Raspberry Pi": [
        {"from": "VCC",   "to": "3.3V (Pin 1)",        "color": "red"},
        {"from": "GND",   "to": "GND (Pin 6)",          "color": "black"},
        {"from": "CS",    "to": "GPIO8/CE0 (Pin 24)",   "color": "blue"},
        {"from": "MOSI",  "to": "GPIO10/MOSI (Pin 19)", "color": "green"},
        {"from": "MISO",  "to": "GPIO9/MISO (Pin 21)",  "color": "purple"},
        {"from": "CLK",   "to": "GPIO11/CLK (Pin 23)",  "color": "yellow"}
    ]
})

wire('RTC', {
    "Arduino": [
        {"from": "VCC",  "to": "3.3V or 5V", "color": "red"},
        {"from": "GND",  "to": "GND",         "color": "black"},
        {"from": "SDA",  "to": "A4",          "color": "blue",   "note": "I2C data"},
        {"from": "SCL",  "to": "A5",          "color": "yellow", "note": "I2C clock"}
    ],
    "Raspberry Pi": [
        {"from": "VCC",  "to": "3.3V (Pin 1)",      "color": "red"},
        {"from": "GND",  "to": "GND (Pin 6)",        "color": "black"},
        {"from": "SDA",  "to": "GPIO2/SDA (Pin 3)",  "color": "blue",   "note": "I2C data"},
        {"from": "SCL",  "to": "GPIO3/SCL (Pin 5)",  "color": "yellow", "note": "I2C clock"}
    ]
})


# ════════════════════════════════════════════════════════
# AUDIO
# ════════════════════════════════════════════════════════

wire('Buzzer', {
    "Arduino": [
        {"from": "+",    "to": "D8",   "color": "blue",  "note": "Use tone() for passive, digitalWrite() for active"},
        {"from": "-",    "to": "GND",  "color": "black"}
    ],
    "Raspberry Pi": [
        {"from": "+",    "to": "GPIO18 (Pin 12)", "color": "blue",  "note": "PWM pin for passive buzzer"},
        {"from": "-",    "to": "GND (Pin 6)",     "color": "black"}
    ]
})

wire('DFPlayer', {
    "Arduino": [
        {"from": "VCC",    "to": "5V",   "color": "red"},
        {"from": "GND",    "to": "GND",  "color": "black"},
        {"from": "RX",     "to": "D11",  "color": "blue",   "note": "Through 1kΩ resistor"},
        {"from": "TX",     "to": "D10",  "color": "green"},
        {"from": "SPK_1",  "to": "Speaker+", "color": "orange"},
        {"from": "SPK_2",  "to": "Speaker−", "color": "gray"}
    ],
    "Raspberry Pi": [
        {"from": "VCC",    "to": "5V (Pin 2)",         "color": "red"},
        {"from": "GND",    "to": "GND (Pin 6)",         "color": "black"},
        {"from": "RX",     "to": "GPIO14/TXD (Pin 8)", "color": "blue"},
        {"from": "TX",     "to": "GPIO15/RXD (Pin 10)","color": "green"},
        {"from": "SPK_1",  "to": "Speaker+",           "color": "orange"},
        {"from": "SPK_2",  "to": "Speaker−",           "color": "gray"}
    ]
})

wire('MAX4466', {
    "Arduino": [
        {"from": "VCC",  "to": "3.3V or 5V", "color": "red"},
        {"from": "GND",  "to": "GND",         "color": "black"},
        {"from": "OUT",  "to": "A0",          "color": "blue",   "note": "Analog audio signal biased at VCC/2"}
    ],
    "Raspberry Pi": [
        {"from": "VCC",  "to": "3.3V (Pin 1)", "color": "red"},
        {"from": "GND",  "to": "GND (Pin 6)",  "color": "black"},
        {"from": "OUT",  "to": "MCP3008 CH0",  "color": "blue",  "note": "Analog — needs ADC chip"}
    ]
})


# ════════════════════════════════════════════════════════
# POWER
# ════════════════════════════════════════════════════════

wire('TP4056', {
    "Arduino": [
        {"from": "USB IN",  "to": "USB charger",   "color": "red",   "note": "5V charging input"},
        {"from": "B+",      "to": "LiPo positive", "color": "red",   "note": "Battery connection"},
        {"from": "B−",      "to": "LiPo negative", "color": "black"},
        {"from": "OUT+",    "to": "Circuit VCC",   "color": "orange","note": "Protected output (boards with DW01)"},
        {"from": "OUT−",    "to": "Circuit GND",   "color": "black"}
    ],
    "Raspberry Pi": [
        {"from": "USB IN",  "to": "USB charger",   "color": "red",   "note": "5V charging input"},
        {"from": "B+",      "to": "LiPo positive", "color": "red"},
        {"from": "B−",      "to": "LiPo negative", "color": "black"},
        {"from": "OUT+",    "to": "Buck converter IN+", "color": "orange", "note": "→ Buck → 5.1V → Pi 5V pin"},
        {"from": "OUT−",    "to": "Buck converter IN−", "color": "black"}
    ]
})


# ════════════════════════════════════════════════════════
# SUMMARY
# ════════════════════════════════════════════════════════

with app.app_context():
    total = Item.query.count()
    with_wiring = Item.query.filter(
        Item.wiring_data.isnot(None),
        Item.wiring_data != ''
    ).count()

print(f"""
{'═'*55}
Wiring data seeding complete.
  Updated:           {updated}
  Skipped:           {skipped} (already had wiring data)
  Items with wiring: {with_wiring} / {total}

To overwrite existing data: python seed_wiring.py --overwrite
{'═'*55}
""")
