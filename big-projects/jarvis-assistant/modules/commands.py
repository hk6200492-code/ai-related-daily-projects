"""Command parsing and execution. Stdlib-first, optional deps lazy."""
import os, platform, random, re, subprocess, sys, webbrowser
from datetime import datetime
from modules.notes import NotesStore

JOKES = [
    "Why do programmers prefer dark mode? Because light attracts bugs.",
    "I told my computer I needed a break. Now it will not stop sending KitKat ads.",
    "Why did the data analyst break up with the spreadsheet? Too many cells, not enough chemistry.",
    "There are only 10 types of people: those who understand binary and those who do not.",
]
SITES = {"google": "https://www.google.com", "youtube": "https://www.youtube.com",
         "github": "https://github.com", "linkedin": "https://www.linkedin.com",
         "gmail": "https://mail.google.com"}
APPS = {"notepad": "notepad.exe", "calculator": "calc.exe", "paint": "mspaint.exe",
        "explorer": "explorer.exe", "cmd": "cmd.exe"}

HELP = """Commands you can say or type:
- time / date
- open google / youtube / github / linkedin / gmail
- open notepad / calculator / paint / explorer
- search <anything>   (example: search python tutorial)
- system info         (CPU, RAM, battery)
- note <text>         (example: note buy notebook)
- show notes
- remind <text>       (example: remind submit assignment)
- show reminders
- joke
- weather             (needs API key, placeholder for now)
- screenshot
- start motion detection
- start gesture control   (hand gestures control mouse)
- stop gesture control
- help
- exit / quit / bye"""

class CommandHandler:
    def __init__(self, config=None, open_browser=True):
        self.config = config or {}
        self.user = self.config.get("user_name", "Harish")
        self.notes = NotesStore(self.config.get("notes_file", "data/notes.json"))
        self.open_browser = open_browser
        self.should_exit = False
        self.start_motion = False
        self.start_gestures = False

    def handle(self, raw):
        text = (raw or "").strip().lower()
        text = re.sub(r"^jarvis[\s,]+", "", text)
        if not text:
            return "Please say or type a command. Type help to see commands."
        if text in ("exit", "quit", "bye", "goodbye", "stop"):
            self.should_exit = True
            return f"Goodbye {self.user}. JARVIS shutting down."
        if text in ("help", "commands", "what can you do"):
            return HELP
        if "gesture" in text and ("stop" in text or "off" in text or "end" in text):
            return "Gesture control stops with a fist, Q in the camera window, or moving cursor to a screen corner."
        if "gesture" in text and ("start" in text or "control" in text or "mouse" in text or "hand" in text):
            self.start_gestures = True
            return ("Starting gesture control. Point to move, pinch to click, hold pinch to drag, "
                    "two fingers to scroll, open palm to pause, fist to stop.")
        if "motion" in text and ("start" in text or "detect" in text or "camera" in text):
            self.start_motion = True
            return "Starting motion detection. Camera window will open; press Q to stop."
        if text in ("time", "what is the time", "current time") or text.endswith(" time"):
            return f"The time is {datetime.now():%I:%M %p}."
        if "date" in text or "day today" in text:
            return f"Today is {datetime.now():%A, %d %B %Y}."
        if text.startswith("search "):
            q = text[7:].strip()
            url = "https://www.google.com/search?q=" + q.replace(" ", "+")
            if self.open_browser: webbrowser.open(url)
            return f"Searching Google for: {q}"
        if text.startswith("open "):
            target = text[5:].strip()
            if target in SITES:
                if self.open_browser: webbrowser.open(SITES[target])
                return f"Opening {target}."
            if target in APPS:
                if platform.system() == "Windows":
                    try: subprocess.Popen(APPS[target])
                    except Exception as e: return f"Could not open {target}: {e}"
                    return f"Opening {target}."
                return f"{target} launch is supported on Windows. You are on {platform.system()}."
            if "." in target:
                url = target if target.startswith("http") else "https://" + target
                if self.open_browser: webbrowser.open(url)
                return f"Opening {url}."
            return f"I do not know how to open '{target}'. Try: open google, open youtube, open notepad."
        if "system" in text or text in ("cpu", "ram", "battery"):
            return self.system_info()
        if text.startswith("note "):
            return self.notes.add_note(raw.strip()[5:].strip() or text[5:])
        if text in ("show notes", "list notes", "my notes"):
            return self.notes.list_notes()
        if text.startswith("remind "):
            return self.notes.add_reminder(raw.strip()[7:].strip() or text[7:])
        if text in ("show reminders", "list reminders", "my reminders"):
            return self.notes.list_reminders()
        if "joke" in text:
            return random.choice(JOKES)
        if "weather" in text:
            if self.open_browser: webbrowser.open("https://www.google.com/search?q=weather+today")
            return ("Weather needs an API key for direct answers, so I opened Google weather search. "
                    "Add WEATHER_API_KEY in .env later for built-in weather.")
        if "screenshot" in text:
            return self.screenshot()
        if text in ("hello", "hi", "hey"):
            return f"Hello {self.user}. How can I help you?"
        if "your name" in text:
            return "I am JARVIS, your personal assistant."
        return f"I did not understand '{raw}'. Type help to see what I can do."

    def system_info(self):
        lines = [f"System: {platform.system()} {platform.release()}",
                 f"Machine: {platform.machine()}",
                 f"Python: {sys.version.split()[0]}"]
        try:
            import psutil
            lines.append(f"CPU usage: {psutil.cpu_percent(interval=0.5)}%")
            vm = psutil.virtual_memory()
            lines.append(f"RAM: {vm.percent}% used ({vm.used/1e9:.1f} GB / {vm.total/1e9:.1f} GB)")
            batt = psutil.sensors_battery()
            if batt: lines.append(f"Battery: {batt.percent:.0f}% {'(charging)' if batt.power_plugged else ''}")
            else: lines.append("Battery: not available on this device.")
        except ImportError:
            lines.append("Install psutil for CPU/RAM/battery: pip install psutil")
        return "\n".join(lines)

    def screenshot(self):
        try:
            import pyautogui
            os.makedirs("data/snapshots", exist_ok=True)
            path = f"data/snapshots/screenshot_{datetime.now():%Y%m%d_%H%M%S}.png"
            pyautogui.screenshot(path)
            return f"Screenshot saved: {path}"
        except ImportError:
            return "Screenshot needs pyautogui. Install with: pip install pyautogui"
        except Exception as e:
            return f"Screenshot failed: {e}"
