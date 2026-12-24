
import tkinter as tk
from tkinter.scrolledtext import ScrolledText
import queue
import threading
import time
import re

import serial
import speech_recognition as sr
import pyttsx3

from config import (
    APP_NAME,
    SERIAL_PORT,
    BAUD_RATE,
    SPEECH_LANGUAGE,
    SPEECH_RATE,
    SPEECH_VOLUME
)


# =========================================================
# THEME
# =========================================================

BG = "#080D18"
SIDEBAR = "#0D1626"
PANEL = "#111D30"
CARD = "#17263B"
CARD_HOVER = "#20334D"

ACCENT = "#00E5B0"
BLUE = "#38BDF8"
WHITE = "#F1F5F9"
MUTED = "#8494AA"
RED = "#FF5263"
GREEN = "#00E5A0"

COLORS = {
    "RED": "#FF5263",
    "GREEN": "#00E5A0",
    "WHITE": "#EAF2FF"
}


class XSmartLight:

    def __init__(self, root):

        self.root = root
        self.root.title(APP_NAME)
        self.root.geometry("1180x780")
        self.root.minsize(1000, 700)
        self.root.configure(bg=BG)

        self.events = queue.Queue()
        self.speech_queue = queue.Queue()

        self.arduino = None
        self.serial_lock = threading.Lock()

        self.voice_running = False
        self.voice_thread = None

        self.states = {
            name: False for name in COLORS
        }

        # Remembers the last light mentioned, so "turn it off" works.
        self.last_selected_light = None

        self.pending_commands = {}
        self.pending_lock = threading.Lock()

        self.recognizer = sr.Recognizer()
        self.recognizer.pause_threshold = 0.7

        self.build_ui()

        threading.Thread(
            target=self.speech_worker,
            daemon=True
        ).start()

        self.connect_arduino()

        self.root.after(100, self.process_events)
        self.root.protocol("WM_DELETE_WINDOW", self.close)

    # =====================================================
    # UI
    # =====================================================

    def build_ui(self):

        # Main layout
        self.root.grid_rowconfigure(0, weight=1)
        self.root.grid_columnconfigure(1, weight=1)

        # Sidebar
        self.sidebar = tk.Frame(
            self.root,
            bg=SIDEBAR,
            width=230
        )

        self.sidebar.grid(row=0, column=0, sticky="ns")
        self.sidebar.grid_propagate(False)

        self.build_sidebar()

        # Main content
        self.main = tk.Frame(
            self.root,
            bg=BG
        )

        self.main.grid(
            row=0,
            column=1,
            sticky="nsew",
            padx=25,
            pady=22
        )

        self.main.grid_columnconfigure(0, weight=1)
        self.main.grid_rowconfigure(4, weight=1)

        self.build_header()
        self.build_overview()
        self.build_lights()
        self.build_assistant()
        self.build_activity()

    def build_sidebar(self):

        tk.Label(
            self.sidebar,
            text="X",
            font=("Segoe UI", 48, "bold"),
            fg=ACCENT,
            bg=SIDEBAR
        ).pack(pady=(35, 0))

        tk.Label(
            self.sidebar,
            text="SMART SYSTEM",
            font=("Segoe UI", 10, "bold"),
            fg=WHITE,
            bg=SIDEBAR
        ).pack()

        tk.Label(
            self.sidebar,
            text="VOICE CONTROL CENTER",
            font=("Segoe UI", 8),
            fg=MUTED,
            bg=SIDEBAR
        ).pack(pady=(3, 45))

        self.sidebar_item("⌂", "Dashboard", True)
        self.sidebar_item("◉", "Light Control", False)
        self.sidebar_item("♫", "Voice Assistant", False)
        self.sidebar_item("▤", "Activity History", False)

        tk.Frame(
            self.sidebar,
            bg="#24334A",
            height=1
        ).pack(fill="x", padx=22, pady=35)

        tk.Label(
            self.sidebar,
            text="SYSTEM STATUS",
            font=("Segoe UI", 9, "bold"),
            fg=MUTED,
            bg=SIDEBAR
        ).pack(anchor="w", padx=23)

        self.sidebar_connection = tk.Label(
            self.sidebar,
            text="●  Connecting...",
            font=("Segoe UI", 10, "bold"),
            fg=RED,
            bg=SIDEBAR
        )

        self.sidebar_connection.pack(
            anchor="w",
            padx=23,
            pady=12
        )

        tk.Label(
            self.sidebar,
            text="X SMART LIGHT\nVersion 2.0",
            font=("Segoe UI", 9),
            fg=MUTED,
            bg=SIDEBAR,
            justify="left"
        ).pack(side="bottom", anchor="w", padx=23, pady=25)

    def sidebar_item(self, icon, title, active):

        color = ACCENT if active else MUTED
        bg = "#172A3E" if active else SIDEBAR

        frame = tk.Frame(
            self.sidebar,
            bg=bg
        )

        frame.pack(fill="x", padx=12, pady=5)

        tk.Label(
            frame,
            text=icon,
            font=("Segoe UI", 17),
            fg=color,
            bg=bg
        ).pack(side="left", padx=(15, 12), pady=12)

        tk.Label(
            frame,
            text=title,
            font=("Segoe UI", 10, "bold"),
            fg=WHITE if active else MUTED,
            bg=bg
        ).pack(side="left")

    # =====================================================
    # HEADER
    # =====================================================

    def build_header(self):

        header = tk.Frame(
            self.main,
            bg=BG
        )

        header.grid(
            row=0,
            column=0,
            sticky="ew",
            pady=(0, 22)
        )

        tk.Label(
            header,
            text="Good to see you.",
            font=("Segoe UI", 23, "bold"),
            fg=WHITE,
            bg=BG
        ).pack(anchor="w")

        tk.Label(
            header,
            text="Control your environment with your voice.",
            font=("Segoe UI", 10),
            fg=MUTED,
            bg=BG
        ).pack(anchor="w", pady=(5, 0))

        self.connection_label = tk.Label(
            header,
            text="● DISCONNECTED",
            font=("Segoe UI", 10, "bold"),
            fg=RED,
            bg=BG
        )

        self.connection_label.pack(side="right", anchor="n")

    # =====================================================
    # OVERVIEW
    # =====================================================

    def build_overview(self):

        area = tk.Frame(
            self.main,
            bg=BG
        )

        area.grid(
            row=1,
            column=0,
            sticky="ew",
            pady=(0, 22)
        )

        area.grid_columnconfigure(
            (0, 1, 2),
            weight=1
        )

        self.overview_values = {}

        items = [
            ("CONNECTED LIGHTS", "0 / 3", ACCENT),
            ("ACTIVE LIGHTS", "0", BLUE),
            ("VOICE ASSISTANT", "READY", GREEN)
        ]

        for i, (title, value, color) in enumerate(items):

            card = tk.Frame(
                area,
                bg=PANEL,
                padx=18,
                pady=17
            )

            card.grid(
                row=0,
                column=i,
                padx=(0, 12),
                sticky="nsew"
            )

            tk.Label(
                card,
                text=title,
                font=("Segoe UI", 8, "bold"),
                fg=MUTED,
                bg=PANEL
            ).pack(anchor="w")

            label = tk.Label(
                card,
                text=value,
                font=("Segoe UI", 21, "bold"),
                fg=color,
                bg=PANEL
            )

            label.pack(anchor="w", pady=(8, 0))

            self.overview_values[title] = label

    # =====================================================
    # LIGHT CONTROL
    # =====================================================

    def build_lights(self):

        section = tk.Frame(
            self.main,
            bg=BG
        )

        section.grid(
            row=2,
            column=0,
            sticky="ew",
            pady=(0, 20)
        )

        tk.Label(
            section,
            text="LIGHT MANAGEMENT",
            font=("Segoe UI", 13, "bold"),
            fg=WHITE,
            bg=BG
        ).pack(anchor="w", pady=(0, 12))

        cards = tk.Frame(
            section,
            bg=BG
        )

        cards.pack(fill="x")

        cards.grid_columnconfigure(
            (0, 1, 2),
            weight=1
        )

        self.status_labels = {}
        self.indicators = {}

        for i, name in enumerate(COLORS):

            card = tk.Frame(
                cards,
                bg=CARD,
                padx=15,
                pady=15
            )

            card.grid(
                row=0,
                column=i,
                padx=(0, 12),
                sticky="nsew"
            )

            indicator = tk.Label(
                card,
                text="●",
                font=("Segoe UI", 34),
                fg="#34445B",
                bg=CARD
            )

            indicator.pack()

            self.indicators[name] = indicator

            tk.Label(
                card,
                text=f"{name} LIGHT",
                font=("Segoe UI", 11, "bold"),
                fg=WHITE,
                bg=CARD
            ).pack(pady=(5, 3))

            state = tk.Label(
                card,
                text="OFF",
                font=("Segoe UI", 10, "bold"),
                fg=MUTED,
                bg=CARD
            )

            state.pack()

            self.status_labels[name] = state

            buttons = tk.Frame(
                card,
                bg=CARD
            )

            buttons.pack(pady=(14, 2))

            tk.Button(
                buttons,
                text="ON",
                command=lambda n=name: self.manual_command(n + "_ON"),
                bg=ACCENT,
                fg=BG,
                activebackground="#00B88F",
                relief="flat",
                font=("Segoe UI", 9, "bold"),
                width=7,
                cursor="hand2"
            ).pack(side="left", padx=3)

            tk.Button(
                buttons,
                text="OFF",
                command=lambda n=name: self.manual_command(n + "_OFF"),
                bg="#34445B",
                fg=WHITE,
                activebackground="#435875",
                relief="flat",
                font=("Segoe UI", 9, "bold"),
                width=7,
                cursor="hand2"
            ).pack(side="left", padx=3)

        # All lights controls

        controls = tk.Frame(
            section,
            bg=BG
        )

        controls.pack(anchor="e", pady=(12, 0))

        tk.Button(
            controls,
            text="ALL LIGHTS ON",
            command=lambda: self.manual_command("ALL_ON"),
            bg="#087B61",
            fg=WHITE,
            relief="flat",
            font=("Segoe UI", 9, "bold"),
            padx=15,
            pady=9,
            cursor="hand2"
        ).pack(side="left", padx=5)

        tk.Button(
            controls,
            text="ALL LIGHTS OFF",
            command=lambda: self.manual_command("ALL_OFF"),
            bg="#34445B",
            fg=WHITE,
            relief="flat",
            font=("Segoe UI", 9, "bold"),
            padx=15,
            pady=9,
            cursor="hand2"
        ).pack(side="left", padx=5)

    # =====================================================
    # VOICE ASSISTANT
    # =====================================================

    def build_assistant(self):

        panel = tk.Frame(
            self.main,
            bg=PANEL,
            padx=20,
            pady=15
        )

        panel.grid(
            row=3,
            column=0,
            sticky="ew",
            pady=(0, 18)
        )

        left = tk.Frame(
            panel,
            bg=PANEL
        )

        left.pack(side="left", fill="both", expand=True)

        tk.Label(
            left,
            text="X  |  VOICE ASSISTANT",
            font=("Segoe UI", 12, "bold"),
            fg=ACCENT,
            bg=PANEL
        ).pack(anchor="w")

        tk.Label(
            left,
            text="Talk to X. Give commands and receive spoken feedback.",
            font=("Segoe UI", 9),
            fg=MUTED,
            bg=PANEL
        ).pack(anchor="w", pady=(5, 8))

        self.status_label = tk.Label(
            left,
            text="● X is ready and waiting.",
            font=("Segoe UI", 10, "bold"),
            fg=GREEN,
            bg=PANEL
        )

        self.status_label.pack(anchor="w")

        self.listen_button = tk.Button(
            panel,
            text="▶  START LISTENING",
            command=self.toggle_voice,
            bg=ACCENT,
            fg=BG,
            activebackground="#00B88F",
            relief="flat",
            font=("Segoe UI", 10, "bold"),
            padx=20,
            pady=13,
            cursor="hand2"
        )

        self.listen_button.pack(side="right", padx=(15, 0))

    # =====================================================
    # ACTIVITY LOG
    # =====================================================

    def build_activity(self):

        panel = tk.Frame(
            self.main,
            bg=PANEL,
            padx=15,
            pady=12
        )

        panel.grid(
            row=4,
            column=0,
            sticky="nsew"
        )

        panel.grid_rowconfigure(1, weight=1)
        panel.grid_columnconfigure(0, weight=1)

        tk.Label(
            panel,
            text="CONVERSATION & ACTIVITY",
            font=("Segoe UI", 11, "bold"),
            fg=WHITE,
            bg=PANEL
        ).grid(
            row=0,
            column=0,
            sticky="w",
            pady=(0, 10)
        )

        self.log_box = ScrolledText(
            panel,
            bg=BG,
            fg="#B7C9DF",
            insertbackground=WHITE,
            font=("Consolas", 9),
            relief="flat",
            borderwidth=0,
            state="disabled",
            wrap="word"
        )

        self.log_box.grid(
            row=1,
            column=0,
            sticky="nsew"
        )

        self.log("X SYSTEM INITIALIZED.")
        self.log("Waiting for Arduino connection...")

    # =====================================================
    # LOGGING
    # =====================================================

    def log(self, message):

        timestamp = time.strftime("%H:%M:%S")

        self.log_box.configure(state="normal")

        self.log_box.insert(
            "end",
            f"[{timestamp}] {message}\n"
        )

        self.log_box.see("end")
        self.log_box.configure(state="disabled")

    # =====================================================
    # LIGHT STATUS
    # =====================================================

    def set_light(self, name, state):

        self.states[name] = state

        self.status_labels[name].configure(
            text="ON" if state else "OFF",
            fg=COLORS[name] if state else MUTED
        )

        self.indicators[name].configure(
            fg=COLORS[name] if state else "#34445B"
        )

        active = sum(self.states.values())

        self.overview_values["ACTIVE LIGHTS"].configure(
            text=str(active)
        )

    def update_all_lights(self, state):

        for name in COLORS:
            self.set_light(name, state)

    # =====================================================
    # ARDUINO CONNECTION
    # =====================================================

    def connect_arduino(self):

        try:

            self.arduino = serial.Serial(
                SERIAL_PORT,
                BAUD_RATE,
                timeout=1,
                write_timeout=2
            )

            # Allow Arduino time to restart after serial connection.
            time.sleep(2)

            self.connection_label.configure(
                text="● CONNECTED",
                fg=GREEN
            )

            self.sidebar_connection.configure(
                text="● Connected",
                fg=GREEN
            )

            self.overview_values["CONNECTED LIGHTS"].configure(
                text="CONNECTED"
            )

            self.log(
                f"Arduino connected on {SERIAL_PORT}."
            )

            threading.Thread(
                target=self.serial_reader,
                daemon=True
            ).start()

        except (serial.SerialException, OSError) as exc:

            self.arduino = None

            self.connection_label.configure(
                text="● DISCONNECTED",
                fg=RED
            )

            self.sidebar_connection.configure(
                text="● Disconnected",
                fg=RED
            )

            self.log(f"Connection failed: {exc}")

    def serial_reader(self):

        while self.arduino and self.arduino.is_open:

            try:

                line = self.arduino.readline().decode(
                    "utf-8",
                    errors="replace"
                ).strip()

                if line:
                    self.events.put(("serial", line))

            except (serial.SerialException, OSError) as exc:

                self.events.put(
                    ("error", f"Serial connection lost: {exc}")
                )

                break

    def send_command(self, command):

        if not self.arduino or not self.arduino.is_open:

            self.events.put(
                ("error", "Arduino is not connected.")
            )

            return False

        try:

            with self.serial_lock:

                with self.pending_lock:
                    self.pending_commands[command] = time.monotonic()

                self.arduino.write(
                    (command + "\n").encode("utf-8")
                )

            self.events.put(
                ("log", f"Command sent: {command}")
            )

            return True

        except (serial.SerialException, OSError) as exc:

            with self.pending_lock:
                self.pending_commands.pop(command, None)

            self.events.put(
                ("error", f"Command failed: {exc}")
            )

            return False

    # =====================================================
    # COMMAND HANDLING
    # =====================================================

    def manual_command(self, command):

        self.send_command(command)

    def handle_voice_command(self, phrase):

        command = phrase.lower().strip()
        command = re.sub(r"[^a-z0-9 ]", " ", command)
        command = re.sub(r"\s+", " ", command).strip()

        self.events.put(("log", f"YOU: {phrase}"))

        # Check commands for all lights before individual lights.
        all_on_phrases = (
            "turn on all", "all lights on", "switch on all",
            "turn all lights on", "activate all lights",
            "turn on everything", "switch everything on"
        )

        all_off_phrases = (
            "turn off all", "all lights off", "switch off all",
            "turn all lights off", "deactivate all lights",
            "turn off everything", "switch everything off"
        )

        if any(item in command for item in all_on_phrases):
            self.send_command("ALL_ON")
            return

        if any(item in command for item in all_off_phrases):
            self.send_command("ALL_OFF")
            return

        # Detect a light name as a whole word.
        color = next(
            (name for name in COLORS if re.search(rf"\b{name.lower()}\b", command)),
            None
        )

        # Remember the selected light. If no color is spoken, use the
        # previously selected light for commands such as "turn it off".
        if color:
            self.last_selected_light = color
        else:
            color = self.last_selected_light

        is_on = (
            bool(re.search(r"\bon\b", command))
            or any(word in command for word in ("activate", "enable"))
        )

        is_off = (
            bool(re.search(r"\boff\b", command))
            or any(word in command for word in ("deactivate", "disable"))
        )

        if not color:
            self.speak(
                "Which light should I control? Please say red, green, or white."
            )
            return

        if is_on and not is_off:
            self.send_command(color + "_ON")
            return

        if is_off and not is_on:
            self.send_command(color + "_OFF")
            return

        self.speak(
            "I heard you, but I didn't understand whether to turn the light on or off."
        )

    # =====================================================
    # VOICE RECOGNITION
    # =====================================================

    def toggle_voice(self):

        if self.voice_running:

            self.voice_running = False

            self.listen_button.configure(
                text="▶  START LISTENING"
            )

            self.status_label.configure(
                text="● Listening stopped.",
                fg=MUTED
            )

            return

        self.voice_running = True

        self.listen_button.configure(
            text="■  STOP LISTENING"
        )

        self.status_label.configure(
            text="● Starting microphone...",
            fg=ACCENT
        )

        self.voice_thread = threading.Thread(
            target=self.listen_loop,
            daemon=True
        )

        self.voice_thread.start()

    def listen_loop(self):

        try:

            with sr.Microphone() as source:

                self.recognizer.adjust_for_ambient_noise(
                    source,
                    duration=0.8
                )

                self.events.put(
                    ("status", "● Listening... Speak to X.")
                )

                while self.voice_running:

                    try:

                        audio = self.recognizer.listen(
                            source,
                            timeout=1,
                            phrase_time_limit=5
                        )

                        self.events.put(
                            ("status", "● Understanding your command...")
                        )

                        phrase = self.recognizer.recognize_google(
                            audio,
                            language=SPEECH_LANGUAGE
                        )

                        self.handle_voice_command(phrase)

                        self.events.put(
                            ("status", "● Command received.")
                        )

                    except sr.WaitTimeoutError:
                        continue

                    except sr.UnknownValueError:

                        self.events.put(
                            ("status", "● I didn't catch that. Try again.")
                        )

                    except sr.RequestError as exc:

                        self.events.put(
                            ("error", f"Recognition service error: {exc}")
                        )

                        break

        except (OSError, AttributeError) as exc:

            self.events.put(
                ("error", f"Microphone error: {exc}")
            )

        finally:

            self.voice_running = False

            self.events.put(
                ("listening_stopped", None)
            )

    # =====================================================
    # TEXT TO SPEECH
    # =====================================================

    def speech_worker(self):

        try:

            engine = pyttsx3.init()

            engine.setProperty(
                "rate",
                SPEECH_RATE
            )

            engine.setProperty(
                "volume",
                SPEECH_VOLUME
            )

            while True:

                message = self.speech_queue.get()

                if message is None:
                    break

                try:

                    engine.say(message)
                    engine.runAndWait()

                except Exception as exc:

                    self.events.put(
                        ("log", f"Speech error: {exc}")
                    )

        except Exception as exc:

            self.events.put(
                ("log", f"Speech engine error: {exc}")
            )

    def speak(self, message):

        self.speech_queue.put(message)

        self.events.put(
            ("log", f"X: {message}")
        )

    # =====================================================
    # SUCCESS CONFIRMATIONS
    # =====================================================

    def handle_success(self, data):

        parts = data.split()

        if data == "OK ALL ON":

            self.update_all_lights(True)
            self.speak("I turned on all the lights.")
            return

        if data == "OK ALL OFF":

            self.update_all_lights(False)
            self.speak("I turned off all the lights.")
            return

        if len(parts) >= 3 and parts[0] == "OK":

            color = parts[1]
            state = parts[2]

            if color in COLORS and state in ("ON", "OFF"):

                self.last_selected_light = color

                self.set_light(
                    color,
                    state == "ON"
                )

                action = "turned on" if state == "ON" else "turned off"

                self.speak(
                    f"I {action} the {color.lower()} light."
                )

    def check_pending_timeouts(self):
        """Report commands that received no Arduino acknowledgement."""
        now = time.monotonic()
        expired = []

        with self.pending_lock:
            for command, sent_at in list(self.pending_commands.items()):
                if now - sent_at > 5:
                    expired.append(command)
                    del self.pending_commands[command]

        for command in expired:
            self.speak(
                f"I sent {command.replace('_', ' ').lower()}, "
                "but I did not receive confirmation from the Arduino."
            )

    # =====================================================
    # EVENT PROCESSOR
    # =====================================================

    def process_events(self):

        try:

            while True:

                event, data = self.events.get_nowait()

                if event == "serial":

                    self.log("ARDUINO: " + data)

                    # Only successful Arduino acknowledgements
                    # trigger spoken confirmations.

                    if data.startswith("OK "):

                        parts = data.split()

                        if len(parts) == 3 and parts[0] == "OK":
                            command = parts[1] + "_" + parts[2]

                        elif data in ("OK ALL ON", "OK ALL OFF"):
                            command = data.replace("OK ", "")

                        else:
                            command = None

                        if command:

                            with self.pending_lock:
                                pending = self.pending_commands.pop(
                                    command,
                                    None
                                )

                            if pending:
                                self.handle_success(data)

                elif event == "log":

                    self.log(data)

                elif event == "status":

                    self.status_label.configure(
                        text=data,
                        fg=ACCENT
                    )

                elif event == "speak":

                    self.speak(data)

                elif event == "error":

                    self.log(data)

                    self.status_label.configure(
                        text="● " + data,
                        fg=RED
                    )

                    self.speech_queue.put(data)

                elif event == "listening_stopped":

                    self.listen_button.configure(
                        text="▶  START LISTENING"
                    )

                    self.status_label.configure(
                        text="● X is ready.",
                        fg=GREEN
                    )

        except queue.Empty:
            pass

        self.check_pending_timeouts()

        self.root.after(
            100,
            self.process_events
        )

    # =====================================================
    # CLOSE APPLICATION
    # =====================================================

    def close(self):

        self.voice_running = False

        self.speech_queue.put(None)

        try:

            if self.arduino and self.arduino.is_open:
                self.arduino.close()

        except Exception:
            pass

        self.root.destroy()


# =========================================================
# START APPLICATION
# =========================================================

if __name__ == "__main__":

    root = tk.Tk()

    app = XSmartLight(root)

    root.mainloop()
