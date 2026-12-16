#!/usr/bin/env python3
"""JARVIS - motion-detecting voice assistant for Harish.

Modes:
  python main.py              voice if available, else text
  python main.py --text       text commands only (stdlib only)
  python main.py --demo       scripted demo, no mic/camera needed
  python main.py --motion     start motion detection directly
  python main.py --motion-test  check camera/OpenCV, run 10 seconds
  python main.py --gestures     hand-gesture virtual mouse
  python main.py --gesture-test synthetic gesture logic test, no camera
  python main.py --voice-test   speak a test phrase, check spoken voice
"""
import argparse, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
os.chdir(os.path.dirname(os.path.abspath(__file__)))

from modules.commands import CommandHandler
from modules.gestures import GestureController, run_gesture_test
from modules.motion import MotionDetector
from modules.voice import Listener, Speaker

def load_config():
    try:
        with open("config.json", encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return {"user_name": "Harish", "wake_word": "jarvis", "voice_out": True}

def greet(speaker, config):
    from datetime import datetime
    h = datetime.now().hour
    part = "morning" if h < 12 else "afternoon" if h < 17 else "evening"
    speaker.say(f"Good {part} {config.get('user_name','Harish')}. JARVIS is online. Type help to see commands.")

def maybe_run_gestures(handler, config, speaker):
    if getattr(handler, "start_gestures", False):
        handler.start_gestures = False
        speaker.say(GestureController(config, on_event=speaker.say).run())

def run_text(config, speaker, lines=None):
    handler = CommandHandler(config, open_browser=lines is None)
    source = iter(lines) if lines is not None else None
    while not handler.should_exit:
        try:
            raw = next(source) if source else input("You: ")
        except (StopIteration, EOFError, KeyboardInterrupt):
            break
        print(f"You: {raw}")
        reply = handler.handle(raw)
        speaker.say(reply)
        if handler.start_motion:
            handler.start_motion = False
            speaker.say(MotionDetector(config, on_motion=speaker.say).run())
        maybe_run_gestures(handler, config, speaker)
    return 0

def run_voice(config, speaker):
    listener = Listener()
    if listener.error:
        speaker.say(listener.error)
        return run_text(config, speaker)
    handler = CommandHandler(config)
    wake = config.get("wake_word", "jarvis")
    speaker.say(f"Say '{wake}' followed by a command, or type a command. Press Ctrl+C to stop.")
    while not handler.should_exit:
        text, err = listener.listen_once()
        if err:
            speaker.say(err)
            try: text = input("You (type): ")
            except (EOFError, KeyboardInterrupt): break
        if not text:
            continue
        print(f"You: {text}")
        if wake not in text.lower() and len(text.split()) <= 2:
            speaker.say(f"I am listening for the wake word {wake}.")
            continue
        reply = handler.handle(text)
        speaker.say(reply)
        if handler.start_motion:
            handler.start_motion = False
            speaker.say(MotionDetector(config, on_motion=speaker.say).run())
        maybe_run_gestures(handler, config, speaker)
    return 0

def main():
    p = argparse.ArgumentParser(description="JARVIS assistant")
    p.add_argument("--text", action="store_true", help="text mode only")
    p.add_argument("--demo", action="store_true", help="scripted demo")
    p.add_argument("--motion", action="store_true", help="motion detection only")
    p.add_argument("--motion-test", action="store_true", help="10-second camera test")
    p.add_argument("--gestures", action="store_true", help="hand-gesture virtual mouse")
    p.add_argument("--gesture-test", action="store_true", help="synthetic gesture test, no camera")
    p.add_argument("--no-voice-out", action="store_true", help="disable text-to-speech")
    p.add_argument("--voice-test", action="store_true",
                   help="speak a test phrase and report whether voice played")
    args = p.parse_args()
    config = load_config()
    # Spoken replies are ON by default (config "voice_out": true).
    # --no-voice-out or "voice_out": false turns them off; --demo stays quiet.
    voice_out = bool(config.get("voice_out", True)) and not args.no_voice_out
    speaker = Speaker(config.get("voice_rate", 175), config.get("voice_volume", 0.9),
                      enabled=voice_out and not args.demo)
    if args.voice_test:
        # A voice test always attempts speech unless explicitly disabled
        # with --no-voice-out, even if config voice_out is false.
        test_speaker = Speaker(config.get("voice_rate", 175),
                               config.get("voice_volume", 0.9),
                               enabled=not args.no_voice_out)
        if args.no_voice_out:
            print("JARVIS: voice test skipped (--no-voice-out given).")
            return 0
        return 0 if test_speaker.voice_test() else 1
    greet(speaker, config)
    if args.gesture_test:
        print(run_gesture_test()); return 0
    if args.gestures:
        speaker.say(GestureController(config, on_event=speaker.say).run()); return 0
    if args.motion or args.motion_test:
        result = MotionDetector(config, on_motion=speaker.say).run(
            max_seconds=10 if args.motion_test else None)
        speaker.say(result); return 0
    if args.demo:
        return run_text(config, speaker, lines=[
            "hello", "time", "date", "note finish JARVIS setup",
            "show notes", "remind submit assignment tomorrow",
            "show reminders", "system info", "joke", "help", "exit"])
    if args.text:
        return run_text(config, speaker)
    return run_voice(config, speaker)

if __name__ == "__main__":
    raise SystemExit(main())
