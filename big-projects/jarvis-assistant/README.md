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
- ✋ **Hand-gesture virtual mouse** (MediaPipe Hands): point to move, pinch to click, hold pinch to drag, two fingers to scroll, open palm to pause, fist to stop. Gesture concept inspired by ZEHEN (priyanshusta/ZEHEN); code here is original.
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
| `python main.py --gestures` | Hand-gesture virtual mouse |
| `python main.py --gesture-test` | Synthetic gesture logic test, no camera needed |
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
- `start gesture control` / `stop gesture control`
- `help`, `exit`

## Hand-gesture control ✋
Start with `python main.py --gestures` or say/type `start gesture control`.
Needs `mediapipe`, `opencv-python`, `pyautogui` (all in requirements.txt).
Gesture concept inspired by ZEHEN (priyanshusta/ZEHEN); this code is original.

| Gesture | Action |
|---|---|
| ☝️ Point (index finger up) | Move cursor |
| 🤏 Pinch (thumb + index touch, quick) | Click |
| 🤏 Pinch and hold, then move | Drag |
| ✌️ Two fingers (index + middle up), move hand up/down | Scroll |
| ✋ Open palm | Pause (cursor frozen) |
| ✊ Fist (hold ~0.5 s) | Stop gesture control |

**Camera positioning tips**
- Sit 40-70 cm from the camera, hand fully inside the frame, good light on your hand.
- Plain background behind your hand works best; avoid strong backlight/windows behind you.
- Move slowly at first. Tune `gestures` in `config.json`: `sensitivity` (cursor travel),
  `pinch_threshold` (lower = pinch must be tighter), `smoothing` (lower = smoother, more lag),
  `margin` (unused frame edge), `scroll_speed`.

**Safety**
- pyautogui failsafe is ON: slam the cursor into any screen corner to abort instantly.
- Show a fist or press Q in the camera window to stop normally.
- Practice first on the desktop, not on important files — pinch = real click.
- Camera runs locally only; no video is uploaded or saved in gesture mode.

## Settings
Edit `config.json`: your name, wake word, voice speed/volume, camera index,
motion sensitivity, snapshot folder, and `gestures` (sensitivity, pinch threshold, smoothing).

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
| Gesture control says MediaPipe too new / no attribute solutions | Newer MediaPipe removed the hand API JARVIS uses. Run: `py -3.12 -m pip install "mediapipe==0.10.21" "numpy==1.26.4" "opencv-python==4.9.0.80" pyautogui` then `py -3.12 main.py --gestures`. Python 3.12 required for the pinned wheel. |
| Cursor too jumpy / too slow | Edit `gestures` in config.json: lower `smoothing` = smoother; raise/lower `sensitivity` for travel speed. |
| Pinch clicks by accident | Lower `pinch_threshold` in config.json (e.g. 0.35 -> 0.28). |

## Tests
```
python -m unittest discover tests -v
```
