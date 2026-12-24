
# X Smart Light

A desktop voice-control application for three LEDs connected to an Arduino Uno.

X Smart Light allows users to control red, green, and white LEDs using voice commands through a Python desktop application.

## Demo Video

<video src="./video_2026-12-23_23-26-17.mp4" controls width="100%">
  Your browser does not support video playback.
</video>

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
```

## Installation and Setup

### 1. Clone the Repository

```powershell
git clone https://github.com/dejla3333/X-Smart-Light.git

cd X-Smart-Light
```

### 2. Upload the Arduino Program

1. Open Arduino IDE.
2. Open `arduino/X_Smart_Light.ino`.
3. Select Arduino Uno.
4. Select the correct COM port.
5. Upload the sketch.
6. Close Arduino IDE Serial Monitor.

### 3. Create a Python Virtual Environment

This project uses Python 3.12.

```powershell
py -3.12 -m venv .venv
```

Activate the environment:

```powershell
.\.venv\Scripts\Activate.ps1
```

Upgrade pip:

```powershell
python -m pip install --upgrade pip
```

Install dependencies:

```powershell
pip install -r requirements.txt
```

If PyAudio fails to install, use a compatible wheel for your Python version from a trusted source.

### 4. Configure the Arduino COM Port

Open `config.py` and check the serial port:

```python
SERIAL_PORT = "COM5"
```

Change `COM5` if your Arduino uses another port.

### 5. Run the Application

```powershell
py -3.12 x.py
```

## Voice Commands

| Voice Command | Action |
|---|---|
| Turn on the red light | Turns on the red LED |
| Turn off the red light | Turns off the red LED |
| Turn on the green light | Turns on the green LED |
| Turn off the green light | Turns off the green LED |
| Turn on the white light | Turns on the white LED |
| Turn off the white light | Turns off the white LED |
| Turn on all lights | Turns on all LEDs |
| Turn off all lights | Turns off all LEDs |

## Technologies Used

- **Python** – Application logic and voice control.
- **Arduino Uno** – Hardware control.
- **SpeechRecognition** – Voice recognition.
- **PyAudio** – Microphone input.
- **PySerial** – Serial communication.
- **pyttsx3** – Text-to-speech feedback.

## How It Works

1. The microphone captures the user's voice.
2. Speech recognition converts speech into text.
3. Python identifies the requested command.
4. PySerial sends the command to Arduino.
5. Arduino controls the LEDs.
6. Arduino sends an acknowledgement to Python.
7. The dashboard updates the LED status.
8. The application provides voice feedback.

## Important Notes

- Speech recognition uses Google's online recognition service and requires an internet connection.
- Text-to-speech responses are generated locally using pyttsx3.
- Windows must allow microphone access for desktop applications.
- Close Arduino Serial Monitor before running the Python application.
- Only one application should normally access the Arduino COM port at a time.

## Future Improvements

- Add more smart devices.
- Support additional voice commands.
- Improve the desktop dashboard.
- Add wireless communication.
- Integrate sensors for automated lighting.
