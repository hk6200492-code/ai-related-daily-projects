"""Local notes and reminders stored in JSON."""
import json, os
from datetime import datetime

class NotesStore:
    def __init__(self, path="data/notes.json"):
        self.path = path
    def _load(self):
        if not os.path.exists(self.path):
            return {"notes": [], "reminders": []}
        try:
            with open(self.path, encoding="utf-8") as f:
                d = json.load(f)
            d.setdefault("notes", []); d.setdefault("reminders", [])
            return d
        except Exception:
            return {"notes": [], "reminders": []}
    def _save(self, data):
        os.makedirs(os.path.dirname(self.path) or ".", exist_ok=True)
        with open(self.path, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2)
    def add_note(self, text):
        d = self._load()
        d["notes"].append({"text": text, "time": datetime.now().isoformat(timespec="seconds")})
        self._save(d); return f"Note saved: {text}"
    def list_notes(self):
        notes = self._load()["notes"]
        if not notes: return "You have no notes yet."
        return "Your notes:\n" + "\n".join(f"{i+1}. {n['text']}" for i, n in enumerate(notes))
    def add_reminder(self, text):
        d = self._load()
        d["reminders"].append({"text": text, "time": datetime.now().isoformat(timespec="seconds")})
        self._save(d); return f"Reminder saved: {text}"
    def list_reminders(self):
        r = self._load()["reminders"]
        if not r: return "You have no reminders yet."
        return "Your reminders:\n" + "\n".join(f"{i+1}. {x['text']}" for i, x in enumerate(r))
