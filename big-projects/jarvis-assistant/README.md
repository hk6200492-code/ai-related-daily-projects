# JARVIS — Motion-Detecting Voice Assistant

A personal JARVIS-style assistant for Harish that runs on your own Windows laptop:
voice commands, spoken replies, webcam motion detection with snapshots, notes,
reminders, system info, web search, and more.

**Privacy:** camera and microphone run **locally on your laptop only**. Snapshots
and notes are saved in the `data/` folder on your machine. Nothing is uploaded.
(Speech recognition uses Google's free speech service to convert voice to text,
like most beginner assistants; text mode sends nothing.)

## Features
- 🎙️ Voice commands with wake word **"jarvis"** (falls back to typing if no mic)
- 🔊 Spoken replies (pyttsx3, works offline)
- 📷 Webcam motion detection (OpenCV background subtraction), green boxes on
  moving areas, voice/text alert, snapshot saved to `data/snapshots/`
- 🕐 Time and date, jokes, help
- 🌐 Open Google/YouTube/GitHub/LinkedIn/Gmail, open Notepad/Calculator/Paint/Explorer
- 🔍 Web search, weather search
- 💻 System info: CPU, RAM, battery (psutil)
- 📝 Notes and reminders saved locally in `data/notes.json`
- 📸 Screenshot (pyautogui)
- 🧩 Graceful fallback: text mode works with **Python only**, no installs needed

## Install on Windows (step by step)
1. Install Python 3.11+ from https://www.python.org/downloads/
   - On the first installer screen, tick **"Add python.exe to PATH"**, then Install.
2. Unzip `jarvis-assistant.zip` to a folder, e.g. `C:\Users\<you>\jarvis-assistant`.
3. Open that folder. Click the address bar, type `cmd`, press Enter.
4. Install packages:
   ```
   pip install -r requirements.txt
   ```
   (If PyAudio fails, see Troubleshooting — text mode still works.)
5. Run JARVIS:
   ```
   python main.py
   ```
6. Allow microphone and camera when Windows asks:
   - Settings → Privacy & security → Microphone → allow desktop apps
   - Settings → Privacy & security → Camera → allow desktop apps

## Run modes
| Command | What it does |
|---|---|
| `python main.py` | Voice mode (wake word "jarvis"), typing fallback |
| `python main.py --text` | Text commands only, no mic/camera needed |
| `python main.py --demo` | Automatic demo of commands |
| `python main.py --motion` | Motion detection only (press Q to stop) |
| `python main.py --motion-test` | 10-second camera test |
| `python main.py --no-voice-out` | No spoken replies, text only |

## Commands (say or type)
- `jarvis what is the time` / `date`
- `open youtube` / `open github` / `open notepad` / `open calculator`
- `search python tutorial`
- `system info`
- `note buy notebook` → `show notes`
- `remind submit assignment tomorrow` → `show reminders`
- `joke`, `weather`, `screenshot`
- `start motion detection`
- `help`, `exit`

## Settings
Edit `config.json`: your name, wake word, voice speed/volume, camera index,
motion sensitivity, snapshot folder.

## Troubleshooting
| Problem | Fix |
|---|---|
| `python is not recognized` | Reinstall Python, tick "Add python.exe to PATH". Or use `py main.py`. |
| PyAudio install error | `pip install pipwin` then `pipwin install pyaudio`. Or skip it — use `python main.py --text`. |
| "Camera not found" | Close Zoom/Teams/camera app. Check Settings → Privacy → Camera. Try `"camera_index": 1` in config.json. |
| Mic not hearing | Check Settings → Privacy → Microphone. Speak after "Listening...". Check default mic in Sound settings. |
| No voice output | `pip install pyttsx3`. Check speakers/volume. Or use `--no-voice-out`. |
| Motion alerts too often | Increase `"min_area"` or `"cooldown_seconds"` in config.json. |
| ModuleNotFoundError | Run `pip install -r requirements.txt` again inside the folder. |

## Tests
```
python -m unittest discover tests -v
```
