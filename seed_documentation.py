"""
Seed documentation for all Libib-imported items.
Run once from the Equipment Manager folder (venv active):
    python seed_documentation.py

Uses ## Arduino / ## Raspberry Pi section headers in code_examples so the
detail page renders them as Bootstrap tabs.

Items that already have documentation are skipped unless --overwrite is passed.
"""
from __future__ import annotations
import os, sys, re
sys.path.insert(0, os.path.dirname(__file__))

from app import create_app
from app.models import db, Item

app = create_app('development')

OVERWRITE = '--overwrite' in sys.argv

updated = 0
skipped = 0

def set_docs(pattern: str, documentation: str, code_examples: str, exact: bool = False):
    global updated, skipped
    with app.app_context():
        if exact:
            items = Item.query.filter(Item.name.ilike(pattern)).all()
        else:
            items = Item.query.filter(Item.name.ilike(f'%{pattern}%')).all()
        for item in items:
            if item.documentation and not OVERWRITE:
                skipped += 1
                continue
            item.documentation = documentation.strip()
            item.code_examples  = code_examples.strip()
            print(f'  ✓  {item.name}')
            updated += 1
        db.session.commit()


# ═══════════════════════════════════════════════════════════════
# ACTUATION
# ═══════════════════════════════════════════════════════════════

set_docs('SG90', """
## SG90 Micro Servo

**Type:** PWM servo motor
**Torque:** 1.8 kg·cm (4.8V)
**Speed:** 0.1 s/60° (4.8V)
**Angle:** 0°–180°
**Supply Voltage:** 4.8–6V
**Signal:** PWM 50Hz, 1–2ms pulse width
**Connector:** 3-wire (Brown=GND, Red=VCC, Orange=Signal)

### Notes
- Do **not** power from Arduino 5V pin when using multiple servos — draw a separate 5V supply
- Pulse 1ms = 0°, 1.5ms = 90°, 2ms = 180°
- Datasheet: [Tower Pro SG90](http://www.ee.ic.ac.uk/pcheung/teaching/DE1_EE/stores/sg90_datasheet.pdf)
""", """
## Arduino

```cpp
#include <Servo.h>

Servo myServo;
const int SERVO_PIN = 9;  // Must be PWM-capable pin

void setup() {
  myServo.attach(SERVO_PIN);
}

void loop() {
  myServo.write(0);    delay(1000);
  myServo.write(90);   delay(1000);
  myServo.write(180);  delay(1000);
}
```

## Raspberry Pi

```python
import RPi.GPIO as GPIO
import time

SERVO_PIN = 18  # BCM pin 18 (hardware PWM)

GPIO.setmode(GPIO.BCM)
GPIO.setup(SERVO_PIN, GPIO.OUT)

pwm = GPIO.PWM(SERVO_PIN, 50)  # 50 Hz
pwm.start(0)

def set_angle(angle):
    duty = 2.5 + (angle / 180.0) * 10.0
    pwm.ChangeDutyCycle(duty)
    time.sleep(0.5)
    pwm.ChangeDutyCycle(0)

try:
    for angle in [0, 90, 180, 90]:
        set_angle(angle)
finally:
    pwm.stop()
    GPIO.cleanup()
```
""")

set_docs('MG90S', """
## MG90S Metal Gear Servo

**Type:** PWM servo, metal gears
**Torque:** 2.2 kg·cm (5V)
**Speed:** 0.08 s/60° (5V)
**Angle:** 0°–180°
**Supply Voltage:** 4.8–6V
**Signal:** PWM 50Hz, 1–2ms pulse width

### Notes
- Metal gears give better durability than SG90 under load
- Same PWM interface as all Tower Pro servos
- Suitable for robotics arms and camera gimbals
""", """
## Arduino

```cpp
#include <Servo.h>

Servo myServo;

void setup() {
  myServo.attach(9);
  myServo.write(90);  // center on startup
}

void loop() {
  for (int pos = 0; pos <= 180; pos += 5) {
    myServo.write(pos);
    delay(30);
  }
  for (int pos = 180; pos >= 0; pos -= 5) {
    myServo.write(pos);
    delay(30);
  }
}
```

## Raspberry Pi

```python
from gpiozero import Servo
from time import sleep

servo = Servo(18)  # BCM pin

while True:
    servo.min()
    sleep(1)
    servo.mid()
    sleep(1)
    servo.max()
    sleep(1)
```
""")

set_docs('MG996R', """
## MG996R High-Torque Servo

**Type:** PWM servo, metal gears
**Torque:** 9.4 kg·cm (5V), 11 kg·cm (6V)
**Speed:** 0.17 s/60° (5V)
**Angle:** 0°–180°
**Supply Voltage:** 4.8–7.2V
**Current Stall:** up to 2.5A — use dedicated servo power supply

### Notes
- Always power from a dedicated 5V/6V supply (not the Arduino 5V rail)
- Common in robotic arms and RC vehicles
""", """
## Arduino

```cpp
#include <Servo.h>

Servo arm;

void setup() {
  arm.attach(9, 500, 2500);  // custom pulse range for MG996R
  arm.write(90);
}

void loop() {
  arm.write(0);   delay(1500);
  arm.write(90);  delay(1500);
  arm.write(180); delay(1500);
}
```

## Raspberry Pi

```python
from gpiozero import Servo
from gpiozero.pins.pigpio import PiGPIOFactory
from time import sleep

factory = PiGPIOFactory()
servo = Servo(18, min_pulse_width=0.5/1000, max_pulse_width=2.5/1000,
              pin_factory=factory)

while True:
    servo.min(); sleep(1.5)
    servo.mid(); sleep(1.5)
    servo.max(); sleep(1.5)
```
""")

set_docs('28BYJ', """
## 28BYJ-48 Stepper Motor + ULN2003 Driver

**Type:** Unipolar stepper (4-phase)
**Gear Ratio:** 1:64
**Steps/Revolution:** 2048 (half-step mode)
**Voltage:** 5V DC
**Current:** ~160mA
**Driver board:** ULN2003A (included)

### Wiring (ULN2003 board → Arduino)
| ULN2003 | Arduino |
|---------|---------|
| IN1 | 8 |
| IN2 | 9 |
| IN3 | 10 |
| IN4 | 11 |
| VCC | 5V external |
| GND | GND |

### Notes
- Motor connector plugs directly onto ULN2003 board
- Power from external 5V — do not use Arduino 5V for sustained use
- Datasheet: [28BYJ-48](https://components101.com/motors/28byj-48-stepper-motor)
""", """
## Arduino

```cpp
#include <Stepper.h>

const int STEPS = 2048;
Stepper myStepper(STEPS, 8, 10, 9, 11);  // note pin order

void setup() {
  myStepper.setSpeed(12);  // RPM
}

void loop() {
  myStepper.step(2048);   // one full revolution CW
  delay(500);
  myStepper.step(-2048);  // one full revolution CCW
  delay(500);
}
```

## Raspberry Pi

```python
from RpiMotorLib import RpiMotorLib
import time

# IN1-IN4 on BCM pins
motor = RpiMotorLib.BYJMotor("StepperMotor", "28BYJ")
GPIO_pins = (18, 23, 24, 25)

# Rotate 512 steps (quarter turn) clockwise
motor.motor_run(GPIO_pins, wait=0.001, steps=512,
                ccwise=False, verbose=False, steptype="half")
```
""")

set_docs('NEMA 17', """
## NEMA 17 Stepper Motor

**Frame:** NEMA 17 (42mm × 42mm)
**Step Angle:** 1.8° (200 steps/revolution)
**Typical Voltage:** 12V (with current-limited driver)
**Holding Torque:** ~40 N·cm (varies by model)
**Current:** 1.2–1.7A per phase (check motor label)
**Driver:** Use A4988 or DRV8825 with Vref set to limit current

### Notes
- Never connect directly to Arduino — use a dedicated stepper driver
- Always set Vref on driver before connecting motor
- Disable stepper driver when idle to reduce heat
""", """
## Arduino

```cpp
// Requires A4988 or DRV8825 driver
const int STEP_PIN = 3;
const int DIR_PIN  = 2;
const int EN_PIN   = 8;

void setup() {
  pinMode(STEP_PIN, OUTPUT);
  pinMode(DIR_PIN,  OUTPUT);
  pinMode(EN_PIN,   OUTPUT);
  digitalWrite(EN_PIN, LOW);  // enable driver
}

void step(int steps, bool cw, int delayUs = 800) {
  digitalWrite(DIR_PIN, cw ? HIGH : LOW);
  for (int i = 0; i < abs(steps); i++) {
    digitalWrite(STEP_PIN, HIGH); delayMicroseconds(delayUs);
    digitalWrite(STEP_PIN, LOW);  delayMicroseconds(delayUs);
  }
}

void loop() {
  step(200, true);   delay(500);  // 1 rev CW
  step(200, false);  delay(500);  // 1 rev CCW
}
```

## Raspberry Pi

```python
import RPi.GPIO as GPIO
import time

STEP = 20
DIR  = 21
EN   = 16

GPIO.setmode(GPIO.BCM)
GPIO.setup([STEP, DIR, EN], GPIO.OUT)
GPIO.output(EN, GPIO.LOW)

def rotate(steps, clockwise=True, delay=0.001):
    GPIO.output(DIR, GPIO.HIGH if clockwise else GPIO.LOW)
    for _ in range(steps):
        GPIO.output(STEP, GPIO.HIGH)
        time.sleep(delay)
        GPIO.output(STEP, GPIO.LOW)
        time.sleep(delay)

rotate(200)   # 1 revolution CW
time.sleep(0.5)
rotate(200, clockwise=False)

GPIO.cleanup()
```
""")

set_docs('L298N', """
## L298N Dual H-Bridge Motor Driver

**Input Voltage:** 5–35V (motor supply)
**Logic Voltage:** 5V
**Max Current:** 2A per channel (4A peak)
**Channels:** 2 (A and B)
**Interface:** Digital direction + PWM enable pins
**Onboard regulator:** 5V out (up to 500mA) when jumper installed

### Pinout
| Terminal | Function |
|----------|----------|
| ENA | PWM speed control, Motor A |
| IN1/IN2 | Direction, Motor A |
| IN3/IN4 | Direction, Motor B |
| ENB | PWM speed control, Motor B |
| OUT1/2 | Motor A terminals |
| OUT3/4 | Motor B terminals |
| 12V | Motor supply (5–35V) |
| 5V | Logic 5V (output if jumper on, input if jumper off) |

### Notes
- Remove the 5V jumper when using motor voltage above 12V
- Datasheet: [L298N](https://www.st.com/resource/en/datasheet/l298.pdf)
""", """
## Arduino

```cpp
// Motor A
const int ENA = 5;   // PWM
const int IN1 = 6;
const int IN2 = 7;

void setup() {
  pinMode(ENA, OUTPUT);
  pinMode(IN1, OUTPUT);
  pinMode(IN2, OUTPUT);
}

void motorA(int speed) {
  // speed: -255 to 255
  if (speed > 0) {
    digitalWrite(IN1, HIGH);
    digitalWrite(IN2, LOW);
  } else {
    digitalWrite(IN1, LOW);
    digitalWrite(IN2, HIGH);
    speed = -speed;
  }
  analogWrite(ENA, speed);
}

void loop() {
  motorA(200);  delay(2000);
  motorA(0);    delay(500);
  motorA(-200); delay(2000);
  motorA(0);    delay(500);
}
```

## Raspberry Pi

```python
import RPi.GPIO as GPIO
import time

ENA, IN1, IN2 = 12, 20, 21   # BCM

GPIO.setmode(GPIO.BCM)
GPIO.setup([ENA, IN1, IN2], GPIO.OUT)

pwm = GPIO.PWM(ENA, 1000)
pwm.start(0)

def drive(speed):
    if speed >= 0:
        GPIO.output(IN1, GPIO.HIGH)
        GPIO.output(IN2, GPIO.LOW)
    else:
        GPIO.output(IN1, GPIO.LOW)
        GPIO.output(IN2, GPIO.HIGH)
        speed = -speed
    pwm.ChangeDutyCycle(min(speed, 100))

drive(75)   ; time.sleep(2)
drive(0)    ; time.sleep(0.5)
drive(-75)  ; time.sleep(2)
drive(0)

pwm.stop()
GPIO.cleanup()
```
""")

set_docs('A4988', """
## A4988 Stepper Motor Driver

**Max Current:** 2A per phase (with heatsink)
**Voltage:** 8–35V motor supply, 3.3–5V logic
**Microstepping:** Full, 1/2, 1/4, 1/8, 1/16
**Interface:** STEP/DIR
**Package:** Pololu-style 16-pin breakout

### Wiring
| A4988 Pin | Connect to |
|-----------|-----------|
| VMOT | 9–12V motor supply |
| GND (motor) | Motor supply GND |
| VDD | 5V logic |
| GND (logic) | Arduino GND |
| 2B, 2A | Coil B |
| 1A, 1B | Coil A |
| STEP | Arduino digital pin |
| DIR | Arduino digital pin |
| EN | GND (always enabled) or pin |
| MS1-3 | Microstepping select |

### Setting Vref (CRITICAL)
`Vref = Current_limit × 8 × Rsense` — measure at Vref test point with motor disconnected.

### Notes
- Add 100µF capacitor across VMOT/GND to prevent voltage spikes
- Datasheet: [A4988](https://www.pololu.com/file/0J450/a4988_DMOS_microstepping_driver_with_translator.pdf)
""", """
## Arduino

```cpp
const int STEP = 3;
const int DIR  = 2;

void setup() {
  pinMode(STEP, OUTPUT);
  pinMode(DIR,  OUTPUT);
  digitalWrite(DIR, HIGH);  // CW
}

void loop() {
  // 200 steps = 1 revolution (full step mode)
  for (int i = 0; i < 200; i++) {
    digitalWrite(STEP, HIGH);
    delayMicroseconds(800);
    digitalWrite(STEP, LOW);
    delayMicroseconds(800);
  }
  delay(1000);
}
```

## Raspberry Pi

```python
import RPi.GPIO as GPIO
import time

STEP, DIR = 20, 21
GPIO.setmode(GPIO.BCM)
GPIO.setup([STEP, DIR], GPIO.OUT)
GPIO.output(DIR, GPIO.HIGH)

for _ in range(200):
    GPIO.output(STEP, GPIO.HIGH)
    time.sleep(0.001)
    GPIO.output(STEP, GPIO.LOW)
    time.sleep(0.001)

GPIO.cleanup()
```
""")

set_docs('DRV8825', """
## DRV8825 Stepper Motor Driver

**Max Current:** 2.5A per phase
**Voltage:** 8.2–45V
**Microstepping:** Full, 1/2, 1/4, 1/8, 1/16, 1/32
**Interface:** STEP/DIR (same as A4988 but pinout is mirrored — do not swap)

### Notes
- Minimum STEP pulse width: 1.9µs (use at least 2µs delay)
- Vref pot: `Current = Vref / 2` — set with motor disconnected
- Datasheet: [DRV8825](https://www.ti.com/lit/ds/symlink/drv8825.pdf)
""", """
## Arduino

```cpp
const int STEP = 3, DIR = 2;

void setup() {
  pinMode(STEP, OUTPUT);
  pinMode(DIR,  OUTPUT);
}

void loop() {
  digitalWrite(DIR, HIGH);
  for (int i = 0; i < 200; i++) {
    digitalWrite(STEP, HIGH); delayMicroseconds(2);
    digitalWrite(STEP, LOW);  delayMicroseconds(998);
  }
  delay(500);
}
```

## Raspberry Pi

```python
import RPi.GPIO as GPIO, time
STEP, DIR = 20, 21
GPIO.setmode(GPIO.BCM)
GPIO.setup([STEP, DIR], GPIO.OUT)
GPIO.output(DIR, GPIO.HIGH)
for _ in range(200):
    GPIO.output(STEP, GPIO.HIGH); time.sleep(0.000002)
    GPIO.output(STEP, GPIO.LOW);  time.sleep(0.001)
GPIO.cleanup()
```
""")

set_docs('Relay', """
## Relay Module

**Coil Voltage:** 5V DC
**Contact Rating:** 10A @ 250V AC / 10A @ 30V DC
**Trigger:** Active LOW (connects IN to GND to energize)
**Channels:** 1, 2, 4, or 8 channel (varies by board)
**Isolation:** Optocoupler input isolation on most boards

### Wiring
| Module Pin | Connect to |
|-----------|------------|
| VCC | 5V |
| GND | GND |
| IN | Arduino digital pin |
| COM | Common terminal |
| NO | Normally Open |
| NC | Normally Closed |

### Notes
- Always use NO (Normally Open) for loads that should be OFF by default
- Add a flyback diode if driving a relay without an optocoupler board
- ⚠️ Mains voltage is dangerous — only use with low-voltage loads in the lab
""", """
## Arduino

```cpp
const int RELAY_PIN = 7;

void setup() {
  pinMode(RELAY_PIN, OUTPUT);
  digitalWrite(RELAY_PIN, HIGH);  // HIGH = OFF on active-LOW relay
}

void loop() {
  digitalWrite(RELAY_PIN, LOW);   // turn ON
  delay(2000);
  digitalWrite(RELAY_PIN, HIGH);  // turn OFF
  delay(2000);
}
```

## Raspberry Pi

```python
import RPi.GPIO as GPIO
import time

RELAY = 17
GPIO.setmode(GPIO.BCM)
GPIO.setup(RELAY, GPIO.OUT)
GPIO.output(RELAY, GPIO.HIGH)  # OFF

try:
    while True:
        GPIO.output(RELAY, GPIO.LOW)   # ON
        time.sleep(2)
        GPIO.output(RELAY, GPIO.HIGH)  # OFF
        time.sleep(2)
finally:
    GPIO.cleanup()
```
""")

set_docs('Solenoid', """
## Solenoid

**Type:** Pull-type linear solenoid
**Voltage:** 12V DC (typical)
**Current:** 0.5–1.5A (check label)
**Stroke:** 5–15mm
**Driver:** Use MOSFET (IRLZ44N) or relay — never drive directly from Arduino

### Wiring with MOSFET
- Gate → Arduino pin (through 220Ω resistor)
- Drain → Solenoid − terminal
- Source → GND
- Solenoid + → 12V
- Add 1N4007 flyback diode across solenoid terminals

### Notes
- Solenoids draw large inrush current — use a dedicated 12V supply
""", """
## Arduino

```cpp
const int MOSFET_GATE = 9;  // PWM pin

void setup() {
  pinMode(MOSFET_GATE, OUTPUT);
}

void loop() {
  digitalWrite(MOSFET_GATE, HIGH);  // energize
  delay(500);
  digitalWrite(MOSFET_GATE, LOW);   // de-energize
  delay(2000);
}
```

## Raspberry Pi

```python
import RPi.GPIO as GPIO, time
GATE = 18
GPIO.setmode(GPIO.BCM)
GPIO.setup(GATE, GPIO.OUT)
try:
    while True:
        GPIO.output(GATE, GPIO.HIGH); time.sleep(0.5)
        GPIO.output(GATE, GPIO.LOW);  time.sleep(2)
finally:
    GPIO.cleanup()
```
""")

print(f'\n--- Actuation done. {updated} updated, {skipped} skipped so far ---\n')

# ═══════════════════════════════════════════════════════════════
# COMMUNICATION
# ═══════════════════════════════════════════════════════════════

set_docs('HC-05', """
## HC-05 Bluetooth Module

**Standard:** Bluetooth 2.0 + EDR
**Mode:** Master or Slave (configurable via AT commands)
**Default baud:** 9600 (AT mode: 38400)
**Supply:** 3.3V–5V (onboard regulator on breakout boards)
**Logic levels:** 3.3V — use voltage divider on RX pin from 5V Arduino
**Default pairing PIN:** 1234

### Wiring to Arduino Uno
| HC-05 | Arduino |
|-------|---------|
| VCC | 5V |
| GND | GND |
| TXD | Pin 10 (SoftwareSerial RX) |
| RXD | Pin 11 via 1kΩ+2kΩ divider |
| EN | Pin 9 (hold HIGH for AT mode) |
""", """
## Arduino

```cpp
#include <SoftwareSerial.h>
SoftwareSerial bt(10, 11); // RX, TX

void setup() {
  Serial.begin(9600);
  bt.begin(9600);
}

void loop() {
  if (bt.available()) Serial.write(bt.read());
  if (Serial.available()) bt.write(Serial.read());
}
```

## Raspberry Pi

```python
import serial, time

ser = serial.Serial('/dev/rfcomm0', 9600, timeout=1)
time.sleep(1)

ser.write(b'Hello from Pi\n')
while True:
    if ser.in_waiting:
        print(ser.readline().decode().strip())
```
""")

set_docs('HC-06', """
## HC-06 Bluetooth Module

**Standard:** Bluetooth 2.0
**Mode:** Slave only
**Default baud:** 9600
**Supply:** 3.3V–6V
**Logic:** 3.3V (use divider on RXD from 5V Arduino)
**Default PIN:** 1234

Same wiring as HC-05 but simpler — slave only, no EN pin needed for normal use.
AT commands work at default baud (no baud-rate change needed like HC-05).
""", """
## Arduino

```cpp
#include <SoftwareSerial.h>
SoftwareSerial bt(10, 11);

void setup() {
  Serial.begin(9600);
  bt.begin(9600);
  Serial.println("HC-06 ready");
}

void loop() {
  if (bt.available()) {
    char c = bt.read();
    Serial.print(c);
    if (c == '1') bt.println("LED ON");
    if (c == '0') bt.println("LED OFF");
  }
}
```

## Raspberry Pi

```python
import bluetooth

server_sock = bluetooth.BluetoothSocket(bluetooth.RFCOMM)
server_sock.bind(("", bluetooth.PORT_ANY))
server_sock.listen(1)
print("Waiting for connection...")
client_sock, addr = server_sock.accept()
print(f"Connected: {addr}")
client_sock.send(b"Hello Bluetooth\n")
client_sock.close()
server_sock.close()
```
""")

set_docs('nRF24', """
## nRF24L01 2.4GHz RF Transceiver

**Frequency:** 2.4 GHz ISM band
**Data rate:** 250kbps / 1Mbps / 2Mbps
**Range:** ~100m open air (PA+LNA version: ~1km)
**Interface:** SPI
**Supply:** 3.3V (logic and power — do NOT use 5V)
**Channels:** 126

### Wiring to Arduino (SPI)
| nRF24 | Arduino Uno |
|-------|-------------|
| VCC | 3.3V |
| GND | GND |
| CE | Pin 9 |
| CSN | Pin 10 |
| SCK | Pin 13 |
| MOSI | Pin 11 |
| MISO | Pin 12 |

Add 10–100µF capacitor across VCC/GND — RF module causes voltage spikes.
""", """
## Arduino

```cpp
#include <SPI.h>
#include <nRF24L01.h>
#include <RF24.h>

RF24 radio(9, 10);  // CE, CSN
const byte addr[6] = "00001";

// TRANSMITTER
void setup() {
  radio.begin();
  radio.openWritingPipe(addr);
  radio.setPALevel(RF24_PA_LOW);
  radio.stopListening();
}

void loop() {
  const char msg[] = "Hello";
  radio.write(&msg, sizeof(msg));
  delay(1000);
}
```

## Raspberry Pi

```python
from RF24 import RF24, RF24_PA_LOW
import time

radio = RF24(17, 0)  # CE=GPIO17, SPI bus 0
radio.begin()
radio.setPALevel(RF24_PA_LOW)
pipe = b"00001"
radio.openReadingPipe(1, pipe)
radio.startListening()

while True:
    if radio.available():
        payload = radio.read(5)
        print("Received:", payload)
    time.sleep(0.01)
```
""")

set_docs('LoRa', """
## LoRa Module (SX1278 / Ra-02)

**Frequency:** 433 MHz (Ra-02) or 868/915 MHz
**Range:** 2–15 km line of sight
**Interface:** SPI
**Supply:** 3.3V (3.3V logic only — use level shifter with 5V Arduino)
**Spreading Factor:** SF6–SF12 (higher = longer range, lower data rate)
**Library:** RadioHead or LoRa (by Sandeep Mistry)
""", """
## Arduino

```cpp
#include <SPI.h>
#include <LoRa.h>

void setup() {
  Serial.begin(9600);
  if (!LoRa.begin(433E6)) {  // 433 MHz
    Serial.println("LoRa init failed");
    while (1);
  }
}

void loop() {
  LoRa.beginPacket();
  LoRa.print("Hello LoRa");
  LoRa.endPacket();
  delay(2000);

  int size = LoRa.parsePacket();
  if (size) {
    while (LoRa.available())
      Serial.print((char)LoRa.read());
    Serial.print(" RSSI: "); Serial.println(LoRa.packetRssi());
  }
}
```

## Raspberry Pi

```python
from sx127x import SX127x  # pip install sx127x
import time

lora = SX127x(spi_bus=0, cs=0, irq=25, reset=17)
lora.set_frequency(433e6)
lora.set_spreading_factor(7)

lora.send(b"Hello from Pi")
print("Sent")
time.sleep(2)
msg = lora.receive(timeout=5)
if msg: print("Received:", msg)
```
""")

set_docs('IR Transmit', """
## IR Transmitter Module

**Wavelength:** 940nm
**Range:** ~5m
**Interface:** Digital out (38kHz carrier via PWM)
**Supply:** 3.3V–5V
**Library:** IRremote (Arduino), python-lirc or pigpio (Pi)
""", """
## Arduino

```cpp
#include <IRremote.hpp>

const int IR_SEND_PIN = 3;

void setup() {
  IrSender.begin(IR_SEND_PIN);
}

void loop() {
  // Send NEC code (e.g., Samsung TV power)
  IrSender.sendNEC(0x04FB48B7, 32);
  delay(3000);
}
```

## Raspberry Pi

```python
import pigpio, time

pi = pigpio.pi()
IR_PIN = 18

def send_pulse(duration_us):
    pi.gpio_trigger(IR_PIN, duration_us, 1)

# Basic 38kHz burst — use pigpio wave for full protocol
pi.set_mode(IR_PIN, pigpio.OUTPUT)
# See pigpio waveform examples for full NEC implementation
print("Use LIRC or pigpio waveforms for full IR protocol support")
pi.stop()
```
""")

set_docs('IR Receiv', """
## IR Receiver Module (TSOP4838 / VS1838B)

**Carrier Frequency:** 38kHz
**Supply:** 3.3V–5V
**Output:** Active LOW demodulated signal
**Pinout (3-pin):** OUT | GND | VCC (left to right facing domed side)
""", """
## Arduino

```cpp
#include <IRremote.hpp>

const int IR_RECV_PIN = 11;

void setup() {
  Serial.begin(9600);
  IrReceiver.begin(IR_RECV_PIN, ENABLE_LED_FEEDBACK);
}

void loop() {
  if (IrReceiver.decode()) {
    Serial.print("Protocol: "); Serial.print(IrReceiver.decodedIRData.protocol);
    Serial.print("  Code: 0x");
    Serial.println(IrReceiver.decodedIRData.decodedRawData, HEX);
    IrReceiver.resume();
  }
}
```

## Raspberry Pi

```python
import pigpio, time

pi = pigpio.pi()
IR_PIN = 18
pi.set_mode(IR_PIN, pigpio.INPUT)

def cbf(gpio, level, tick):
    print(f"GPIO {gpio} → {'HIGH' if level else 'LOW'} at {tick}")

cb = pi.callback(IR_PIN, pigpio.EITHER_EDGE, cbf)
print("Listening for IR... (Ctrl+C to stop)")
try:
    time.sleep(30)
finally:
    cb.cancel()
    pi.stop()
```
""")

# ═══════════════════════════════════════════════════════════════
# DISPLAYS
# ═══════════════════════════════════════════════════════════════

set_docs('OLED', """
## OLED Display (SSD1306 0.96\")

**Resolution:** 128×64 pixels
**Interface:** I2C (default 0x3C) or SPI
**Supply:** 3.3V–5V
**Color:** Monochrome (white, blue, or yellow+blue)
**Library:** Adafruit_SSD1306 + Adafruit_GFX (Arduino), luma.oled (Pi)

### I2C Wiring
| OLED | Arduino Uno |
|------|-------------|
| VCC | 3.3V or 5V |
| GND | GND |
| SCL | A5 |
| SDA | A4 |
""", """
## Arduino

```cpp
#include <Wire.h>
#include <Adafruit_GFX.h>
#include <Adafruit_SSD1306.h>

#define W 128
#define H 64
Adafruit_SSD1306 display(W, H, &Wire, -1);

void setup() {
  display.begin(SSD1306_SWITCHCAPVCC, 0x3C);
  display.clearDisplay();
  display.setTextSize(2);
  display.setTextColor(WHITE);
  display.setCursor(0, 20);
  display.println("Hello!");
  display.display();
}

void loop() {}
```

## Raspberry Pi

```python
from luma.core.interface.serial import i2c
from luma.oled.device import ssd1306
from luma.core.render import canvas
from PIL import ImageFont
import time

serial = i2c(port=1, address=0x3C)
device = ssd1306(serial)

with canvas(device) as draw:
    draw.rectangle(device.bounding_box, outline="white", fill="black")
    draw.text((10, 20), "Hello Pi!", fill="white")

time.sleep(5)
```
""")

set_docs('LCD 16', """
## LCD 16×2 with I2C Backpack (PCF8574)

**Characters:** 16 columns × 2 rows
**Interface:** I2C via PCF8574 (address 0x27 or 0x3F)
**Supply:** 5V
**Contrast:** Adjust trimmer on I2C backpack
**Library:** LiquidCrystal_I2C (Arduino), RPLCD (Pi)
""", """
## Arduino

```cpp
#include <Wire.h>
#include <LiquidCrystal_I2C.h>

LiquidCrystal_I2C lcd(0x27, 16, 2);

void setup() {
  lcd.init();
  lcd.backlight();
  lcd.setCursor(0, 0);
  lcd.print("Makerspace");
  lcd.setCursor(0, 1);
  lcd.print("Equipment Mgr");
}

void loop() {}
```

## Raspberry Pi

```python
from RPLCD.i2c import CharLCD

lcd = CharLCD('PCF8574', 0x27, cols=16, rows=2)
lcd.clear()
lcd.write_string("Makerspace\r\nEquipment Mgr")
```
""")

set_docs('LCD 20', """
## LCD 20×4 with I2C Backpack

**Characters:** 20 columns × 4 rows
**Interface:** I2C (0x27 or 0x3F)
**Supply:** 5V
Same library as 16×2, just change dimensions in constructor.
""", """
## Arduino

```cpp
#include <Wire.h>
#include <LiquidCrystal_I2C.h>

LiquidCrystal_I2C lcd(0x27, 20, 4);

void setup() {
  lcd.init();
  lcd.backlight();
  lcd.setCursor(0, 0); lcd.print("Line 1 - 20 chars --");
  lcd.setCursor(0, 1); lcd.print("Line 2");
  lcd.setCursor(0, 2); lcd.print("Line 3");
  lcd.setCursor(0, 3); lcd.print("Line 4");
}
void loop() {}
```

## Raspberry Pi

```python
from RPLCD.i2c import CharLCD

lcd = CharLCD('PCF8574', 0x27, cols=20, rows=4)
lcd.clear()
lcd.write_string("Line 1 - 20 chars --\r\nLine 2\r\nLine 3\r\nLine 4")
```
""")

set_docs('TFT', """
## TFT Color Display (ILI9341 / ST7735)

**Resolution:** 240×320 (ILI9341) or 128×160 (ST7735)
**Interface:** SPI
**Supply:** 3.3V logic and power
**Colors:** 65,536 (16-bit)
**Library:** Adafruit_ILI9341 + GFX (Arduino), PIL/luma (Pi)

### SPI Wiring (Arduino Uno)
| TFT | Arduino |
|-----|---------|
| VCC | 3.3V |
| GND | GND |
| CS | 10 |
| RST | 9 |
| DC | 8 |
| MOSI | 11 |
| CLK | 13 |
| MISO | 12 |
| LED | 3.3V |
""", """
## Arduino

```cpp
#include <Adafruit_GFX.h>
#include <Adafruit_ILI9341.h>

#define TFT_CS 10
#define TFT_DC  8
#define TFT_RST 9

Adafruit_ILI9341 tft(TFT_CS, TFT_DC, TFT_RST);

void setup() {
  tft.begin();
  tft.fillScreen(ILI9341_BLACK);
  tft.setTextColor(ILI9341_WHITE);
  tft.setTextSize(3);
  tft.setCursor(20, 100);
  tft.println("Hello!");

  // Draw a circle
  tft.drawCircle(120, 160, 50, ILI9341_RED);
}

void loop() {}
```

## Raspberry Pi

```python
import board, busio, digitalio
import adafruit_ili9341
from PIL import Image, ImageDraw, ImageFont

spi = busio.SPI(clock=board.SCK, MOSI=board.MOSI, MISO=board.MISO)
cs  = digitalio.DigitalInOut(board.CE0)
dc  = digitalio.DigitalInOut(board.D25)
rst = digitalio.DigitalInOut(board.D24)

display = adafruit_ili9341.ILI9341(spi, cs=cs, dc=dc, rst=rst)
image = Image.new("RGB", (320, 240), color=(0, 0, 0))
draw  = ImageDraw.Draw(image)
draw.text((60, 100), "Hello Pi!", fill=(255, 255, 255))
display.image(image)
```
""")

set_docs('MAX7219', """
## MAX7219 LED Matrix / 7-Segment Driver

**Digits/Segments:** Drives 8×8 LED matrix or 8 seven-segment digits
**Interface:** SPI (3-wire: DIN, CS, CLK)
**Supply:** 5V, up to 320mA
**Cascadable:** Yes — chain multiple modules via DOUT→DIN
**Library:** LedControl or MD_MAX72xx (Arduino)
""", """
## Arduino

```cpp
#include <MD_MAX72xx.h>
#include <SPI.h>

#define CS_PIN   10
#define DEVICES   1
MD_MAX72xx mx(MD_MAX72xx::FC16_HW, CS_PIN, DEVICES);

void setup() {
  mx.begin();
  mx.control(MD_MAX72xx::INTENSITY, 5);
  mx.clear();
  // Draw an X
  for (int i = 0; i < 8; i++) {
    mx.setPoint(i, i, true);
    mx.setPoint(i, 7 - i, true);
  }
}
void loop() {}
```

## Raspberry Pi

```python
from luma.led_matrix.device import max7219
from luma.core.interface.serial import spi, noop
from luma.core.render import canvas
from luma.core.legacy import text

serial = spi(port=0, device=0, gpio=noop())
device = max7219(serial, width=8, height=8, block_orientation=-90)
device.contrast(50)

with canvas(device) as draw:
    text(draw, (0, 0), "Hi", fill="white")
```
""")

set_docs('7-Segment', """
## 7-Segment Display

**Type:** Common cathode or common anode (check datasheet)
**Digits:** 1, 2, or 4 digit (varies)
**Interface:** Direct GPIO or via MAX7219 / TM1637 driver module
**Supply:** 5V with current-limiting resistors (330Ω per segment)

For the 4-digit TM1637 module, use the TM1637 library — no resistors needed.
""", """
## Arduino

```cpp
// TM1637 4-digit display
#include <TM1637Display.h>

#define CLK 2
#define DIO 3
TM1637Display display(CLK, DIO);

void setup() {
  display.setBrightness(5);
}

void loop() {
  display.showNumberDec(1234);
  delay(1000);
  display.showNumberDecEx(1230, 0b01000000, false); // 12:30
  delay(1000);
}
```

## Raspberry Pi

```python
import tm1637
import time

tm = tm1637.TM1637(clk=23, dio=24)
tm.brightness(3)

tm.number(1234)
time.sleep(1)

# Clock format 12:30
tm.numbers(12, 30)
time.sleep(1)
```
""")

# ═══════════════════════════════════════════════════════════════
# ENVIRONMENT SENSORS
# ═══════════════════════════════════════════════════════════════

set_docs('DHT11', """
## DHT11 Temperature & Humidity Sensor

**Temperature:** 0–50°C ±2°C
**Humidity:** 20–80% RH ±5%
**Interface:** Single-wire (1-Wire-like proprietary)
**Supply:** 3.3V–5V
**Sample rate:** 1 Hz max
**Pull-up:** 10kΩ on data pin to VCC

Datasheet: https://www.mouser.com/datasheet/2/758/DHT11-Technical-Data-Sheet-Translated-Version-1143054.pdf
""", """
## Arduino

```cpp
#include <DHT.h>

#define DHTPIN  2
#define DHTTYPE DHT11
DHT dht(DHTPIN, DHTTYPE);

void setup() {
  Serial.begin(9600);
  dht.begin();
}

void loop() {
  delay(2000);
  float h = dht.readHumidity();
  float t = dht.readTemperature();
  if (isnan(h) || isnan(t)) { Serial.println("Read error"); return; }
  Serial.print("Temp: "); Serial.print(t); Serial.print("°C  Hum: ");
  Serial.print(h); Serial.println("%");
}
```

## Raspberry Pi

```python
import adafruit_dht
import board, time

sensor = adafruit_dht.DHT11(board.D4)

while True:
    try:
        print(f"Temp: {sensor.temperature}°C  Humidity: {sensor.humidity}%")
    except RuntimeError as e:
        print("Read error:", e)
    time.sleep(2)
```
""")

set_docs('DHT22', """
## DHT22 / AM2302 Temperature & Humidity Sensor

**Temperature:** -40–80°C ±0.5°C
**Humidity:** 0–100% RH ±2–5%
**Interface:** Single-wire
**Supply:** 3.3V–5V
**Sample rate:** 0.5 Hz (one reading every 2 seconds)
**Pull-up:** 10kΩ on data pin

More accurate than DHT11. Same library, change type to DHT22.

Datasheet: https://www.sparkfun.com/datasheets/Sensors/Temperature/DHT22.pdf
""", """
## Arduino

```cpp
#include <DHT.h>

#define DHTPIN  2
#define DHTTYPE DHT22
DHT dht(DHTPIN, DHTTYPE);

void setup() {
  Serial.begin(9600);
  dht.begin();
}

void loop() {
  delay(2000);
  float h = dht.readHumidity();
  float t = dht.readTemperature();
  float hif = dht.computeHeatIndex(t, h, false);
  Serial.printf("T: %.1f°C  H: %.1f%%  HeatIdx: %.1f°C\n", t, h, hif);
}
```

## Raspberry Pi

```python
import adafruit_dht, board, time

sensor = adafruit_dht.DHT22(board.D4)
while True:
    try:
        print(f"Temp: {sensor.temperature:.1f}°C  Humidity: {sensor.humidity:.1f}%")
    except RuntimeError as e:
        print("Retry:", e)
    time.sleep(2)
```
""")

set_docs('BME280', """
## BME280 Temperature / Humidity / Pressure Sensor

**Temperature:** -40–85°C ±1°C
**Humidity:** 0–100% RH ±3%
**Pressure:** 300–1100 hPa ±1 hPa
**Interface:** I2C (0x76 or 0x77) or SPI
**Supply:** 3.3V (5V tolerant on most breakouts)
**Altitude:** Derived from pressure (relative)

Datasheet: https://www.bosch-sensortec.com/media/boschsensortec/downloads/datasheets/bst-bme280-ds002.pdf
""", """
## Arduino

```cpp
#include <Wire.h>
#include <Adafruit_BME280.h>

Adafruit_BME280 bme;

void setup() {
  Serial.begin(9600);
  if (!bme.begin(0x76)) { Serial.println("BME280 not found"); while(1); }
}

void loop() {
  Serial.printf("T: %.1f°C  H: %.1f%%  P: %.1fhPa  Alt: %.0fm\n",
    bme.readTemperature(), bme.readHumidity(),
    bme.readPressure()/100.0, bme.readAltitude(1013.25));
  delay(2000);
}
```

## Raspberry Pi

```python
import board, adafruit_bme280, time

i2c = board.I2C()
bme = adafruit_bme280.Adafruit_BME280_I2C(i2c, address=0x76)
bme.sea_level_pressure = 1013.25

while True:
    print(f"T:{bme.temperature:.1f}°C  H:{bme.humidity:.1f}%  "
          f"P:{bme.pressure:.1f}hPa  Alt:{bme.altitude:.0f}m")
    time.sleep(2)
```
""")

set_docs('DS18B20', """
## DS18B20 Waterproof Temperature Sensor

**Range:** -55°C to +125°C ±0.5°C
**Interface:** 1-Wire (single data line, parasite or external power)
**Supply:** 3.0–5.5V
**Resolution:** 9–12 bit (configurable)
**Address:** Each sensor has unique 64-bit ROM — supports multiple on one pin

### Wiring (external power)
- Red → 3.3V–5V
- Black → GND
- Yellow/White → Data pin + 4.7kΩ to VCC

Datasheet: https://datasheets.maximintegrated.com/en/ds/DS18B20.pdf
""", """
## Arduino

```cpp
#include <OneWire.h>
#include <DallasTemperature.h>

OneWire ow(2);
DallasTemperature sensors(&ow);

void setup() {
  Serial.begin(9600);
  sensors.begin();
}

void loop() {
  sensors.requestTemperatures();
  float t = sensors.getTempCByIndex(0);
  Serial.print("Temperature: "); Serial.print(t); Serial.println("°C");
  delay(1000);
}
```

## Raspberry Pi

```python
import glob, time

# Enable 1-Wire: sudo dtoverlay=w1-gpio (in /boot/config.txt)
base = '/sys/bus/w1/devices/'
sensor = glob.glob(base + '28-*')[0] + '/w1_slave'

def read_temp():
    with open(sensor) as f:
        lines = f.readlines()
    while lines[0].strip()[-3:] != 'YES':
        lines = open(sensor).readlines()
    return float(lines[1].split('t=')[1]) / 1000.0

while True:
    print(f"Temperature: {read_temp():.1f}°C")
    time.sleep(1)
```
""")

set_docs('BMP', """
## BMP180 / BMP280 Barometric Pressure Sensor

**Pressure:** 300–1100 hPa
**Temperature:** -40–85°C
**Interface:** I2C (0x77)
**Supply:** 3.3V
**Altitude resolution:** ~0.17m (BMP280)

BMP280 is the newer, more accurate successor to BMP180.
""", """
## Arduino

```cpp
#include <Wire.h>
#include <Adafruit_BMP280.h>

Adafruit_BMP280 bmp;

void setup() {
  Serial.begin(9600);
  bmp.begin(0x77);
  bmp.setSampling(Adafruit_BMP280::MODE_NORMAL,
                  Adafruit_BMP280::SAMPLING_X2,
                  Adafruit_BMP280::SAMPLING_X16,
                  Adafruit_BMP280::FILTER_X16,
                  Adafruit_BMP280::STANDBY_MS_500);
}

void loop() {
  Serial.printf("T: %.2f°C  P: %.2fhPa  Alt: %.2fm\n",
    bmp.readTemperature(), bmp.readPressure()/100.0,
    bmp.readAltitude(1013.25));
  delay(2000);
}
```

## Raspberry Pi

```python
import board, adafruit_bmp280, time

i2c = board.I2C()
sensor = adafruit_bmp280.Adafruit_BMP280_I2C(i2c, address=0x77)
sensor.sea_level_pressure = 1013.25

while True:
    print(f"T: {sensor.temperature:.1f}°C  P: {sensor.pressure:.1f}hPa  "
          f"Alt: {sensor.altitude:.1f}m")
    time.sleep(2)
```
""")

set_docs('MQ-', """
## MQ Gas Sensor Series

**Variants:** MQ-2 (smoke/LPG), MQ-3 (alcohol), MQ-4 (methane), MQ-5 (LPG),
MQ-6 (LPG/butane), MQ-7 (CO), MQ-8 (H2), MQ-9 (CO/flammable), MQ-135 (air quality)
**Output:** Analog (AO) — 0–5V proportional to concentration; Digital (DO) — threshold trigger
**Supply:** 5V, ~150mA (heater draws significant current)
**Warm-up:** Allow 20–30 seconds after power-on

### Calibration
Set baseline Rs/R0 ratio in clean air — see library or datasheet for ppm formula.
""", """
## Arduino

```cpp
const int MQ_AO = A0;
const int MQ_DO = 7;

void setup() {
  Serial.begin(9600);
  pinMode(MQ_DO, INPUT);
  delay(20000);  // warm-up
}

void loop() {
  int raw = analogRead(MQ_AO);     // 0-1023
  float voltage = raw * (5.0 / 1023.0);
  bool alarm = !digitalRead(MQ_DO);  // DO is active LOW on most boards

  Serial.print("Raw: "); Serial.print(raw);
  Serial.print("  V: "); Serial.print(voltage, 2);
  Serial.println(alarm ? "  *** ALARM ***" : "  OK");
  delay(1000);
}
```

## Raspberry Pi

```python
import spidev, time  # MCP3008 ADC needed (Pi has no built-in ADC)
import RPi.GPIO as GPIO

DO_PIN = 17
GPIO.setmode(GPIO.BCM)
GPIO.setup(DO_PIN, GPIO.IN)

spi = spidev.SpiDev()
spi.open(0, 0)
spi.max_speed_hz = 1350000

def read_adc(channel=0):
    r = spi.xfer2([1, (8 + channel) << 4, 0])
    return ((r[1] & 3) << 8) + r[2]

time.sleep(20)  # warm-up
while True:
    val = read_adc(0)
    alarm = not GPIO.input(DO_PIN)
    print(f"ADC: {val}  {'ALARM' if alarm else 'OK'}")
    time.sleep(1)
```
""")

set_docs('BH1750', """
## BH1750 Ambient Light Sensor

**Range:** 1–65535 lux
**Interface:** I2C (0x23 or 0x5C)
**Supply:** 3.3V–5V
**Resolution:** 1 lux (high-res mode)
**Library:** BH1750 by Christopher Laws (Arduino)

Datasheet: https://datasheet.octopart.com/BH1750FVI-Rohm-datasheet-25365051.pdf
""", """
## Arduino

```cpp
#include <Wire.h>
#include <BH1750.h>

BH1750 lightMeter(0x23);

void setup() {
  Serial.begin(9600);
  Wire.begin();
  lightMeter.begin();
}

void loop() {
  float lux = lightMeter.readLightLevel();
  Serial.print("Light: "); Serial.print(lux); Serial.println(" lx");
  delay(1000);
}
```

## Raspberry Pi

```python
import smbus2, time

bus = smbus2.SMBus(1)
ADDR = 0x23

bus.write_byte(ADDR, 0x10)  # continuous high-res mode
time.sleep(0.18)

def read_lux():
    data = bus.read_i2c_block_data(ADDR, 0x10, 2)
    return (data[0] << 8 | data[1]) / 1.2

while True:
    print(f"Light: {read_lux():.1f} lux")
    time.sleep(1)
```
""")

set_docs('LM35', """
## LM35 Temperature Sensor

**Range:** -55°C to +150°C
**Output:** Analog — 10mV per °C (0°C = 0V, 25°C = 250mV)
**Supply:** 4V–30V
**Accuracy:** ±0.5°C typical
**No calibration needed** — linear output

Datasheet: https://www.ti.com/lit/ds/symlink/lm35.pdf
""", """
## Arduino

```cpp
const int LM35_PIN = A0;

void setup() { Serial.begin(9600); }

void loop() {
  int raw = analogRead(LM35_PIN);
  float voltage = raw * (5.0 / 1023.0);
  float tempC   = voltage * 100.0;  // 10mV/°C
  Serial.print("Temperature: "); Serial.print(tempC, 1); Serial.println("°C");
  delay(1000);
}
```

## Raspberry Pi

```python
# Pi needs an ADC (e.g. MCP3008) — LM35 is analog-only
import spidev, time

spi = spidev.SpiDev()
spi.open(0, 0)
spi.max_speed_hz = 1350000

def read_adc(ch=0):
    r = spi.xfer2([1, (8+ch) << 4, 0])
    return ((r[1] & 3) << 8) + r[2]

while True:
    raw = read_adc(0)
    voltage = raw * (3.3 / 1023.0)
    tempC   = voltage * 100.0
    print(f"Temperature: {tempC:.1f}°C")
    time.sleep(1)
```
""")

set_docs('CCS811', """
## CCS811 Air Quality Sensor (CO₂ + TVOC)

**Measures:** eCO₂ (400–8192 ppm), TVOC (0–1187 ppb)
**Interface:** I2C (0x5A or 0x5B)
**Supply:** 3.3V
**Warm-up:** 20 minutes for stable baseline
**Optional:** Connect NTC thermistor + BME280 for temperature compensation

Datasheet: https://www.sciosense.com/wp-content/uploads/2023/12/CCS811-Datasheet.pdf
""", """
## Arduino

```cpp
#include <Wire.h>
#include <Adafruit_CCS811.h>

Adafruit_CCS811 ccs;

void setup() {
  Serial.begin(9600);
  if (!ccs.begin()) { Serial.println("CCS811 not found"); while(1); }
  while (!ccs.available());  // wait for ready
}

void loop() {
  if (ccs.available() && !ccs.readData()) {
    Serial.printf("CO2: %d ppm  TVOC: %d ppb\n",
      ccs.geteCO2(), ccs.getTVOC());
  }
  delay(1000);
}
```

## Raspberry Pi

```python
import board, adafruit_ccs811, time

i2c = board.I2C()
ccs = adafruit_ccs811.CCS811(i2c)
while not ccs.data_ready: pass

while True:
    if ccs.data_ready:
        print(f"CO2: {ccs.eco2} ppm  TVOC: {ccs.tvoc} ppb")
    time.sleep(1)
```
""")

# ═══════════════════════════════════════════════════════════════
# HUMAN INTERFACE & BIO
# ═══════════════════════════════════════════════════════════════

set_docs('Keypad', """
## Membrane Keypad (4×4 or 4×3)

**Type:** Matrix membrane keypad
**Keys:** 16 (4×4) or 12 (4×3)
**Interface:** 8 GPIO pins (4 rows + 4 cols) or 7 (4×3)
**Supply:** No power needed — purely passive matrix
**Library:** Keypad by Mark Stanley (Arduino)
""", """
## Arduino

```cpp
#include <Keypad.h>

const byte ROWS = 4, COLS = 4;
char keys[ROWS][COLS] = {
  {'1','2','3','A'},
  {'4','5','6','B'},
  {'7','8','9','C'},
  {'*','0','#','D'}
};
byte rowPins[ROWS] = {9, 8, 7, 6};
byte colPins[COLS] = {5, 4, 3, 2};
Keypad kpd(makeKeymap(keys), rowPins, colPins, ROWS, COLS);

void setup() { Serial.begin(9600); }

void loop() {
  char key = kpd.getKey();
  if (key) {
    Serial.println(key);
  }
}
```

## Raspberry Pi

```python
from pad4pi import rpi_pad

ROWS = [[9], [11], [0], [5]]  # BCM pin numbers
COLS = [6, 13, 19, 26]

KEY_MAP = [
    ["1","2","3","A"],
    ["4","5","6","B"],
    ["7","8","9","C"],
    ["*","0","#","D"]
]

factory = rpi_pad.KeypadFactory()
keypad = factory.create_keypad(keymap=KEY_MAP, row_pins=ROWS, col_pins=COLS)

def key_pressed(key):
    print("Key:", key)

keypad.registerKeyPressHandler(key_pressed)
input("Press Ctrl+C to quit\n")
```
""")

set_docs('Joystick', """
## Joystick Module (KY-023 / Dual Axis)

**Axes:** X (horizontal) and Y (vertical) — analog potentiometers
**Button:** Built-in push button (SW pin) — active LOW
**Output:** Analog 0–5V on VRx and VRy; Digital on SW
**Supply:** 5V (3.3V also works, scales output accordingly)
**Center position:** ~512 on 10-bit ADC (2.5V)
""", """
## Arduino

```cpp
const int VRX = A0, VRY = A1, SW = 2;

void setup() {
  Serial.begin(9600);
  pinMode(SW, INPUT_PULLUP);
}

void loop() {
  int x = analogRead(VRX);
  int y = analogRead(VRY);
  bool btn = !digitalRead(SW);

  Serial.printf("X: %4d  Y: %4d  BTN: %d\n", x, y, btn);
  delay(200);
}
```

## Raspberry Pi

```python
import spidev, RPi.GPIO as GPIO, time

SW = 17
GPIO.setmode(GPIO.BCM)
GPIO.setup(SW, GPIO.IN, pull_up_down=GPIO.PUD_UP)

spi = spidev.SpiDev(); spi.open(0,0); spi.max_speed_hz = 1350000

def adc(ch): r = spi.xfer2([1,(8+ch)<<4,0]); return ((r[1]&3)<<8)+r[2]

while True:
    x, y = adc(0), adc(1)
    btn = not GPIO.input(SW)
    print(f"X:{x:4d}  Y:{y:4d}  BTN:{int(btn)}")
    time.sleep(0.2)
```
""")

set_docs('Rotary Encoder', """
## Rotary Encoder (KY-040)

**Type:** Incremental mechanical encoder
**Pulses/Revolution:** 20
**Outputs:** CLK, DT (quadrature), SW (push button)
**Supply:** 5V
**Interface:** 3 digital GPIO pins

The CLK/DT quadrature signals indicate direction; compare rising edge of CLK to DT level.
""", """
## Arduino

```cpp
const int CLK = 2, DT = 3, SW = 4;
int lastCLK, counter = 0;

void setup() {
  Serial.begin(9600);
  pinMode(CLK, INPUT); pinMode(DT, INPUT);
  pinMode(SW, INPUT_PULLUP);
  lastCLK = digitalRead(CLK);
}

void loop() {
  int currentCLK = digitalRead(CLK);
  if (currentCLK != lastCLK && currentCLK == 1) {
    counter += (digitalRead(DT) != currentCLK) ? 1 : -1;
    Serial.println(counter);
  }
  lastCLK = currentCLK;
  if (!digitalRead(SW)) { Serial.println("CLICK"); delay(300); }
}
```

## Raspberry Pi

```python
from gpiozero import RotaryEncoder, Button
from time import sleep

enc = RotaryEncoder(a=17, b=18, max_steps=100)
btn = Button(27)

@btn.when_pressed
def clicked():
    print("Clicked! Steps:", enc.steps)

while True:
    print("Position:", enc.steps)
    sleep(0.2)
```
""")

set_docs('RFID', """
## RFID Module (MFRC522)

**Frequency:** 13.56 MHz (ISO 14443A)
**Interface:** SPI (up to 10 MHz)
**Supply:** 3.3V (do NOT use 5V)
**Range:** 0–5 cm
**Compatible tags:** MIFARE Classic 1K/4K, MIFARE Ultralight
**Library:** MFRC522 by GithubCommunity (Arduino)

### SPI Wiring to Arduino Uno
| MFRC522 | Arduino |
|---------|---------|
| SDA (SS) | 10 |
| SCK | 13 |
| MOSI | 11 |
| MISO | 12 |
| RST | 9 |
| GND | GND |
| 3.3V | 3.3V |

Datasheet: https://www.nxp.com/docs/en/data-sheet/MFRC522.pdf
""", """
## Arduino

```cpp
#include <SPI.h>
#include <MFRC522.h>

#define SS_PIN 10
#define RST_PIN 9
MFRC522 rfid(SS_PIN, RST_PIN);

void setup() {
  Serial.begin(9600); SPI.begin(); rfid.PCD_Init();
  Serial.println("Hold RFID tag to reader...");
}

void loop() {
  if (!rfid.PICC_IsNewCardPresent() || !rfid.PICC_ReadCardSerial()) return;
  Serial.print("UID:");
  for (byte i = 0; i < rfid.uid.size; i++) {
    Serial.printf(" %02X", rfid.uid.uidByte[i]);
  }
  Serial.println();
  rfid.PICC_HaltA();
}
```

## Raspberry Pi

```python
from mfrc522 import SimpleMFRC522
import RPi.GPIO as GPIO

reader = SimpleMFRC522()
try:
    print("Hold tag to reader...")
    uid, text = reader.read()
    print(f"UID: {uid}  Text: {text.strip()}")
finally:
    GPIO.cleanup()
```
""")

set_docs('Fingerprint', """
## Optical Fingerprint Sensor

**Interface:** UART (TTL Serial) at 57600 baud
**Supply:** 3.3V–5V
**Capacity:** 127–1000 fingerprints (varies by model)
**Library:** Adafruit_Fingerprint (Arduino)
**Sensor LED:** Red illumination LED built-in

### Wiring to Arduino
- White/TX → Arduino RX (pin 2 via SoftwareSerial)
- Green/RX → Arduino TX (pin 3) through 1kΩ resistor (if sensor is 3.3V)
""", """
## Arduino

```cpp
#include <Adafruit_Fingerprint.h>
#include <SoftwareSerial.h>

SoftwareSerial mySerial(2, 3);
Adafruit_Fingerprint finger(&mySerial);

void setup() {
  Serial.begin(9600);
  finger.begin(57600);
  if (finger.verifyPassword()) Serial.println("Sensor found!");
  else { Serial.println("Sensor not found"); while(1); }
}

void loop() {
  int id = getFingerprintID();
  if (id >= 0) Serial.printf("Match! ID #%d\n", id);
  delay(50);
}

int getFingerprintID() {
  if (finger.getImage() != FINGERPRINT_OK) return -1;
  if (finger.image2Tz() != FINGERPRINT_OK) return -1;
  if (finger.fingerSearch() != FINGERPRINT_OK) return -1;
  return finger.fingerID;
}
```

## Raspberry Pi

```python
import serial, time

ser = serial.Serial('/dev/ttyUSB0', 57600, timeout=2)

def cmd(data):
    ser.write(bytes(data))
    time.sleep(0.1)
    return list(ser.read(12))

# Verify password (default 0x00000000)
resp = cmd([0xEF,0x01,0xFF,0xFF,0xFF,0xFF,0x01,0x00,0x07,0x13,0,0,0,0,0x1B])
print("Password OK" if resp[9] == 0 else "Error")
```
""")

set_docs('Pulse', """
## Pulse Sensor (Heart Rate)

**Output:** Analog — peaks on heartbeat
**Supply:** 3.3V–5V
**Output voltage range:** 0–VCC
**Recommended:** Average signal and detect peaks in software
**Library:** PulseSensor Playground (Arduino)

### Placement
Clip or hold firmly to fingertip or earlobe. Ambient light affects readings.
""", """
## Arduino

```cpp
#include <PulseSensorPlayground.h>

const int PULSE_PIN = A0;
const int THRESHOLD = 550;
PulseSensorPlayground pulseSensor;

void setup() {
  Serial.begin(9600);
  pulseSensor.analogInput(PULSE_PIN);
  pulseSensor.setThreshold(THRESHOLD);
  if (!pulseSensor.begin()) Serial.println("Pulse sensor error");
}

void loop() {
  if (pulseSensor.sawStartOfBeat()) {
    int bpm = pulseSensor.getBeatsPerMinute();
    Serial.print("BPM: "); Serial.println(bpm);
  }
}
```

## Raspberry Pi

```python
import spidev, time

spi = spidev.SpiDev(); spi.open(0, 0); spi.max_speed_hz = 1350000

def adc(ch=0): r = spi.xfer2([1,(8+ch)<<4,0]); return ((r[1]&3)<<8)+r[2]

samples, peak, trough = [], 1023, 0
print("Reading pulse (hold sensor to fingertip)...")
while True:
    val = adc(0)
    samples.append(val)
    if len(samples) > 50:
        samples.pop(0)
        peak   = max(samples)
        trough = min(samples)
        thresh = (peak + trough) // 2
        print(f"Signal: {val:4d}  Range: {trough}-{peak}  Thresh: {thresh}")
    time.sleep(0.02)
```
""")

set_docs('Gesture', """
## APDS-9960 Gesture / Proximity / Color Sensor

**Features:** Gesture detection (up/down/left/right), proximity, RGB+clear light
**Interface:** I2C (0x39)
**Supply:** 3.3V (use level shifter for 5V Arduino)
**Interrupt:** INT pin (active LOW)
**Library:** SparkFun_APDS9960 (Arduino)

Datasheet: https://docs.broadcom.com/doc/AV02-4191EN
""", """
## Arduino

```cpp
#include <SparkFun_APDS9960.h>
SparkFun_APDS9960 apds;

void setup() {
  Serial.begin(9600);
  apds.init();
  apds.enableGestureSensor(true);
}

void loop() {
  if (apds.isGestureAvailable()) {
    switch (apds.readGesture()) {
      case DIR_UP:    Serial.println("UP");    break;
      case DIR_DOWN:  Serial.println("DOWN");  break;
      case DIR_LEFT:  Serial.println("LEFT");  break;
      case DIR_RIGHT: Serial.println("RIGHT"); break;
    }
  }
}
```

## Raspberry Pi

```python
import board, adafruit_apds9960.apds9960, time

i2c = board.I2C()
sensor = adafruit_apds9960.apds9960.APDS9960(i2c)
sensor.enable_proximity = True
sensor.enable_gesture = True

while True:
    gesture = sensor.gesture()
    if gesture == 1: print("UP")
    elif gesture == 2: print("DOWN")
    elif gesture == 3: print("LEFT")
    elif gesture == 4: print("RIGHT")
    time.sleep(0.01)
```
""")

# ═══════════════════════════════════════════════════════════════
# INTERFACE & SHIELDS
# ═══════════════════════════════════════════════════════════════

set_docs('SD Card', """
## SD Card Module

**Interface:** SPI
**Supply:** 3.3V (most modules have onboard 3.3V regulator, accept 5V VCC)
**Logic:** 3.3V (many modules include level shifter)
**Card type:** MicroSD or full SD depending on module
**Max file size:** 4GB (FAT32)
**Library:** SD.h built-in (Arduino)

### SPI Wiring (Arduino Uno)
| Module | Arduino |
|--------|---------|
| CS | 10 |
| MOSI | 11 |
| MISO | 12 |
| CLK | 13 |
| VCC | 5V |
| GND | GND |
""", """
## Arduino

```cpp
#include <SD.h>
#include <SPI.h>

const int CS = 10;

void setup() {
  Serial.begin(9600);
  if (!SD.begin(CS)) { Serial.println("SD init failed"); return; }
  File f = SD.open("log.txt", FILE_WRITE);
  if (f) { f.println("Hello SD!"); f.close(); }
  f = SD.open("log.txt");
  if (f) { while (f.available()) Serial.write(f.read()); f.close(); }
}
void loop() {}
```

## Raspberry Pi

```python
# The Pi's built-in SD is the OS drive.
# Use a USB SD card reader or SPI module via spidev.
import os

# With USB adapter (shows as /dev/sda1 after mount):
os.makedirs('/mnt/sdcard', exist_ok=True)
os.system('mount /dev/sda1 /mnt/sdcard')

with open('/mnt/sdcard/log.txt', 'w') as f:
    f.write('Hello from Pi\n')
print(open('/mnt/sdcard/log.txt').read())
```
""")

set_docs('RTC', """
## RTC Module (DS3231 / DS1307)

**Accuracy:** DS3231 ±2ppm (temperature-compensated); DS1307 ±20ppm
**Interface:** I2C (DS3231: 0x68; DS1307: 0x68)
**Supply:** 3.3V–5V; CR2032 coin cell backup
**Features:** Seconds, minutes, hours, day, date, month, year + 2 alarms (DS3231)

DS3231 preferred for accuracy. Both use same I2C address and similar libraries.
""", """
## Arduino

```cpp
#include <RTClib.h>

RTC_DS3231 rtc;

void setup() {
  Serial.begin(9600);
  rtc.begin();
  if (rtc.lostPower()) rtc.adjust(DateTime(F(__DATE__), F(__TIME__)));
}

void loop() {
  DateTime now = rtc.now();
  Serial.printf("%04d/%02d/%02d %02d:%02d:%02d\n",
    now.year(), now.month(), now.day(),
    now.hour(), now.minute(), now.second());
  delay(1000);
}
```

## Raspberry Pi

```python
import board, adafruit_ds3231, time

i2c = board.I2C()
rtc = adafruit_ds3231.DS3231(i2c)

# Set time (once): rtc.datetime = time.struct_time((2024,1,15,12,0,0,0,15,-1))

while True:
    t = rtc.datetime
    print(f"{t.tm_year}-{t.tm_mon:02d}-{t.tm_mday:02d} "
          f"{t.tm_hour:02d}:{t.tm_min:02d}:{t.tm_sec:02d}")
    time.sleep(1)
```
""")

set_docs('Level Shift', """
## Logic Level Shifter (3.3V ↔ 5V)

**Channels:** 4 or 8 bidirectional
**Type:** MOSFET-based (BSS138) — bidirectional without direction control
**Low side:** 3.3V (LV)
**High side:** 5V (HV)
**Speed:** Up to 1 MHz (I2C, SPI, UART)

### Wiring
- LV → 3.3V, HV → 5V, GND → common ground
- LVx ↔ 3.3V device pin, HVx ↔ 5V device pin
""", """
## Arduino

```cpp
// Passive — no code needed.
// Connect 3.3V sensor to LV side, Arduino 5V digital pin to HV side.
// The BSS138 handles translation automatically in both directions.

// Example: 3.3V I2C device on LV1/LV2, Arduino SDA/SCL on HV1/HV2
#include <Wire.h>
void setup() { Wire.begin(); }
void loop() {}
```

## Raspberry Pi

```python
# Passive hardware component — no code needed.
# Raspberry Pi GPIO is 3.3V, so use LV side for Pi, HV side for 5V device.
print("Level shifter is a passive component. Wire LV to Pi GPIO, HV to 5V device.")
```
""")

set_docs('TCA9548', """
## TCA9548A I2C Multiplexer (8-Channel)

**Channels:** 8 individually switchable I2C buses
**I2C address:** 0x70–0x77 (set by A0-A2 pins)
**Supply:** 1.8V–5.5V
**Use case:** Connect multiple I2C devices with the same address

### Usage
Select channel by writing a byte with the desired bit set (e.g., 0x01 for channel 0, 0x04 for channel 2).
Write 0x00 to disable all channels.

Datasheet: https://www.ti.com/lit/ds/symlink/tca9548a.pdf
""", """
## Arduino

```cpp
#include <Wire.h>

#define MUX_ADDR 0x70

void selectChannel(uint8_t ch) {
  Wire.beginTransmission(MUX_ADDR);
  Wire.write(1 << ch);
  Wire.endTransmission();
}

void setup() {
  Wire.begin();
  Serial.begin(9600);

  // Talk to device on channel 0
  selectChannel(0);
  // ... now use Wire normally for device on channel 0

  // Switch to channel 3
  selectChannel(3);
  // ... now use Wire for device on channel 3
}
void loop() {}
```

## Raspberry Pi

```python
import smbus2

bus  = smbus2.SMBus(1)
MUX  = 0x70

def select_channel(ch):
    bus.write_byte(MUX, 1 << ch)

def disable_all():
    bus.write_byte(MUX, 0x00)

select_channel(0)  # activate channel 0
# ... communicate with device at its address normally
select_channel(3)  # switch to channel 3
disable_all()
```
""")

set_docs('Ethernet', """
## Ethernet Shield / Module (W5100 / W5500)

**Chip:** W5100 (original shield) or W5500 (newer, faster)
**Interface:** SPI
**Supply:** 5V
**Protocols:** TCP, UDP, ICMP, IPv4, ARP, IGMP
**Ports:** RJ45 with integrated magnetics
**Library:** Ethernet.h (Arduino, works with both chips)
""", """
## Arduino

```cpp
#include <SPI.h>
#include <Ethernet.h>

byte mac[] = {0xDE,0xAD,0xBE,0xEF,0xFE,0xED};
EthernetServer server(80);

void setup() {
  Ethernet.begin(mac);
  server.begin();
  Serial.begin(9600);
  Serial.print("IP: "); Serial.println(Ethernet.localIP());
}

void loop() {
  EthernetClient client = server.available();
  if (client) {
    client.println("HTTP/1.1 200 OK");
    client.println("Content-Type: text/plain");
    client.println();
    client.println("Hello from Arduino!");
    client.stop();
  }
}
```

## Raspberry Pi

```python
# Pi has built-in Ethernet — no shield needed.
import http.server, socketserver

class Handler(http.server.SimpleHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200)
        self.end_headers()
        self.wfile.write(b"Hello from Pi!")

with socketserver.TCPServer(("", 8080), Handler) as httpd:
    print("Serving on port 8080")
    httpd.serve_forever()
```
""")

# ═══════════════════════════════════════════════════════════════
# POWER
# ═══════════════════════════════════════════════════════════════

set_docs('Buck', """
## Buck Converter (LM2596 / MP1584 / XL4016)

**Type:** Step-down (buck) DC-DC converter
**Input:** 4–40V (LM2596), 4.5–28V (MP1584)
**Output:** 1.25–35V adjustable (trim potentiometer)
**Current:** 3A continuous (LM2596), 3A (MP1584)
**Efficiency:** 75–92%

### Setting Output Voltage
Connect input power, then adjust the trimmer potentiometer while measuring output voltage with a multimeter. Turn clockwise to increase, counter-clockwise to decrease.

⚠️ Set voltage **before** connecting load.
""", """
## Arduino

```cpp
// Passive hardware component — no code.
// Use to power Arduino from higher-voltage source (e.g. 12V → 5V).
// Connect output to Arduino Vin (if 7-12V) or 5V pin (if set to exactly 5V).
void setup() {}
void loop() {}
```

## Raspberry Pi

```python
# Passive hardware component — no code needed.
# Set converter output to 5.1V to power Pi via GPIO 5V pins
# (skip if powering via USB-C which already regulates voltage).
print("Set output voltage to 5.1V before connecting to Raspberry Pi GPIO 5V/GND pins.")
```
""")

set_docs('TP4056', """
## TP4056 LiPo Charger Module

**Cell:** Single cell LiPo / Li-Ion (3.7V nominal, 4.2V full)
**Charge current:** 1A (default, adjustable via PROG resistor)
**Input:** Micro-USB or USB-C (varies by board version)
**Protection:** Some boards include DW01 overcharge/overdischarge protection
**Indicators:** Red = charging, Blue/Green = full

### Notes
- With protection IC board: BAT+ and BAT- are safe outputs for your circuit
- Without protection: add a separate protection board
- Do NOT charge below 0°C or above 45°C

Datasheet: https://dlnmh9ip6v2uc.cloudfront.net/datasheets/Prototyping/TP4056.pdf
""", """
## Arduino

```cpp
// Passive charger — no code required.
// To read battery level, use a voltage divider on an analog pin:
// VBAT → 100kΩ → A0 → 100kΩ → GND

const int BAT_PIN = A0;

void setup() { Serial.begin(9600); }

void loop() {
  float raw = analogRead(BAT_PIN) * (5.0 / 1023.0);
  float vbat = raw * 2.0;  // voltage divider factor
  int pct = map((int)(vbat * 100), 300, 420, 0, 100);
  Serial.printf("Battery: %.2fV  ~%d%%\n", vbat, constrain(pct, 0, 100));
  delay(5000);
}
```

## Raspberry Pi

```python
# Passive charger — no code required for charging.
# Read battery voltage via ADC (MCP3008) with voltage divider:
import spidev, time

spi = spidev.SpiDev(); spi.open(0,0); spi.max_speed_hz = 1350000
def adc(ch=0): r = spi.xfer2([1,(8+ch)<<4,0]); return ((r[1]&3)<<8)+r[2]

while True:
    raw  = adc(0)
    vdiv = raw * (3.3 / 1023.0)
    vbat = vdiv * 2.0
    pct  = max(0, min(100, int((vbat - 3.0) / 1.2 * 100)))
    print(f"Battery: {vbat:.2f}V  ~{pct}%")
    time.sleep(5)
```
""")

set_docs('Battery Holder', """
## Battery Holder

**Types in lab:** AA × 2/4/6, AAA × 2/4, 18650 × 1/2/4, 9V snap
**Voltages:** AA ×4 = 6V, 18650 ×2 = 7.4V nominal
**Connections:** Lead wires (red=+, black=−)
**Use:** External power source for mobile/standalone projects
""", """
## Arduino

```cpp
// No code — connect battery holder output to Arduino Vin (7-12V) or 5V pin.
// Use a buck converter if battery voltage is above 12V.
// Add power switch in series with positive lead for easy on/off.
void setup() {}
void loop() {}
```

## Raspberry Pi

```python
# Connect 18650 ×2 pack through a 5V buck converter to Pi GPIO 5V pin.
# Or use a dedicated Pi UPS HAT for seamless battery backup.
print("Wire battery holder → buck converter → Pi 5V/GND GPIO pins")
```
""")

# ═══════════════════════════════════════════════════════════════
# AUDIO & SOUND
# ═══════════════════════════════════════════════════════════════

set_docs('Buzzer', """
## Piezo Buzzer

**Types:** Active (built-in oscillator — needs only DC) or Passive (needs PWM tone)
**Supply:** 3.3V–5V
**Current:** ~30mA
**Frequency range (passive):** 1–5 kHz typical

Check your buzzer: apply 5V directly — if it beeps it's **active**, if silent it's **passive**.
""", """
## Arduino

```cpp
const int BUZZ = 8;

void setup() { pinMode(BUZZ, OUTPUT); }

void loop() {
  // Active buzzer — just toggle:
  digitalWrite(BUZZ, HIGH); delay(500);
  digitalWrite(BUZZ, LOW);  delay(500);

  // Passive buzzer — use tone():
  // tone(BUZZ, 1000, 500);  // 1kHz for 500ms
  // delay(600);
  // tone(BUZZ, 1500, 300);
  // delay(400);
}
```

## Raspberry Pi

```python
import RPi.GPIO as GPIO, time

BUZZ = 18
GPIO.setmode(GPIO.BCM)
GPIO.setup(BUZZ, GPIO.OUT)

# Active buzzer
GPIO.output(BUZZ, GPIO.HIGH); time.sleep(0.5)
GPIO.output(BUZZ, GPIO.LOW);  time.sleep(0.5)

# Passive buzzer — PWM
pwm = GPIO.PWM(BUZZ, 1000)
pwm.start(50)
time.sleep(0.5)
pwm.ChangeFrequency(1500)
time.sleep(0.3)
pwm.stop()
GPIO.cleanup()
```
""")

set_docs('DFPlayer', """
## DFPlayer Mini MP3 Module

**Format:** MP3, WAV, WMA from MicroSD card
**Interface:** UART at 9600 baud; I/O mode (trigger files via GPIO)
**Supply:** 3.3V–5V
**Output:** Directly drives 3W speaker (amplified)
**Folder structure:** /01/001.mp3, /01/002.mp3 … on SD card
**Library:** DFRobotDFPlayerMini (Arduino)

### Wiring to Arduino (SoftwareSerial)
| DFPlayer | Arduino |
|----------|---------|
| VCC | 5V |
| GND | GND |
| RX | Pin 11 (through 1kΩ) |
| TX | Pin 10 |
| SPK_1/SPK_2 | Speaker (3W) |
""", """
## Arduino

```cpp
#include <SoftwareSerial.h>
#include <DFRobotDFPlayerMini.h>

SoftwareSerial mp3Serial(10, 11);  // RX, TX
DFRobotDFPlayerMini player;

void setup() {
  Serial.begin(9600);
  mp3Serial.begin(9600);
  if (!player.begin(mp3Serial)) {
    Serial.println("DFPlayer not found"); while(1);
  }
  player.volume(20);   // 0-30
  player.play(1);      // play /01/001.mp3
}

void loop() {
  if (player.available()) {
    // playFinished event
    if (player.readType() == DFPlayerPlayFinished) {
      Serial.println("Done");
    }
  }
}
```

## Raspberry Pi

```python
import serial, time

ser = serial.Serial('/dev/ttyS0', 9600, timeout=1)

def cmd(b1, b2):
    pkt = [0x7E,0xFF,0x06,b1,0x00,0x00,b2,0xEF]
    chk = 0xFFFF - sum(pkt[1:6]) + 1
    pkt[6] = (chk >> 8) & 0xFF
    pkt[7] = chk & 0xFF
    ser.write(bytes(pkt))
    time.sleep(0.05)

cmd(0x06, 20)   # set volume to 20
time.sleep(0.1)
cmd(0x03, 1)    # play track 1
```
""")

set_docs('MAX4466', """
## MAX4466 Microphone Amplifier

**Gain:** Adjustable 25x–125x (trimmer on back)
**Frequency:** 20Hz–20kHz
**Output:** Analog biased at VCC/2
**Supply:** 2.4V–5.5V
**Output:** Connect to analog input pin

### Usage
- Read ADC rapidly (>8kHz sample rate) for audio capture
- Subtract 512 (mid-point) for signed audio values
- Use for clap detection, sound level, or basic audio FFT
""", """
## Arduino

```cpp
const int MIC = A0;

void setup() { Serial.begin(115200); }

void loop() {
  int raw = analogRead(MIC);       // 0-1023 (biased at ~512)
  int val = raw - 512;             // signed: -512 to +511
  int level = abs(val);            // sound level (0-512)
  Serial.println(level);
  delayMicroseconds(100);          // ~10kHz sample rate
}
```

## Raspberry Pi

```python
import spidev, time

spi = spidev.SpiDev(); spi.open(0,0); spi.max_speed_hz = 50000
def adc(ch=0): r = spi.xfer2([1,(8+ch)<<4,0]); return ((r[1]&3)<<8)+r[2]

print("Sampling sound level...")
while True:
    samples = [abs(adc(0) - 512) for _ in range(100)]
    print(f"Peak level: {max(samples):4d}")
    time.sleep(0.1)
```
""")

set_docs('Sound Sensor', """
## Sound / Noise Sensor Module (KY-038 / FC-04)

**Outputs:** AO (analog level) + DO (digital threshold trigger)
**Threshold:** Adjustable via onboard trimmer
**Supply:** 5V
**DO output:** HIGH when sound exceeds threshold (active HIGH on most boards)
**Microphone:** Electret condenser
""", """
## Arduino

```cpp
const int AO = A0, DO = 7;

void setup() {
  Serial.begin(9600);
  pinMode(DO, INPUT);
}

void loop() {
  int level = analogRead(AO);
  bool loud  = digitalRead(DO);
  Serial.printf("Level: %4d  %s\n", level, loud ? "LOUD" : "quiet");
  delay(100);
}
```

## Raspberry Pi

```python
import RPi.GPIO as GPIO, spidev, time

DO = 17
GPIO.setmode(GPIO.BCM)
GPIO.setup(DO, GPIO.IN)

spi = spidev.SpiDev(); spi.open(0,0); spi.max_speed_hz = 1350000
def adc(ch=0): r = spi.xfer2([1,(8+ch)<<4,0]); return ((r[1]&3)<<8)+r[2]

while True:
    level = adc(0)
    loud  = GPIO.input(DO)
    print(f"Level: {level:4d}  {'LOUD' if loud else 'quiet'}")
    time.sleep(0.1)
```
""")

# ═══════════════════════════════════════════════════════════════
# VISION
# ═══════════════════════════════════════════════════════════════

set_docs('OV7670', """
## OV7670 Camera Module

**Resolution:** 640×480 (VGA), configurable down to QCIF (176×144)
**Interface:** Parallel DVP (8-bit data bus + VSYNC/HREF/PCLK) + I2C (SCCB) config
**Supply:** 3.3V (use level shifters with 5V Arduino)
**Frame rate:** Up to 30fps (QVGA)
**Note:** Requires significant Arduino memory — use FIFO version (AL422B) for easier capture

⚠️ This module is complex to wire and requires careful timing.
Datasheet: https://www.voti.nl/docs/OV7670.pdf
""", """
## Arduino

```cpp
// OV7670 requires a FIFO buffer board (AL422B) for reliable capture on Arduino.
// Without FIFO, it's very timing-sensitive. See ArduCAM library for examples.
// Basic I2C config registers via SCCB:

#include <Wire.h>
#define OV7670_ADDR 0x21

void wrReg(uint8_t reg, uint8_t val) {
  Wire.beginTransmission(OV7670_ADDR);
  Wire.write(reg); Wire.write(val);
  Wire.endTransmission();
}

void setup() {
  Wire.begin();
  wrReg(0x12, 0x80);  // soft reset
  delay(100);
  // Further configuration required — see OV7670 register map
}
void loop() {}
```

## Raspberry Pi

```python
# Use Pi Camera Module instead for easier integration.
# OV7670 can be connected via USB UVC bridge chip or custom FPGA/CSI adapter.
# For direct use, install v4l2 driver:
# sudo modprobe v4l2loopback

import cv2

cap = cv2.VideoCapture(0)  # /dev/video0
ret, frame = cap.read()
if ret:
    cv2.imwrite('capture.jpg', frame)
    print("Saved capture.jpg")
cap.release()
```
""")

set_docs('Pixy', """
## Pixy2 Smart Vision Sensor

**Resolution:** 316×208 pixels
**Interface:** SPI, I2C, UART, USB, or digital/analog GPIO
**Supply:** 5V (USB) or 6–10V (servo header)
**Features:** Color signature tracking (up to 7), barcode/QR detection, line tracking
**PixyMon:** Desktop app for configuration and tuning
**Library:** Pixy2 (Arduino), pixy2 Python library (Pi)

Configure signatures using PixyMon — teach it colors by pressing button while pointing at object.
""", """
## Arduino

```cpp
#include <Pixy2.h>

Pixy2 pixy;

void setup() {
  Serial.begin(9600);
  pixy.init();
}

void loop() {
  pixy.ccc.getBlocks();
  if (pixy.ccc.numBlocks) {
    for (int i = 0; i < pixy.ccc.numBlocks; i++) {
      auto b = pixy.ccc.blocks[i];
      Serial.printf("Sig:%d  X:%d  Y:%d  W:%d  H:%d\n",
        b.m_signature, b.m_x, b.m_y, b.m_width, b.m_height);
    }
  }
  delay(100);
}
```

## Raspberry Pi

```python
from pixy import *
import ctypes

pixy_init()
types = BlockArray(100)

while True:
    count = pixy_get_blocks(100, types)
    if count > 0:
        for i in range(count):
            b = types[i]
            print(f"Sig:{b.type}  X:{b.x}  Y:{b.y}  W:{b.width}  H:{b.height}")
```
""")

# ═══════════════════════════════════════════════════════════════
# COMBO / MULTI-FUNCTION
# ═══════════════════════════════════════════════════════════════

set_docs('MPU-6050', """
## MPU-6050 6-Axis IMU (Accelerometer + Gyroscope)

**Sensors:** 3-axis accelerometer ±2/4/8/16g, 3-axis gyroscope ±250/500/1000/2000°/s
**Interface:** I2C (0x68 or 0x69 via AD0 pin)
**Supply:** 3.3V–5V (onboard regulator on GY-521 breakout)
**DMP:** Digital Motion Processor for quaternion/Euler output
**Library:** MPU6050 by Electronic Cats, or I2Cdev

Datasheet: https://invensense.tdk.com/wp-content/uploads/2015/02/MPU-6000-Datasheet1.pdf
""", """
## Arduino

```cpp
#include <Wire.h>
#include <MPU6050.h>

MPU6050 mpu;

void setup() {
  Serial.begin(9600);
  Wire.begin();
  mpu.initialize();
  if (!mpu.testConnection()) Serial.println("MPU6050 not found");
}

void loop() {
  int16_t ax,ay,az,gx,gy,gz;
  mpu.getMotion6(&ax,&ay,&az,&gx,&gy,&gz);
  Serial.printf("Accel: %6d %6d %6d  Gyro: %6d %6d %6d\n",
    ax,ay,az,gx,gy,gz);
  delay(100);
}
```

## Raspberry Pi

```python
import smbus2, time, math

bus  = smbus2.SMBus(1)
ADDR = 0x68
bus.write_byte_data(ADDR, 0x6B, 0)  # wake up

def read_word(reg):
    h = bus.read_byte_data(ADDR, reg)
    l = bus.read_byte_data(ADDR, reg+1)
    val = (h << 8) + l
    return val - 65536 if val >= 32768 else val

while True:
    ax = read_word(0x3B) / 16384.0
    ay = read_word(0x3D) / 16384.0
    az = read_word(0x3F) / 16384.0
    gx = read_word(0x43) / 131.0
    roll  = math.atan2(ay, az) * 180 / math.pi
    pitch = math.atan2(-ax, math.sqrt(ay**2 + az**2)) * 180 / math.pi
    print(f"Roll:{roll:6.1f}°  Pitch:{pitch:6.1f}°  Gz:{gx:6.1f}°/s")
    time.sleep(0.1)
```
""")

set_docs('BNO055', """
## BNO055 9-Axis Absolute Orientation Sensor

**Sensors:** 3-axis accelerometer, gyroscope, magnetometer (9-DOF)
**Output:** Quaternion, Euler angles, linear acceleration, gravity vector
**Interface:** I2C (0x28 or 0x29) or UART
**Supply:** 3.3V–5V (breakout with regulator)
**Key feature:** Onboard sensor fusion — outputs absolute orientation without external library

Datasheet: https://www.bosch-sensortec.com/media/boschsensortec/downloads/datasheets/bst-bno055-ds000.pdf
""", """
## Arduino

```cpp
#include <Wire.h>
#include <Adafruit_BNO055.h>

Adafruit_BNO055 bno(55, 0x28);

void setup() {
  Serial.begin(9600);
  bno.begin();
  bno.setExtCrystalUse(true);
}

void loop() {
  sensors_event_t event;
  bno.getEvent(&event);
  Serial.printf("Heading:%.1f  Roll:%.1f  Pitch:%.1f\n",
    event.orientation.x, event.orientation.y, event.orientation.z);
  delay(100);
}
```

## Raspberry Pi

```python
import board, adafruit_bno055, time

i2c  = board.I2C()
sensor = adafruit_bno055.BNO055_I2C(i2c)

while True:
    euler = sensor.euler
    print(f"Heading:{euler[0]:.1f}°  Roll:{euler[2]:.1f}°  Pitch:{euler[1]:.1f}°")
    time.sleep(0.1)
```
""")

set_docs('GPS', """
## GPS Module (NEO-6M / NEO-7M / NEO-8M)

**Protocol:** NMEA 0183 sentences (GPGGA, GPRMC, GPGSV…)
**Interface:** UART at 9600 baud (default)
**Supply:** 3.3V–5V
**Antenna:** Patch antenna (built-in or external SMA)
**TTFF:** ~30s cold start, ~1s hot start
**Accuracy:** 2.5m CEP
**Library:** TinyGPS++ (Arduino)

Datasheet: https://www.u-blox.com/sites/default/files/products/documents/NEO-6_DataSheet_%28GPS.G6-HW-09005%29.pdf
""", """
## Arduino

```cpp
#include <SoftwareSerial.h>
#include <TinyGPS++.h>

SoftwareSerial gpsSerial(4, 3);  // RX, TX
TinyGPSPlus gps;

void setup() {
  Serial.begin(9600);
  gpsSerial.begin(9600);
}

void loop() {
  while (gpsSerial.available())
    gps.encode(gpsSerial.read());

  if (gps.location.isUpdated()) {
    Serial.printf("Lat: %.6f  Lon: %.6f  Alt: %.1fm  Sats: %d\n",
      gps.location.lat(), gps.location.lng(),
      gps.altitude.meters(), gps.satellites.value());
  }
}
```

## Raspberry Pi

```python
import serial, pynmea2, time

ser = serial.Serial('/dev/ttyS0', 9600, timeout=1)

while True:
    line = ser.readline().decode('ascii', errors='replace').strip()
    if line.startswith('$GPRMC') or line.startswith('$GNRMC'):
        try:
            msg = pynmea2.parse(line)
            if msg.status == 'A':
                print(f"Lat:{msg.latitude:.6f}  Lon:{msg.longitude:.6f}  Speed:{msg.spd_over_grnd}kn")
        except pynmea2.ParseError:
            pass
```
""")

# ═══════════════════════════════════════════════════════════════
# MICROCONTROLLERS (update existing seed_demo items to tabbed format)
# ═══════════════════════════════════════════════════════════════

set_docs('Arduino Uno', """
## Arduino Uno R3

**Microcontroller:** ATmega328P @ 16 MHz
**Flash:** 32 KB | **SRAM:** 2 KB | **EEPROM:** 1 KB
**Digital I/O:** 14 pins (6 PWM)
**Analog In:** 6 (A0–A5)
**Operating Voltage:** 5V
**Input Voltage:** 7–12V (Vin jack)
**Max current per pin:** 40mA
**USB:** Type-B via ATmega16U2 (appears as COM/ttyUSB)

Datasheet: https://docs.arduino.cc/hardware/uno-rev3
""", """
## Arduino

```cpp
// Blink built-in LED (pin 13)
void setup() {
  pinMode(LED_BUILTIN, OUTPUT);
  Serial.begin(9600);
}

void loop() {
  digitalWrite(LED_BUILTIN, HIGH);
  Serial.println("ON");
  delay(1000);
  digitalWrite(LED_BUILTIN, LOW);
  Serial.println("OFF");
  delay(1000);
}
```

## Raspberry Pi

```python
# The Uno appears as a serial device on the Pi
import serial, time

ser = serial.Serial('/dev/ttyUSB0', 9600, timeout=2)
time.sleep(2)  # wait for Arduino reset

while True:
    if ser.in_waiting:
        print("Arduino:", ser.readline().decode().strip())
    ser.write(b'ping\n')
    time.sleep(1)
```
""", overwrite=True)

set_docs('Arduino Mega', """
## Arduino Mega 2560

**Microcontroller:** ATmega2560 @ 16 MHz
**Flash:** 256 KB | **SRAM:** 8 KB | **EEPROM:** 4 KB
**Digital I/O:** 54 pins (15 PWM)
**Analog In:** 16 (A0–A15)
**Hardware Serial:** 4 UARTs (Serial, Serial1, Serial2, Serial3)
**Operating Voltage:** 5V | **Input:** 7–12V

Datasheet: https://docs.arduino.cc/hardware/mega-2560
""", """
## Arduino

```cpp
// Use all 4 hardware UARTs
void setup() {
  Serial.begin(9600);   // USB
  Serial1.begin(9600);  // pins 18/19
  Serial2.begin(9600);  // pins 16/17
  Serial3.begin(9600);  // pins 14/15
  Serial.println("Mega 2560 ready — 4 UARTs available");
}

void loop() {
  if (Serial1.available())
    Serial.print("S1: " + String((char)Serial1.read()));
}
```

## Raspberry Pi

```python
import serial, time

ser = serial.Serial('/dev/ttyUSB0', 9600, timeout=2)
time.sleep(2)
ser.write(b'Hello Mega\n')
print(ser.readline().decode().strip())
```
""", overwrite=True)

set_docs('Arduino Nano', """
## Arduino Nano

**Microcontroller:** ATmega328P @ 16 MHz (same as Uno)
**Flash:** 32 KB | **SRAM:** 2 KB
**Digital I/O:** 22 (14 digital + 8 analog-capable)
**PWM pins:** 6
**Operating Voltage:** 5V | **Input:** 7–12V (Vin)
**USB:** Mini-B (older) or Type-C (Nano Every/newer)
**Form factor:** Breadboard-friendly DIP

Datasheet: https://docs.arduino.cc/hardware/nano
""", """
## Arduino

```cpp
// Nano is pin-compatible with Uno for most purposes
void setup() {
  Serial.begin(9600);
  pinMode(13, OUTPUT);  // built-in LED same as Uno
}

void loop() {
  digitalWrite(13, HIGH); delay(500);
  digitalWrite(13, LOW);  delay(500);
  Serial.println("Nano running");
}
```

## Raspberry Pi

```python
import serial, time

# Older Nanos use CH340 chip — may need driver on some systems
ser = serial.Serial('/dev/ttyUSB0', 9600, timeout=2)
time.sleep(2)
print(ser.readline().decode().strip())
```
""", overwrite=True)

set_docs('ESP32 Dev', """
## ESP32 DevKit

**CPU:** Xtensa LX6 dual-core @ 240 MHz
**Flash:** 4 MB (typical) | **SRAM:** 520 KB
**Wi-Fi:** 802.11 b/g/n 2.4 GHz
**Bluetooth:** BT 4.2 + BLE
**GPIO:** 34 programmable pins (note: some input-only)
**ADC:** 18-channel 12-bit | **DAC:** 2-channel 8-bit
**Touch:** 10 capacitive touch pins
**Operating Voltage:** 3.3V logic

Program via Arduino IDE (esp32 board package) or MicroPython or ESP-IDF.

Pinout: https://randomnerdtutorials.com/esp32-pinout-reference-gpios/
""", """
## Arduino

```cpp
#include <WiFi.h>

const char* ssid = "YOUR_SSID";
const char* pass = "YOUR_PASSWORD";

void setup() {
  Serial.begin(115200);
  WiFi.begin(ssid, pass);
  while (WiFi.status() != WL_CONNECTED) { delay(500); Serial.print("."); }
  Serial.println("\nConnected! IP: " + WiFi.localIP().toString());
}

void loop() {
  // Use WebServer, HTTPClient, MQTT, BLE, etc.
}
```

## Raspberry Pi

```python
# Flash MicroPython onto ESP32, then communicate via serial
import serial, time

ser = serial.Serial('/dev/ttyUSB0', 115200, timeout=2)
time.sleep(2)

# Send MicroPython REPL commands
ser.write(b'import machine; machine.freq()\r\n')
time.sleep(0.5)
print(ser.read(200).decode())
```
""", overwrite=True)

set_docs('ESP8266', """
## ESP8266 NodeMCU

**CPU:** Tensilica L106 @ 80/160 MHz
**Flash:** 4 MB | **SRAM:** 80 KB
**Wi-Fi:** 802.11 b/g/n 2.4 GHz
**GPIO:** 17 (NodeMCU breakout, 10 usable)
**ADC:** 1 channel (0–1V, 10-bit) via A0
**Operating Voltage:** 3.3V logic

Datasheet: https://www.espressif.com/sites/default/files/documentation/esp8266-technical_reference_en.pdf
""", """
## Arduino

```cpp
#include <ESP8266WiFi.h>
#include <ESP8266WebServer.h>

const char* ssid = "YOUR_SSID";
const char* pass = "YOUR_PASSWORD";

ESP8266WebServer server(80);

void setup() {
  Serial.begin(115200);
  WiFi.begin(ssid, pass);
  while (WiFi.status() != WL_CONNECTED) delay(500);
  server.on("/", []() {
    server.send(200, "text/plain", "Hello from ESP8266!");
  });
  server.begin();
  Serial.println("IP: " + WiFi.localIP().toString());
}

void loop() { server.handleClient(); }
```

## Raspberry Pi

```python
# Flash MicroPython (esptool): esptool.py write_flash -fm dio 0x00000 firmware.bin
import serial, time

ser = serial.Serial('/dev/ttyUSB0', 115200, timeout=1)
time.sleep(1)
ser.write(b'import network; sta=network.WLAN(network.STA_IF); sta.active(True); sta.connect("ssid","pass")\r\n')
time.sleep(3)
ser.write(b'print(sta.isconnected(), sta.ifconfig())\r\n')
time.sleep(1)
print(ser.read(300).decode())
```
""", overwrite=True)

# Raspberry Pi models
set_docs('Raspberry Pi 4', """
## Raspberry Pi 4 Model B

**CPU:** Broadcom BCM2711 quad-core Cortex-A72 @ 1.5 GHz
**RAM:** 2GB / 4GB / 8GB LPDDR4
**Storage:** MicroSD + USB boot
**USB:** 2× USB 3.0 + 2× USB 2.0
**Display:** 2× Micro-HDMI (up to 4K)
**GPIO:** 40-pin (3.3V logic)
**Connectivity:** Gigabit Ethernet, Wi-Fi 802.11ac, Bluetooth 5.0
**Power:** 5V/3A USB-C

Pinout: https://pinout.xyz
""", """
## Arduino

```python
# Use Pi as a host — communicate with Arduino over USB serial
import serial, time

ser = serial.Serial('/dev/ttyUSB0', 9600, timeout=2)
time.sleep(2)
ser.write(b'hello\n')
print("Arduino says:", ser.readline().decode().strip())
```

## Raspberry Pi

```python
import RPi.GPIO as GPIO
import time

# Blink GPIO 18
GPIO.setmode(GPIO.BCM)
GPIO.setup(18, GPIO.OUT)

try:
    while True:
        GPIO.output(18, GPIO.HIGH); time.sleep(0.5)
        GPIO.output(18, GPIO.LOW);  time.sleep(0.5)
finally:
    GPIO.cleanup()
```
""")

set_docs('Raspberry Pi Pico', """
## Raspberry Pi Pico / Pico W

**CPU:** RP2040 dual-core Cortex-M0+ @ 133 MHz
**Flash:** 2 MB | **SRAM:** 264 KB
**GPIO:** 26 multi-function (3.3V logic)
**ADC:** 3× 12-bit (+ 1 internal temp)
**PWM:** 16 channels
**Interfaces:** 2× SPI, 2× I2C, 2× UART, 8× PIO
**Pico W adds:** 802.11n Wi-Fi, Bluetooth 5.2 LE
**Programming:** MicroPython or C/C++ SDK

Pinout: https://datasheets.raspberrypi.com/pico/Pico-R3-A4-Pinout.pdf
""", """
## Arduino

```cpp
// Install "Arduino Mbed OS RP2040 Boards" in Board Manager
void setup() {
  Serial.begin(115200);
  pinMode(LED_BUILTIN, OUTPUT);  // GP25 on Pico
}

void loop() {
  digitalWrite(LED_BUILTIN, HIGH); delay(500);
  digitalWrite(LED_BUILTIN, LOW);  delay(500);
  Serial.println("Pico running via Arduino IDE");
}
```

## Raspberry Pi

```python
# MicroPython (flash UF2 from https://micropython.org/download/rp2-pico/)
# Connect via Thonny IDE or mpremote

# main.py on Pico:
from machine import Pin
import time

led = Pin(25, Pin.OUT)  # or "LED" on Pico W

while True:
    led.toggle()
    time.sleep(0.5)
```
""")

# ═══════════════════════════════════════════════════════════════
# REMAINING COMMON ITEMS
# ═══════════════════════════════════════════════════════════════

set_docs('DC Motor', """
## DC Motor

**Type:** Brushed DC motor
**Voltage:** 3V–12V depending on model
**Control:** Requires motor driver (L298N, L293D, or MOSFET + relay)
**Direction:** Reverse polarity to reverse spin
**Speed:** Control with PWM via enable pin on driver

**Never** connect directly to Arduino GPIO — GPIO can only source 40mA, most DC motors draw 100mA+.
""", """
## Arduino

```cpp
// Using L298N driver, Motor A
const int ENA = 5, IN1 = 6, IN2 = 7;

void setup() {
  pinMode(ENA, OUTPUT); pinMode(IN1, OUTPUT); pinMode(IN2, OUTPUT);
}

void setMotor(int speed) {  // -255 to 255
  if (speed >= 0) { digitalWrite(IN1,HIGH); digitalWrite(IN2,LOW); }
  else { digitalWrite(IN1,LOW); digitalWrite(IN2,HIGH); speed = -speed; }
  analogWrite(ENA, speed);
}

void loop() {
  setMotor(200); delay(2000);
  setMotor(0);   delay(500);
  setMotor(-200);delay(2000);
  setMotor(0);   delay(500);
}
```

## Raspberry Pi

```python
from gpiozero import Motor
import time

motor = Motor(forward=20, backward=21, enable=12, pwm=True)

motor.forward(0.8)   # 80% speed
time.sleep(2)
motor.stop()
time.sleep(0.5)
motor.backward(0.8)
time.sleep(2)
motor.stop()
```
""")

set_docs('Linear Actuator', """
## Linear Actuator

**Type:** Electric linear actuator (DC motor + lead screw)
**Voltage:** 12V DC typical
**Force:** 50N–1000N depending on model
**Stroke:** 50mm–300mm typical
**Speed:** 5–50mm/s
**Control:** Via relay (on/off) or L298N (directional + PWM speed)

Use limit switches or encoder feedback for position control.
""", """
## Arduino

```cpp
// Controlled via L298N (directional with PWM speed)
const int ENA = 5, IN1 = 6, IN2 = 7;
const int LIMIT_EXTEND = 2, LIMIT_RETRACT = 3;

void setup() {
  pinMode(ENA,OUTPUT); pinMode(IN1,OUTPUT); pinMode(IN2,OUTPUT);
  pinMode(LIMIT_EXTEND, INPUT_PULLUP);
  pinMode(LIMIT_RETRACT, INPUT_PULLUP);
}

void extend()  { digitalWrite(IN1,HIGH); digitalWrite(IN2,LOW);  analogWrite(ENA,200); }
void retract() { digitalWrite(IN1,LOW);  digitalWrite(IN2,HIGH); analogWrite(ENA,200); }
void stop()    { analogWrite(ENA, 0); }

void loop() {
  extend();
  while (digitalRead(LIMIT_EXTEND)) {}  // wait for limit switch
  stop(); delay(2000);
  retract();
  while (digitalRead(LIMIT_RETRACT)) {}
  stop(); delay(2000);
}
```

## Raspberry Pi

```python
import RPi.GPIO as GPIO, time

ENA, IN1, IN2 = 12, 20, 21
LIM_EXT, LIM_RET = 17, 27

GPIO.setmode(GPIO.BCM)
GPIO.setup([ENA,IN1,IN2], GPIO.OUT)
GPIO.setup([LIM_EXT,LIM_RET], GPIO.IN, pull_up_down=GPIO.PUD_UP)

pwm = GPIO.PWM(ENA, 1000); pwm.start(0)

def extend():
    GPIO.output(IN1,GPIO.HIGH); GPIO.output(IN2,GPIO.LOW); pwm.ChangeDutyCycle(80)

def retract():
    GPIO.output(IN1,GPIO.LOW); GPIO.output(IN2,GPIO.HIGH); pwm.ChangeDutyCycle(80)

def stop(): pwm.ChangeDutyCycle(0)

extend()
while GPIO.input(LIM_EXT): pass
stop(); time.sleep(2)
retract()
while GPIO.input(LIM_RET): pass
stop()
GPIO.cleanup()
```
""")

set_docs('Boost Converter', """
## Boost Converter (DC-DC Step-Up)

**Type:** Step-up (boost) DC-DC converter
**Input:** 2–24V
**Output:** 5–28V adjustable (higher than input)
**Current:** 2–3A (varies by module)
**Use cases:** 5V from 3.7V LiPo, 12V from 5V USB bank

### Setting Output Voltage
Adjust trimmer with input connected, no load, measuring output with multimeter.
Always set voltage before connecting load.
""", """
## Arduino

```cpp
// Passive hardware — no code needed.
// Common use: boost 3.7V LiPo to 5V to power a 5V Arduino.
void setup() {}
void loop() {}
```

## Raspberry Pi

```python
print("Passive component — set output voltage to 5.1V before connecting to Pi.")
```
""")

set_docs('Voltage Regulator', """
## Voltage Regulator (LM7805 / AMS1117)

**LM7805:** Linear regulator, 5V fixed, 1.5A max, requires heatsink above 500mA
**AMS1117-3.3:** Linear regulator, 3.3V fixed, 1A max
**Dropout:** ~2V (LM7805 needs ≥7V in; AMS1117-3.3 needs ≥4.75V in)
**Efficiency:** Low — excess voltage dissipated as heat

For efficiency above 500mA, use a switching buck converter instead.
""", """
## Arduino

```cpp
// Passive — no code. LM7805 converts 7-35V to stable 5V.
// Wiring: Input → IN pin, GND → GND, OUT → Arduino 5V or circuit
// Add 0.33µF on input, 0.1µF on output for stability.
void setup() {}
void loop() {}
```

## Raspberry Pi

```python
# AMS1117-3.3 converts 5V to 3.3V for 3.3V devices.
# Note: Pi GPIO is 3.3V logic — don't apply 5V to GPIO pins.
print("Passive hardware — no code needed.")
```
""")

# ═══════════════════════════════════════════════════════════════
# FINAL SUMMARY
# ═══════════════════════════════════════════════════════════════

with app.app_context():
    total = Item.query.count()
    with_docs = Item.query.filter(Item.documentation != None, Item.documentation != '').count()

print(f"""
{'═'*60}
Documentation seeding complete.
  Updated:     {updated}
  Skipped:     {skipped} (already had docs)
  Total items: {total}
  Items with docs: {with_docs} / {total}

To overwrite existing docs: python seed_documentation.py --overwrite
{'═'*60}
""")
