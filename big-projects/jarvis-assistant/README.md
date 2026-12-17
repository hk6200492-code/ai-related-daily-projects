<div align="center">

# 🤖 JARVIS — Motion-Detecting Voice Assistant

### Voice commands · spoken replies · webcam motion detection · hand-gesture virtual mouse

![Python](https://img.shields.io/badge/Python-3.11%2B-3776AB?style=for-the-badge&logo=python&logoColor=white)
![OpenCV](https://img.shields.io/badge/OpenCV-Motion_Detection-5C3EE8?style=for-the-badge&logo=opencv&logoColor=white)
![MediaPipe](https://img.shields.io/badge/MediaPipe-Gesture_Mouse-FF6F00?style=for-the-badge)
![Tests](https://img.shields.io/badge/Tests-36%2F36_Pass-success?style=for-the-badge)
![Privacy](https://img.shields.io/badge/Privacy-Local_First-blue?style=for-the-badge)

**Built by [Harish Kumar P](https://github.com/hk6200492-code)** · Final-year CSE (Big Data Analytics),
SRM Institute of Science and Technology, Tiruchirappalli · Aspiring Data Analyst

[![Portfolio](https://img.shields.io/badge/Portfolio-Live_Site-D97706?style=flat-square&logo=googlechrome&logoColor=white)](https://hk6200492-code.github.io/harish9876-portfolio/)
[![LinkedIn](https://img.shields.io/badge/LinkedIn-Connect-0A66C2?style=flat-square&logo=linkedin&logoColor=white)](https://www.linkedin.com/in/harishkumar-bda/)
[![Email](https://img.shields.io/badge/Email-hk6200492%40gmail.com-EA4335?style=flat-square&logo=gmail&logoColor=white)](mailto:hk6200492@gmail.com)

</div>

---

## 🎯 What It Is

A personal JARVIS-style assistant that runs on your own Windows laptop: talk to it,
it talks back; it watches for motion through your webcam and saves snapshots;
and you can drive your mouse with hand gestures in the air.

> **Privacy first:** camera and microphone run **locally on your laptop only**.
> Snapshots and notes stay in the `data/` folder on your machine — nothing is
> uploaded. (Speech recognition uses Google's free speech service to convert
> voice to text, like most beginner assistants; text mode sends nothing.)

## ✨ Features

- 🎙️ Voice commands with wake word **"jarvis"** (falls back to typing if no mic)
- 🔊 Spoken replies (pyttsx3, works offline)
- 📷 Webcam **motion detection** (OpenCV background subtraction), green boxes on
  moving areas, voice/text alert, snapshot saved to `data/snapshots/`
- ✋ **Hand-gesture virtual mouse** (MediaPipe Hands): point to move, pinch to click,
  hold pinch to drag, two fingers to scroll, open palm to pause, fist to stop
  *(gesture concept inspired by ZEHEN; all code here is original)*
- 🕐 Time/date, jokes, help · 🌐 open Google/YouTube/GitHub/LinkedIn/Gmail and
  Notepad/Calculator/Paint/Explorer · 🔍 web & weather search
- 💻 System info: CPU, RAM, battery (psutil)
- 📝 Notes and reminders saved locally in `data/notes.json` · 📸 screenshots (pyautogui)
- 🧩 **Graceful fallback:** text mode works with **Python only**, no installs needed

## 🏗 Architecture

```mermaid
flowchart LR
    A[Microphone<br/>wake word: jarvis] --> B[modules/voice.py<br/>speech-to-text + TTS]
    C[Keyboard<br/>text mode fallback] --> D[modules/commands.py<br/>intent routing]
    B --> D
    D --> E[Actions: open apps/sites<br/>search · notes · reminders<br/>system info · screenshot]
    F[Webcam] --> G[modules/motion.py<br/>OpenCV background subtraction]
    F --> H[modules/gestures.py<br/>MediaPipe hand landmarks]
    G --> I[Alert + snapshot<br/>data/snapshots/]
    H --> J[pyautogui<br/>move · click · drag · scroll]
    D --> K[(data/notes.json<br/>local only)]
```

## 🛠 Tech Stack

| Layer | Choice | Why |
|---|---|---|
| Language | Python 3.11+ (3.12 for gesture stack) | Rapid, cross-module glue |
| Voice in | SpeechRecognition + PyAudio | Wake-word commands |
| Voice out | pyttsx3 | Offline text-to-speech |
| Vision | OpenCV 4.9.0.80 | Motion detection via background subtraction |
| Gestures | MediaPipe 0.10.21 (pinned) + NumPy 1.26.4 | Hand landmarks; pinned because newer MediaPipe removed `mp.solutions.hands` |
| Automation | pyautogui (failsafe ON) | Cursor control + screenshots |
| System | psutil | CPU / RAM / battery |
| Tests | `unittest` — **36/36 pass** | Command, gesture-logic and module behaviour |

## 📊 Verified Results

| Check | Result |
|---|---|
| Unit tests | **36 / 36 pass** |
| Voice commands + spoken replies | ✅ Verified working on the author's laptop (Python 3.12) |
| Motion detection + snapshots | ✅ Verified working |
| Clean shutdown ("Jarvis stop") | ✅ Verified |
| Text mode with zero installs | ✅ Python standard library only |

## ▶️ Install on Windows (step by step)

1. Install Python 3.11+ from https://www.python.org/downloads/
   — on the first installer screen, tick **"Add python.exe to PATH"**, then Install.
2. Unzip `jarvis-assistant.zip` to a folder, e.g. `C:\Users\<you>\jarvis-assistant`.
3. Open that folder, click the address bar, type `cmd`, press Enter.
4. Install packages:
   ```bash
   pip install -r requirements.txt
   ```
   (If PyAudio fails, see Troubleshooting — text mode still works.)
5. Run JARVIS:
   ```bash
   python main.py
   ```
6. Allow microphone and camera when Windows asks:
   Settings → Privacy & security → Microphone / Camera → allow desktop apps.

## 🎛 Run Modes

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

## 🗣 Commands (say or type)

- `jarvis what is the time` / `date`
- `open youtube` / `open github` / `open notepad` / `open calculator`
- `search python tutorial` · `weather` · `joke` · `screenshot`
- `system info`
- `note buy notebook` → `show notes`
- `remind submit assignment tomorrow` → `show reminders`
- `start motion detection` · `start gesture control` / `stop gesture control`
- `help`, `exit`

## ✋ Hand-Gesture Control

Start with `python main.py --gestures` or say/type `start gesture control`.
Needs `mediapipe`, `opencv-python`, `pyautogui` (all in requirements.txt).

| Gesture | Action |
|---|---|
| ☝️ Point (index finger up) | Move cursor |
| 🤏 Pinch (thumb + index, quick) | Click |
| 🤏 Pinch and hold, then move | Drag |
| ✌️ Two fingers, move hand up/down | Scroll |
| ✋ Open palm | Pause (cursor frozen) |
| ✊ Fist (hold ~0.5 s) | Stop gesture control |

**Camera tips:** sit 40–70 cm away, hand fully in frame, good light, plain
background. Tune `gestures` in `config.json`: `sensitivity`, `pinch_threshold`,
`smoothing`, `margin`, `scroll_speed`.

**Safety:** pyautogui failsafe is ON — slam the cursor into any screen corner to
abort instantly. Fist or Q stops normally. Practice on the desktop first —
pinch = real click. No video is uploaded or saved in gesture mode.

## ⚙️ Settings

Edit `config.json`: your name, wake word, voice speed/volume, camera index,
motion sensitivity, snapshot folder, and `gestures` tuning.

## 📁 Project Structure

```text
jarvis-assistant/
├── main.py              # entry point + run modes
├── config.json          # name, wake word, voice, camera, gesture tuning
├── modules/
│   ├── voice.py         # speech recognition + spoken replies
│   ├── commands.py      # intent routing for every command
│   ├── motion.py        # OpenCV motion detection + snapshots
│   ├── gestures.py      # MediaPipe hand-gesture mouse
│   └── notes.py         # local notes & reminders
├── tests/
│   └── test_jarvis.py   # 36 unit tests
├── data/                # notes.json, snapshots/ (local only)
├── requirements.txt     # pinned, mutually compatible versions
└── README.md
```

## 🧪 Tests

```bash
python -m unittest discover tests -v
```

## 🛠 Troubleshooting

| Problem | Fix |
|---|---|
| `python is not recognized` | Reinstall Python, tick "Add python.exe to PATH". Or use `py main.py`. |
| PyAudio install error | `pip install pipwin` then `pipwin install pyaudio`. Or skip it — use `python main.py --text`. |
| "Camera not found" | Close Zoom/Teams/camera app. Check Settings → Privacy → Camera. Try `"camera_index": 1` in config.json. |
| Mic not hearing | Check Settings → Privacy → Microphone. Speak after "Listening...". |
| No voice output | `pip install pyttsx3`. Check speakers/volume. Or use `--no-voice-out`. |
| Motion alerts too often | Increase `"min_area"` or `"cooldown_seconds"` in config.json. |
| ModuleNotFoundError | Run `pip install -r requirements.txt` again inside the folder. |
| Gesture: MediaPipe too new / no `solutions` | Newer MediaPipe removed the hand API JARVIS uses. Run: `py -3.12 -m pip install "mediapipe==0.10.21" "numpy==1.26.4" "opencv-python==4.9.0.80" pyautogui` then `py -3.12 main.py --gestures`. Python 3.12 required for the pinned wheel. |
| Cursor too jumpy / slow | Edit `gestures` in config.json: lower `smoothing` = smoother; adjust `sensitivity`. |
| Pinch clicks by accident | Lower `pinch_threshold` in config.json (e.g. 0.35 → 0.28). |

## 💡 Learnings

- **Dependency pinning is engineering**: MediaPipe removing `mp.solutions.hands`
  broke gestures overnight; pinning mediapipe + numpy + opencv as a compatible
  trio (with the reason documented in requirements.txt) fixed it permanently.
- **Graceful degradation wins users**: text mode with zero installs means the
  assistant never fully fails.
- Real-time vision needs smoothing and thresholds tuned for humans, not demos.

## 🎯 Interview Talking Points

- Modular design: voice / commands / motion / gestures / notes as separate,
  independently testable modules (36 tests).
- Debugging a breaking upstream API change and pinning a compatible stack.
- Privacy-by-design: local processing, local storage, explicit disclosure of the
  one cloud call (speech-to-text).

## 🔭 Future Scope

- Local Whisper speech recognition (fully offline voice)
- Face-recognition greeting · smart-home control
- LLM-backed conversational commands via Ollama

---

<div align="center">

[← All Projects](../../) · [Portfolio](https://hk6200492-code.github.io/harish9876-portfolio/) · [LinkedIn](https://www.linkedin.com/in/harishkumar-bda/) · [Email](mailto:hk6200492@gmail.com)

*Built by Harish Kumar P — final-year CSE (Big Data Analytics), SRM Trichy · Aspiring Data Analyst*

</div>
