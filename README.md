<<<<<<< HEAD
# X Smart Light

A desktop voice-control application for three LEDs connected to an Arduino Uno.
## Demo Video

<video src="./video_2026-12-23_23-26-17.mp4" controls width="100%">
  Your browser does not support video playback.
</video>
## Hardware wiring

Use one 220-ohm resistor for each LED:

- Red LED: Arduino D4 -> resistor -> LED long leg; short leg -> GND.
- Green LED: Arduino D5 -> resistor -> LED long leg; short leg -> GND.
- White LED: Arduino D6 -> resistor -> LED long leg; short leg -> GND.

The LED long leg is the anode (+). The short leg is the cathode (-).
Do not connect LEDs directly to Arduino pins without resistors.

## 1. Upload Arduino program

1. Open `arduino/X_Smart_Light.ino` in Arduino IDE.
2. Select **Arduino Uno** and the correct COM port.
3. Upload the sketch.
4. Close Arduino IDE Serial Monitor before running the Python app.

## 2. Install Python dependencies (Windows / Python 3.12)

Open PowerShell in this project folder:

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
```

If PyAudio fails to install, use a compatible PyAudio wheel for your Python version or install PyAudio using a trusted Python package source. Do not install a wheel built for a different Python version.

## 3. Set the Arduino COM port

Open `config.py` and change `SERIAL_PORT` if your Arduino is not on COM5.

## 4. Run

```powershell
py -3.12 x.py
```

## Voice commands

- "Turn on the red light"
- "Turn off the red light"
- "Turn on the green light"
- "Turn off the green light"
- "Turn on the white light"
- "Turn off the white light"
- "Turn on all lights"
- "Turn off all lights"

Speech recognition uses Google's online recognition service and requires an internet connection. Text-to-speech responses are generated locally with pyttsx3.

## Notes

- The app reads Arduino acknowledgements and updates the dashboard from the returned serial messages.
- Windows must allow microphone access for desktop apps.
- Close Arduino Serial Monitor before launching the app because only one program can normally use the COM port at a time.
=======
# X-Smart-Light
>>>>>>> 71934c1b5d7ae20b78f919c7a7920128981ad191
