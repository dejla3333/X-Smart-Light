# X Smart Light

A desktop voice-control application for three LEDs connected to an Arduino Uno.

X Smart Light allows users to control red, green, and white LEDs using voice commands through a Python desktop application.

## Demo Video

[▶ Watch X Smart Light Demo](./video_2026-12-23_23-26-17.mp4)

## Features

- Voice-controlled LED system.
- Control three LEDs independently.
- Turn all LEDs on or off with one command.
- Desktop control dashboard.
- Real-time LED status updates.
- Voice feedback using text-to-speech.
- Arduino and Python serial communication.

## Hardware Requirements

- Arduino Uno
- Red LED
- Green LED
- White LED
- 3 × 220-ohm resistors
- Breadboard
- Jumper wires
- USB cable

## Hardware Wiring

Use one 220-ohm resistor for each LED.

| LED | Arduino Pin |
|---|---|
| Red LED | D4 |
| Green LED | D5 |
| White LED | D6 |

### Connections

- Red: D4 → 220Ω resistor → LED long leg.
- Green: D5 → 220Ω resistor → LED long leg.
- White: D6 → 220Ω resistor → LED long leg.
- Connect all LED short legs to GND.

**Important:** Never connect LEDs directly to Arduino pins without resistors.

## Project Structure

```text
X-Smart-Light/
│
├── arduino/
│   └── X_Smart_Light.ino
│
├── x.py
├── config.py
├── requirements.txt
├── video_2026-12-23_23-26-17.mp4
├── README.md
└── .gitignore
