import os, sys, tempfile, unittest
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from modules.commands import CommandHandler
from modules.motion import frame_diff_score, is_motion
from modules.notes import NotesStore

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

if __name__ == "__main__":
    unittest.main()
