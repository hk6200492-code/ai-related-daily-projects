import os, sys, tempfile, unittest
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from modules.commands import CommandHandler
from modules.motion import frame_diff_score, is_motion
from modules.notes import NotesStore
from modules.gestures import (classify_gesture, synthetic_landmarks, pinch_ratio,
                              mediapipe_solutions_error, GESTURE_PIP_COMMAND,
                              is_pinch, fingers_up, ExponentialSmoother, OneEuroFilter,
                              CursorSmoother, map_to_screen, run_gesture_test)
from modules.voice import Speaker, _powershell_speech_command

class TestCommands(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.h = CommandHandler({"user_name": "Harish", "notes_file": os.path.join(self.tmp, "n.json")},
                                open_browser=False)
    def test_time(self): self.assertIn("time is", self.h.handle("jarvis what is the time"))
    def test_date(self): self.assertIn("Today is", self.h.handle("date"))
    def test_help(self): self.assertIn("open google", self.h.handle("help"))
    def test_open_site(self): self.assertIn("Opening youtube", self.h.handle("open youtube"))
    def test_search(self): self.assertIn("Searching", self.h.handle("search python tutorial"))
    def test_unknown(self): self.assertIn("did not understand", self.h.handle("blah blah"))
    def test_exit(self):
        self.h.handle("exit"); self.assertTrue(self.h.should_exit)
    def test_motion_flag(self):
        self.h.handle("start motion detection"); self.assertTrue(self.h.start_motion)
    def test_gesture_flag(self):
        reply = self.h.handle("jarvis start gesture control")
        self.assertTrue(self.h.start_gestures); self.assertIn("gesture", reply.lower())
    def test_gesture_stop(self):
        reply = self.h.handle("stop gesture control")
        self.assertFalse(self.h.start_gestures); self.assertIn("fist", reply.lower())
    def test_note_flow(self):
        self.assertIn("Note saved", self.h.handle("note buy notebook"))
        self.assertIn("buy notebook", self.h.handle("show notes"))

class TestMotion(unittest.TestCase):
    def test_no_motion(self):
        frame = [[100]*10 for _ in range(10)]
        moved, changed, ratio = is_motion(frame, frame)
        self.assertFalse(moved); self.assertEqual(changed, 0)
    def test_motion(self):
        a = [[0]*10 for _ in range(10)]; b = [[255]*10 for _ in range(10)]
        moved, changed, ratio = is_motion(a, b)
        self.assertTrue(moved); self.assertEqual(ratio, 1.0)
    def test_small_change_below_ratio(self):
        a = [[0]*100 for _ in range(100)]; b = [row[:] for row in a]; b[0][0] = 255
        moved, _, _ = is_motion(a, b)
        self.assertFalse(moved)
    def test_diff_score(self):
        changed, ratio = frame_diff_score([[0, 0]], [[100, 0]], threshold=25)
        self.assertEqual(changed, 1); self.assertEqual(ratio, 0.5)

class TestGestures(unittest.TestCase):
    def test_classify_all(self):
        for g in ("point", "pinch", "scroll", "open_palm", "fist"):
            self.assertEqual(classify_gesture(synthetic_landmarks(g)), g, g)
    def test_unknown_short(self):
        self.assertEqual(classify_gesture([(0, 0)] * 5), "unknown")
        self.assertEqual(classify_gesture(None), "unknown")
    def test_pinch_ratio(self):
        self.assertTrue(is_pinch(synthetic_landmarks("pinch")))
        self.assertFalse(is_pinch(synthetic_landmarks("open_palm")))
        self.assertLess(pinch_ratio(synthetic_landmarks("pinch")),
                        pinch_ratio(synthetic_landmarks("point")))
    def test_fingers_up(self):
        up = fingers_up(synthetic_landmarks("scroll"))
        self.assertTrue(up["index"] and up["middle"])
        self.assertFalse(up["ring"] or up["pinky"])
    def test_exponential_smoother(self):
        s = ExponentialSmoother(alpha=0.5)
        self.assertEqual(s.update(0, 0), (0.0, 0.0))
        self.assertEqual(s.update(100, 50), (50.0, 25.0))
    def test_one_euro_smooths_jitter(self):
        f = OneEuroFilter(min_cutoff=1.0, beta=0.0)
        vals = [f.update(100 + (5 if i % 2 else -5), t=i * 0.033) for i in range(20)]
        self.assertLess(max(vals[10:]) - min(vals[10:]), 10)
    def test_cursor_smoother(self):
        s = CursorSmoother()
        x, y = s.update(500, 300, t=0.0)
        self.assertEqual((x, y), (500.0, 300.0))
        x2, _ = s.update(600, 300, t=0.033)
        self.assertTrue(500 < x2 < 600)
    def test_map_to_screen(self):
        cx, cy = map_to_screen(0.5, 0.5, 1920, 1080)
        self.assertTrue(900 < cx < 1020 and 500 < cy < 580)
        # mirrored: hand at camera-left (x=0.1) -> cursor right side
        rx, _ = map_to_screen(0.1, 0.5, 1920, 1080)
        lx, _ = map_to_screen(0.9, 0.5, 1920, 1080)
        self.assertGreater(rx, lx)
        # clamped inside screen
        ex, ey = map_to_screen(0.0, 1.0, 1920, 1080, sensitivity=3.0)
        self.assertTrue(0 <= ex < 1920 and 0 <= ey < 1080)
    def test_mediapipe_without_solutions_friendly_error(self):
        class FakeMP:  # MediaPipe 0.10.30+ / 1.x: no .solutions at all
            __version__ = "1.0.1"
        msg = mediapipe_solutions_error(FakeMP())
        self.assertIn("too new", msg)
        self.assertIn('mediapipe==0.10.21', msg)
        self.assertIn(GESTURE_PIP_COMMAND, msg)
    def test_mediapipe_with_solutions_ok(self):
        class Hands: pass
        class Solutions: hands = type("H", (), {"Hands": Hands})
        class FakeMP:
            __version__ = "0.10.21"
            solutions = Solutions()
        self.assertIsNone(mediapipe_solutions_error(FakeMP()))
    def test_requirements_pin_mediapipe(self):
        req = open(os.path.join(os.path.dirname(__file__), "..", "requirements.txt")).read()
        self.assertIn("mediapipe==0.10.21", req)
        self.assertIn("numpy==1.26.4", req)
        self.assertIn("opencv-python==4.9.0.80", req)
    def test_synthetic_selftest(self):
        self.assertIn("Gesture logic OK", run_gesture_test())

class TestNotes(unittest.TestCase):
    def test_reminders(self):
        tmp = tempfile.mkdtemp()
        store = NotesStore(os.path.join(tmp, "n.json"))
        store.add_reminder("submit assignment")
        self.assertIn("submit assignment", store.list_reminders())
    def test_empty(self):
        tmp = tempfile.mkdtemp()
        store = NotesStore(os.path.join(tmp, "n.json"))
        self.assertIn("no notes", store.list_notes())

class _FakeVoice:
    def __init__(self, vid, name, languages=None):
        self.id = vid; self.name = name; self.languages = languages or []

class _FakeEngine:
    def __init__(self, fail=False):
        self.fail = fail; self.props = {}; self.said = []; self.ran = False; self.stopped = False
    def setProperty(self, key, value): self.props[key] = value
    def getProperty(self, key):
        if key == "voices":
            return [_FakeVoice("v-fr", "French Voice", ["fr"]),
                    _FakeVoice("v-en", "English Voice", ["en"])]
        return self.props.get(key)
    def say(self, text):
        if self.fail: raise RuntimeError("SAPI5 boom")
        self.said.append(text)
    def runAndWait(self): self.ran = True
    def stop(self): self.stopped = True

class _FakeResult:
    def __init__(self, returncode=0): self.returncode = returncode

class TestSpeaker(unittest.TestCase):
    def test_speaks_with_fresh_engine_each_time(self):
        engines = []
        def factory():
            e = _FakeEngine(); engines.append(e); return e
        sp = Speaker(engine_factory=factory, platform="win32")
        self.assertTrue(sp.say("Hello Harish"))
        self.assertTrue(sp.say("The time is 11:43 AM"))
        self.assertEqual(len(engines), 2)  # fresh engine per utterance
        for e in engines:
            self.assertTrue(e.ran and e.stopped)
            self.assertEqual(e.props.get("voice"), "v-en")  # English voice picked
            self.assertEqual(e.props.get("rate"), 175)

    def test_disabled_speaker_is_text_only(self):
        sp = Speaker(enabled=False,
                     engine_factory=lambda: (_ for _ in ()).throw(AssertionError("must not init")))
        self.assertFalse(sp.say("quiet please"))

    def test_pyttsx_failure_falls_back_to_powershell(self):
        calls = []
        def runner(cmd, **kw):
            calls.append(cmd); return _FakeResult(0)
        sp = Speaker(engine_factory=lambda: _FakeEngine(fail=True),
                     runner=runner, platform="win32")
        self.assertTrue(sp.say("It's working"))
        self.assertEqual(len(calls), 1)
        self.assertEqual(calls[0][0], "powershell")
        self.assertIn("It''s working", calls[0][-1])  # quote escaped by doubling

    def test_both_fail_warns_once_and_returns_false(self):
        import io, contextlib
        sp = Speaker(engine_factory=lambda: _FakeEngine(fail=True),
                     runner=lambda cmd, **kw: _FakeResult(1), platform="win32")
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            self.assertFalse(sp.say("one"))
            self.assertFalse(sp.say("two"))
        self.assertEqual(out.getvalue().count("voice warning"), 1)

    def test_powershell_command_escaping_and_clamps(self):
        cmd = _powershell_speech_command("a'b\nc; rm -rf", rate=9999, volume=5)
        script = cmd[-1]
        self.assertIn("a''b c; rm -rf", script)  # still inside the quoted string
        self.assertIn("$s.Rate = 10", script)
        self.assertIn("$s.Volume = 100", script)
        self.assertEqual(cmd[:3], ["powershell", "-NoProfile", "-Command"])

    def test_voice_test_wiring(self):
        engines = []
        def factory():
            e = _FakeEngine(); engines.append(e); return e
        sp = Speaker(engine_factory=factory, platform="win32")
        self.assertTrue(sp.voice_test())
        self.assertEqual(engines[0].said, ["Hello Harish, Jarvis online"])

    def test_config_voice_out_default_true(self):
        import json
        cfg_path = os.path.join(os.path.dirname(__file__), "..", "config.json")
        with open(cfg_path, encoding="utf-8") as f:
            cfg = json.load(f)
        self.assertTrue(cfg.get("voice_out", True))

if __name__ == "__main__":
    unittest.main()
