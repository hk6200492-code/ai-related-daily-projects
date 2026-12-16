"""Voice input (SpeechRecognition) and speech output (pyttsx3), both optional.

Speech output notes (Windows): pyttsx3 drives SAPI5. A single long-lived
engine whose ``runAndWait()`` loop is reused for every reply is a known
failure mode on Windows -- the first utterance may work (or none at all)
and later replies silently produce no audio. To avoid that, ``Speaker``
creates a fresh engine for every utterance, and if pyttsx3 fails for any
reason it falls back to the built-in Windows PowerShell
``System.Speech`` synthesizer. Failures are reported once, never swallowed
silently, and never crash the main loop.
"""

import subprocess
import sys


def _powershell_speech_command(text, rate=175, volume=0.9):
    """Build the PowerShell fallback command (list form, no shell).

    The text is embedded in a single-quoted PowerShell string, so single
    quotes are escaped by doubling them (PowerShell's rule). Newlines are
    flattened so a reply can never break out of the quoted string.
    """
    safe = str(text).replace("\r", " ").replace("\n", " ").replace("'", "''")
    ps_rate = max(-10, min(10, round((rate - 175) / 25)))
    ps_volume = max(0, min(100, round(volume * 100)))
    script = (
        "Add-Type -AssemblyName System.Speech; "
        "$s = New-Object System.Speech.Synthesis.SpeechSynthesizer; "
        f"$s.Rate = {ps_rate}; $s.Volume = {ps_volume}; "
        f"$s.Speak('{safe}')"
    )
    return ["powershell", "-NoProfile", "-Command", script]


def _default_engine_factory():
    import pyttsx3
    return pyttsx3.init()


class Speaker:
    """Prints every reply and, when enabled, also speaks it aloud.

    ``engine_factory`` / ``runner`` / ``platform`` are injectable for tests.
    ``say()`` returns True when speech actually played, False otherwise.
    """

    def __init__(self, rate=175, volume=0.9, enabled=True,
                 engine_factory=None, runner=None, platform=None):
        self.rate = rate
        self.volume = volume
        self.enabled = enabled
        self._engine_factory = engine_factory or _default_engine_factory
        self._runner = runner or subprocess.run
        self._platform = platform if platform is not None else sys.platform
        self._warned = False
        # Kept for backward compatibility with older code that read it.
        self.engine = None

    # -- internals -----------------------------------------------------
    def _warn_once(self, message):
        if not self._warned:
            self._warned = True
            print(f"JARVIS (voice warning): {message}")

    def _speak_pyttsx3(self, text):
        """Speak via a fresh pyttsx3 engine (per utterance, SAPI5-safe)."""
        engine = self._engine_factory()
        try:
            engine.setProperty("rate", self.rate)
            engine.setProperty("volume", self.volume)
            self._select_voice(engine)
            engine.say(text)
            engine.runAndWait()
        finally:
            try:
                engine.stop()
            except Exception:
                pass

    @staticmethod
    def _select_voice(engine):
        """Prefer an English voice when the platform offers a choice."""
        try:
            voices = engine.getProperty("voices") or []
            for voice in voices:
                name = (getattr(voice, "name", "") or "").lower()
                langs = " ".join(
                    str(x) for x in (getattr(voice, "languages", None) or [])
                ).lower()
                if "english" in name or "en" in langs:
                    engine.setProperty("voice", voice.id)
                    return
        except Exception:
            pass  # voice selection is best-effort only

    def _speak_powershell(self, text):
        """Fallback speaker using built-in Windows System.Speech."""
        if not self._platform.startswith("win"):
            raise RuntimeError("PowerShell speech fallback is Windows-only")
        cmd = _powershell_speech_command(text, self.rate, self.volume)
        # Generous timeout: roughly 2s per 10 words plus startup.
        timeout = 15 + len(str(text).split()) // 5
        result = self._runner(cmd, timeout=timeout,
                              stdout=subprocess.DEVNULL,
                              stderr=subprocess.DEVNULL)
        if getattr(result, "returncode", 0):
            raise RuntimeError(
                f"PowerShell speech exited with code {result.returncode}")

    # -- public API ----------------------------------------------------
    def say(self, text):
        print(f"JARVIS: {text}")
        if not self.enabled:
            return False
        try:
            self._speak_pyttsx3(text)
            return True
        except Exception as pyttsx_error:
            try:
                self._speak_powershell(text)
                self._warn_once(
                    "pyttsx3 voice failed "
                    f"({pyttsx_error}); using Windows built-in voice instead.")
                return True
            except Exception as fallback_error:
                self._warn_once(
                    "spoken voice is not working "
                    f"(pyttsx3: {pyttsx_error}; fallback: {fallback_error}). "
                    "Replies will show as text. Check speaker volume, then "
                    "run: py -3.12 main.py --voice-test")
                return False

    def voice_test(self, phrase="Hello Harish, Jarvis online"):
        """Speak a test phrase; returns True if audio played."""
        print("JARVIS: running voice test...")
        ok = self.say(phrase)
        print("JARVIS: voice test " +
              ("PASSED - you should have heard the voice." if ok else
               "FAILED - no voice played. Check speaker volume and the "
               "warning above."))
        return ok


class Listener:
    """Returns (text, error). Falls back to text input handled by caller."""
    def __init__(self):
        self.recognizer = None; self.error = None
        try:
            import speech_recognition as sr
            self.sr = sr; self.recognizer = sr.Recognizer()
        except ImportError:
            self.error = ("SpeechRecognition/PyAudio not installed. "
                          "Install with: pip install SpeechRecognition PyAudio. Using text mode.")
    def listen_once(self, timeout=5):
        if not self.recognizer:
            return None, self.error
        try:
            with self.sr.Microphone() as source:
                print("Listening... speak now.")
                self.recognizer.adjust_for_ambient_noise(source, duration=0.5)
                audio = self.recognizer.listen(source, timeout=timeout)
            return self.recognizer.recognize_google(audio), None
        except Exception as e:
            return None, f"Could not hear clearly ({e}). Please type instead."
