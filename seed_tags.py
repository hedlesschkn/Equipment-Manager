"""
Seed searchable synonym tags for all items.
Run from Equipment Manager folder (venv active):
    python seed_tags.py

Tags let users search natural-language terms and still find the right item.
Example: searching "magnet" finds the Hall Effect sensor.
"""
from __future__ import annotations
import os, sys
sys.path.insert(0, os.path.dirname(__file__))

from app import create_app
from app.models import db, Item, ItemTag

app = create_app('development')

added = 0

def tag(pattern: str, *tags: str):
    """Add tags to all items whose name contains pattern (case-insensitive)."""
    global added
    with app.app_context():
        items = Item.query.filter(Item.name.ilike(f'%{pattern}%')).all()
        for item in items:
            existing = {t.tag for t in item.tags}
            for t in tags:
                t = t.strip().lower()
                if t and t not in existing:
                    db.session.add(ItemTag(item_id=item.id, tag=t))
                    existing.add(t)
                    added += 1
        db.session.commit()

def tag_exact(name: str, *tags: str):
    """Add tags to a single item by exact name match."""
    global added
    with app.app_context():
        item = Item.query.filter(Item.name.ilike(name)).first()
        if not item:
            return
        existing = {t.tag for t in item.tags}
        for t in tags:
            t = t.strip().lower()
            if t and t not in existing:
                db.session.add(ItemTag(item_id=item.id, tag=t))
                existing.add(t)
                added += 1
        db.session.commit()


# ═══════════════════════════════════════════════════════
# SENSORS — Distance / Proximity
# ═══════════════════════════════════════════════════════
tag('HC-SR04',      'ultrasonic', 'distance', 'sonar', 'ranging', 'obstacle',
                    'proximity', 'echo', 'trigger', 'ping')
tag('E18-D80NK',    'infrared', 'ir', 'proximity', 'obstacle', 'distance',
                    'line follow', 'robot', 'detect')
tag('GP2Y0',        'infrared', 'ir', 'sharp', 'distance', 'analog',
                    'proximity', 'obstacle', 'ranging')
tag('VL6180X',      'time of flight', 'tof', 'laser', 'distance', 'lidar',
                    'proximity', 'gesture', 'ambient light', 'i2c')
tag('VL53',         'time of flight', 'tof', 'laser', 'lidar', 'distance',
                    'proximity', 'i2c')

# ═══════════════════════════════════════════════════════
# SENSORS — Environment
# ═══════════════════════════════════════════════════════
tag('DHT11',        'temperature', 'humidity', 'weather', 'climate',
                    'moisture', 'air', 'heat', 'thermo')
tag('DHT22',        'temperature', 'humidity', 'weather', 'climate',
                    'moisture', 'air', 'heat', 'thermo', 'am2302')
tag('BME280',       'temperature', 'humidity', 'pressure', 'altitude',
                    'weather', 'climate', 'barometer', 'bosch', 'i2c', 'spi')
tag('BMP180',       'pressure', 'altitude', 'barometer', 'weather',
                    'temperature', 'i2c')
tag('BMP280',       'pressure', 'altitude', 'barometer', 'weather',
                    'temperature', 'i2c')
tag('DS18B20',      'temperature', 'waterproof', 'one-wire', '1-wire',
                    'probe', 'thermometer', 'dallas', 'maxim', 'liquid')
tag('LM35',         'temperature', 'analog', 'thermometer', 'linear',
                    'ti', 'texas instruments')
tag('MQ-',          'gas', 'smoke', 'air quality', 'sensor', 'analog',
                    'detect', 'fumes', 'hazard')
tag('MQ-2',         'smoke', 'lpg', 'butane', 'flammable', 'fire')
tag('MQ-3',         'alcohol', 'ethanol', 'breathalyser', 'drunk')
tag('MQ-7',         'carbon monoxide', 'co', 'toxic gas')
tag('MQ-135',       'air quality', 'co2', 'ammonia', 'benzene', 'pollution')
tag('CCS811',       'air quality', 'tvoc', 'co2', 'voc', 'volatile',
                    'organic compounds', 'i2c')
tag('SGP30',        'air quality', 'tvoc', 'co2', 'voc', 'i2c')
tag('BH1750',       'light', 'lux', 'luminance', 'ambient', 'brightness', 'i2c')
tag('TSL2561',      'light', 'lux', 'luminance', 'ambient', 'brightness', 'i2c')
tag('UV',           'ultraviolet', 'uv index', 'sun', 'sunlight', 'radiation')

# ═══════════════════════════════════════════════════════
# SENSORS — Human Interface & Bio
# ═══════════════════════════════════════════════════════
tag('Keypad',       'buttons', 'matrix', 'input', 'number pad', 'password',
                    'membrane', 'press', 'keyboard')
tag('Joystick',     'analog', 'game', 'control', 'x y axis', 'thumbstick',
                    'direction', 'robot control', 'ky-023')
tag('Rotary Encoder','knob', 'dial', 'volume', 'scroll', 'click', 'turn',
                    'incremental', 'ky-040', 'position')
tag('RFID',         'card', 'nfc', 'tag', 'scan', 'access control',
                    'mfrc522', 'id', 'contactless', '13.56 mhz', 'security')
tag('Fingerprint',  'biometric', 'identity', 'security', 'unlock',
                    'scan', 'recognition', 'touch', 'access')
tag('Pulse',        'heart rate', 'heartbeat', 'bpm', 'biometric',
                    'health', 'medical', 'finger', 'blood')
tag('APDS',         'gesture', 'proximity', 'color', 'rgb', 'motion',
                    'wave', 'hand', 'detect', 'ambient light')
tag('Gesture',      'gesture', 'hand', 'wave', 'motion', 'detect',
                    'proximity', 'touchless')
tag('Touch',        'capacitive', 'tap', 'contact', 'press', 'input')
tag('Hall Effect',  'magnet', 'magnetic', 'field', 'flux', 'ky-003',
                    'rpm', 'speed', 'rotation', 'switch')
tag('Reed Switch',  'magnet', 'magnetic', 'door', 'contact', 'normally open',
                    'security', 'detect')
tag('PIR',          'motion', 'movement', 'infrared', 'ir', 'passive',
                    'people', 'detect', 'intruder', 'alarm', 'hc-sr501')

# ═══════════════════════════════════════════════════════
# DISPLAYS
# ═══════════════════════════════════════════════════════
tag('OLED',         'display', 'screen', 'ssd1306', 'i2c', 'monochrome',
                    'white', 'blue', 'tiny', '0.96', 'graphic')
tag('LCD 16',       'display', 'screen', 'liquid crystal', 'i2c', 'backlight',
                    '16x2', '1602', 'text', 'characters')
tag('LCD 20',       'display', 'screen', 'liquid crystal', 'i2c', 'backlight',
                    '20x4', '2004', 'text', 'characters')
tag('TFT',          'display', 'screen', 'color', 'graphic', 'spi',
                    'ili9341', 'st7735', 'touch', 'pixels')
tag('MAX7219',      'led matrix', 'dot matrix', '8x8', 'display',
                    'seven segment', 'spi', 'cascading')
tag('7-Segment',    'display', 'number', 'digit', 'tm1637', 'count',
                    'clock', 'seven segment', 'numeric')
tag('E-Paper',      'e-ink', 'epaper', 'display', 'low power',
                    'bistable', 'waveshare', 'refresh')
tag('Neopixel',     'ws2812', 'rgb led', 'addressable', 'strip', 'ring',
                    'color', 'light', 'animation')
tag('WS2812',       'neopixel', 'rgb led', 'addressable', 'strip',
                    'color', 'light', 'animation', 'smart led')

# ═══════════════════════════════════════════════════════
# ACTUATION
# ═══════════════════════════════════════════════════════
tag('Servo',        'servo motor', 'pwm', 'rotation', 'angle', 'arm',
                    'robot', 'control', 'rc', 'position')
tag('SG90',         'servo', 'micro servo', 'small', 'lightweight',
                    'tower pro', 'pwm', '9g')
tag('MG90S',        'servo', 'micro servo', 'metal gear', 'strong',
                    'tower pro', 'pwm')
tag('MG996R',       'servo', 'high torque', 'metal gear', 'robot arm',
                    'tower pro', 'strong', 'pwm')
tag('Stepper Motor','stepper', 'step', 'precise', 'cnc', 'positioning',
                    '3d printer', 'nema', 'motor', 'rotate')
tag('28BYJ',        'stepper', 'unipolar', '5v', 'small', 'uln2003',
                    'gear', 'motor', '28byj-48')
tag('NEMA 17',      'stepper', 'bipolar', '3d printer', 'cnc', 'strong',
                    'motor', 'precise', 'nema17')
tag('DC Motor',     'motor', 'spin', 'drive', 'wheel', 'robot',
                    'propeller', 'fan', 'brushed')
tag('L298N',        'motor driver', 'h-bridge', 'dual', 'dc motor',
                    'stepper', 'pwm', 'direction', 'l298')
tag('L293D',        'motor driver', 'h-bridge', 'dual', 'dc motor',
                    'shield', 'ic', 'l293')
tag('A4988',        'stepper driver', 'step', 'microstepping', 'pololu',
                    'nema 17', 'cnc', '3d printer')
tag('DRV8825',      'stepper driver', 'step', 'microstepping', 'pololu',
                    'nema 17', 'cnc', '3d printer', 'high current')
tag('Relay',        'switch', 'ac', 'mains', 'control', 'on off',
                    'load', 'power', 'opto', 'isolation', 'normally open')
tag('Solenoid',     'valve', 'linear', 'push pull', 'actuator',
                    'click', 'lock', 'water valve', 'air valve')
tag('Linear Actuator','electric', 'push', 'pull', 'extend', 'retract',
                    'motor', 'linear', 'stroke')
tag('ESC',          'electronic speed controller', 'brushless', 'drone',
                    'motor', 'rc', 'pwm', 'flight controller')

# ═══════════════════════════════════════════════════════
# COMMUNICATION
# ═══════════════════════════════════════════════════════
tag('HC-05',        'bluetooth', 'wireless', 'serial', 'uart', 'rf',
                    'module', 'slave master', 'pair', 'phone')
tag('HC-06',        'bluetooth', 'wireless', 'serial', 'uart', 'rf',
                    'module', 'slave', 'pair', 'phone')
tag('nRF24',        'rf', '2.4ghz', 'wireless', 'transceiver', 'spi',
                    'radio', 'nordic', 'long range', 'mesh')
tag('LoRa',         'long range', 'rf', 'wireless', 'ism', 'low power',
                    'sx1278', 'ra-02', 'lpwan', 'iot', '433mhz')
tag('IR Transmit',  'infrared', 'ir', 'remote', 'tv', 'control',
                    'blaster', 'send', 'nec', 'pwm')
tag('IR Receiv',    'infrared', 'ir', 'remote', 'tv', 'decode',
                    'tsop', 'receive', 'nec', 'signal')
tag('RS485',        'serial', 'differential', 'bus', 'industrial',
                    'modbus', 'long cable', 'max485')
tag('CAN Bus',      'can', 'automotive', 'obd', 'protocol', 'bus',
                    'differential', 'mcp2515', 'industrial')
tag('Ethernet',     'network', 'lan', 'tcp', 'udp', 'wired',
                    'w5100', 'w5500', 'ip', 'internet', 'rj45')
tag('WiFi',         'wireless', 'network', 'internet', 'tcp', 'udp',
                    'http', 'iot', 'esp8266', 'esp32')

# ═══════════════════════════════════════════════════════
# MICROCONTROLLERS
# ═══════════════════════════════════════════════════════
tag('Arduino Uno',  'arduino', 'microcontroller', 'mcu', 'atmega328',
                    'usb', 'beginner', 'shield', '5v', 'digital', 'analog')
tag('Arduino Mega', 'arduino', 'microcontroller', 'mcu', 'atmega2560',
                    'large', 'many pins', 'uart', 'shield', '5v')
tag('Arduino Nano', 'arduino', 'microcontroller', 'mcu', 'atmega328',
                    'small', 'breadboard', 'usb', '5v', 'compact')
tag('Pro Micro',    'arduino', 'microcontroller', 'mcu', 'atmega32u4',
                    'usb hid', 'keyboard', 'mouse', 'tiny', 'leonardo')
tag('Digispark',    'attiny85', 'tiny', 'small', 'usb', 'arduino',
                    'microcontroller', 'cheap', 'minimal')
tag('ESPDuino',     'esp8266', 'wifi', 'arduino', 'shield', 'wireless',
                    'iot', 'internet')
tag('ESP8266',      'wifi', 'wireless', 'microcontroller', 'mcu',
                    'nodemcu', 'iot', 'internet', 'web server', 'small')
tag('ESP32',        'wifi', 'bluetooth', 'wireless', 'microcontroller',
                    'mcu', 'iot', 'dual core', 'fast', 'touch', 'adc', 'dac')
tag('Raspberry Pi 4','raspberry pi', 'pi', 'linux', 'computer', 'sbc',
                    'single board', 'gpio', 'hdmi', 'usb', 'powerful')
tag('Raspberry Pi 3','raspberry pi', 'pi', 'linux', 'computer', 'sbc',
                    'single board', 'gpio', 'wifi', 'bluetooth')
tag('Raspberry Pi Pico','pico', 'rp2040', 'micropython', 'dual core',
                    'microcontroller', 'tiny', 'pwm', 'pio', 'cheap')
tag('STM32',        'arm', 'cortex', 'microcontroller', 'mcu', 'fast',
                    'blue pill', 'st', 'powerful', '32-bit')
tag('Teensy',       'arm', 'cortex', 'microcontroller', 'mcu', 'usb',
                    'audio', 'fast', 'pjrc', 'dsp')

# ═══════════════════════════════════════════════════════
# INTERFACE & SHIELDS
# ═══════════════════════════════════════════════════════
tag('SD Card',      'storage', 'memory', 'file', 'data logging',
                    'fat', 'spi', 'microsd', 'save')
tag('RTC',          'real time clock', 'time', 'date', 'clock',
                    'ds3231', 'ds1307', 'battery backup', 'alarm', 'schedule')
tag('Level Shift',  '3.3v', '5v', 'logic', 'translate', 'voltage',
                    'bss138', 'bidirectional', 'interface')
tag('TCA9548',      'i2c multiplexer', 'mux', 'multiple', 'same address',
                    'expand', 'hub', 'i2c')
tag('Ethernet Shield','network', 'wired', 'lan', 'internet', 'tcp',
                    'w5100', 'arduino shield')
tag('Motor Shield', 'motor driver', 'arduino shield', 'dc motor',
                    'stepper', 'l293', 'l298', 'pwm')
tag('Proto Shield', 'prototyping', 'breadboard', 'solder', 'custom',
                    'arduino shield', 'perf board')
tag('I2C',          'protocol', 'two wire', 'sda', 'scl', 'interface',
                    'serial', 'bus', 'address')
tag('SPI',          'protocol', 'serial', 'mosi', 'miso', 'sck', 'cs',
                    'interface', 'bus', 'fast')
tag('UART',         'serial', 'tx', 'rx', 'protocol', 'async',
                    'com port', 'usb serial', '9600', 'baud')

# ═══════════════════════════════════════════════════════
# POWER
# ═══════════════════════════════════════════════════════
tag('Buck',         'step down', 'voltage', 'regulator', 'power',
                    'dc dc', 'converter', 'lm2596', 'mp1584', 'efficient')
tag('Boost',        'step up', 'voltage', 'power', 'dc dc',
                    'converter', 'increase', 'battery')
tag('TP4056',       'lipo', 'charger', 'lithium', 'battery',
                    'charge', 'usb', '18650', 'protection')
tag('Battery Holder','battery', 'aa', 'aaa', '18650', 'power',
                    'portable', 'holder', 'cell')
tag('LM7805',       'voltage regulator', '5v', 'linear', 'power',
                    'to-220', 'fixed', 'regulate')
tag('AMS1117',      'voltage regulator', '3.3v', 'linear', 'power',
                    'ldo', 'smd', 'regulate')
tag('Solar',        'solar panel', 'photovoltaic', 'pv', 'sun',
                    'energy', 'renewable', 'charge')

# ═══════════════════════════════════════════════════════
# AUDIO & SOUND
# ═══════════════════════════════════════════════════════
tag('Buzzer',       'beep', 'sound', 'tone', 'alarm', 'piezo',
                    'audio', 'alert', 'notify', 'buzz')
tag('DFPlayer',     'mp3', 'audio', 'sound', 'music', 'play',
                    'speaker', 'sd card', 'uart', 'dfplayer mini')
tag('MAX4466',      'microphone', 'mic', 'audio', 'sound', 'amplifier',
                    'analog', 'detect', 'voice', 'noise')
tag('Sound Sensor', 'microphone', 'mic', 'audio', 'detect', 'clap',
                    'noise', 'level', 'ky-038')
tag('Speaker',      'audio', 'sound', 'play', 'amplifier', 'tone',
                    'music', 'voice', 'output')
tag('Amplifier',    'audio', 'amp', 'speaker', 'sound',
                    'max98357', 'i2s', 'gain', 'volume')

# ═══════════════════════════════════════════════════════
# VISION
# ═══════════════════════════════════════════════════════
tag('Camera',       'vision', 'image', 'photo', 'capture', 'stream',
                    'video', 'cv', 'object detect')
tag('OV7670',       'camera', 'vision', 'image', 'vga', 'dvp',
                    'parallel', 'sccb', 'i2c')
tag('Pixy',         'camera', 'vision', 'object tracking', 'color',
                    'smart', 'spi', 'i2c', 'uart', 'pixy2', 'line tracking')
tag('ESP-CAM',      'camera', 'wifi', 'esp32', 'stream', 'vision',
                    'ov2640', 'face detect', 'photo')

# ═══════════════════════════════════════════════════════
# COMBO / MULTI-FUNCTION
# ═══════════════════════════════════════════════════════
tag('MPU-6050',     'imu', 'accelerometer', 'gyroscope', 'motion',
                    'tilt', 'angle', 'balance', 'robot', 'i2c', '6dof', 'gy-521')
tag('BNO055',       'imu', 'accelerometer', 'gyroscope', 'magnetometer',
                    'compass', 'orientation', 'absolute', '9dof', 'i2c')
tag('GPS',          'location', 'latitude', 'longitude', 'satellite',
                    'navigation', 'nmea', 'neo-6m', 'position', 'track')
tag('NEO-6M',       'gps', 'location', 'satellite', 'navigation',
                    'ublox', 'uart', 'nmea', 'antenna', 'geo')
tag('LSM9DS',       'imu', 'accelerometer', 'gyroscope', 'magnetometer',
                    '9dof', 'i2c', 'spi', 'compass')
tag('ICM-20948',    'imu', 'accelerometer', 'gyroscope', 'magnetometer',
                    '9dof', 'i2c', 'spi')
tag('HMC5883',      'magnetometer', 'compass', 'magnetic', 'heading',
                    'direction', 'north', 'i2c')
tag('QMC5883',      'magnetometer', 'compass', 'magnetic', 'heading', 'i2c')

# ═══════════════════════════════════════════════════════
# TOOLS
# ═══════════════════════════════════════════════════════
tag('Soldering',    'solder', 'iron', 'heat', 'join', 'electronics',
                    'tip', 'flux', 'tin', 'wire')
tag('YIHUA',        'soldering', 'solder', 'station', 'iron', 'hot air',
                    'reflow', 'rework')
tag('Bandsaw',      'saw', 'cut', 'wood', 'blade', 'bench',
                    'tool', 'cutting', 'wen')
tag('Shapeoko',     'cnc', 'router', 'cut', 'mill', 'carve',
                    'wood', 'aluminum', 'g-code', 'carbide3d')
tag('3D Print',     'printer', 'fdm', 'filament', 'pla', 'abs',
                    'petg', 'model', 'layer', 'slicer', 'additive')
tag('Laser',        'laser cutter', 'engrave', 'cut', 'wood', 'acrylic',
                    'burn', 'vector', 'etch', 'co2')
tag('Multimeter',   'volt', 'amp', 'ohm', 'measure', 'test',
                    'probe', 'continuity', 'resistance', 'current', 'dmm')
tag('Oscilloscope', 'signal', 'waveform', 'frequency', 'scope',
                    'measure', 'debug', 'analog', 'probe', 'dso')
tag('Power Supply', 'bench supply', 'dc', 'adjustable', 'voltage',
                    'current', 'lab supply', 'psu')

# ═══════════════════════════════════════════════════════
# CONSUMABLES
# ═══════════════════════════════════════════════════════
tag('PLA',          '3d print', 'filament', 'plastic', 'fdm', 'bioplastic', 'common')
tag('PETG',         '3d print', 'filament', 'plastic', 'fdm', 'strong', 'flexible')
tag('ABS',          '3d print', 'filament', 'plastic', 'fdm', 'durable', 'warp')
tag('Filament',     '3d print', 'plastic', 'fdm', 'spool', 'slicer')
tag('Solder',       'tin', 'lead', 'flux', 'wire', 'join', 'electronics', 'melt')
tag('Resistor',     'ohm', 'pull-up', 'pull-down', 'voltage divider',
                    'current limit', 'through hole', 'smd')
tag('Capacitor',    'cap', 'filter', 'bypass', 'electrolytic', 'ceramic',
                    'farad', 'decouple', 'smooth')
tag('Transistor',   'bjt', 'mosfet', 'switch', 'amplify', 'npn', 'pnp', 'gate')
tag('LED',          'light', 'diode', 'indicator', 'blink', 'bright', 'color')
tag('Jumper Wire',  'wire', 'connect', 'breadboard', 'dupont',
                    'male female', 'hook up', 'cable')
tag('Breadboard',   'prototype', 'solderless', 'test', 'connect',
                    'strip', 'rail', 'project', 'circuit')
tag('Acrylic',      'laser cut', 'clear', 'plastic', 'sheet', 'engraving',
                    'transparent', 'pmma')
tag('Plywood',      'laser cut', 'wood', 'sheet', 'cnc', 'mdf', 'cut')
tag('Sandpaper',    'sand', 'finish', 'smooth', 'abrasive', 'grit', 'polish')
tag('Fastener',     'screw', 'bolt', 'nut', 'washer', 'm3', 'm4', 'hex')
tag('Drill Bit',    'drill', 'hole', 'cutting', 'twist', 'hss', 'diameter')
tag('Epoxy',        'glue', 'adhesive', 'bond', 'two-part', 'strong', 'resin')
tag('Hot Glue',     'glue', 'adhesive', 'gun', 'stick', 'bond', 'fast')

# ═══════════════════════════════════════════════════════
# SUMMARY
# ═══════════════════════════════════════════════════════
with app.app_context():
    total_items = Item.query.count()
    tagged_items = db.session.query(Item.id).join(Item.tags).distinct().count()

print(f"""
{'═'*55}
Tag seeding complete.
  Tags added:      {added}
  Items with tags: {tagged_items} / {total_items}
{'═'*55}
""")
