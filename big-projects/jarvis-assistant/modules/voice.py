"""Voice input (SpeechRecognition) and speech output (pyttsx3), both optional."""

class Speaker:
    def __init__(self, rate=175, volume=0.9, enabled=True):
        self.engine = None; self.enabled = enabled
        if enabled:
            try:
                import pyttsx3
                self.engine = pyttsx3.init()
                self.engine.setProperty("rate", rate)
                self.engine.setProperty("volume", volume)
            except Exception:
                self.engine = None
    def say(self, text):
        print(f"JARVIS: {text}")
        if self.engine:
            try:
                self.engine.say(text); self.engine.runAndWait()
            except Exception:
                pass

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
