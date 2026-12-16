"""Hand-gesture virtual mouse for JARVIS.

Original implementation. Gesture concept inspired by ZEHEN
(priyanshusta/ZEHEN) -- no code copied from that project.

Pure-Python parts (pinch distance, finger-up detection, gesture
classification, smoothing, screen mapping) work with no camera and no
third-party packages, so they are unit-testable anywhere.

Camera mode lazily imports OpenCV + MediaPipe Hands for hand tracking
and pyautogui for mouse control. If any is missing you get a friendly
install hint instead of a crash.

Gestures:
  point (index up)          move cursor
  pinch (thumb+index close) click; hold pinch + move = drag
  two fingers (index+middle) scroll mode (move hand up/down)
  open palm                 pause (cursor frozen while palm shown)
  fist                      stop gesture control
Safety: pyautogui failsafe stays ON -- slam cursor to a screen corner
to abort. Press Q in the camera window or show a fist to stop.
"""
import math
import time

# MediaPipe hand landmark indices
WRIST = 0
THUMB_TIP = 4
INDEX_TIP, INDEX_PIP = 8, 6
MIDDLE_TIP, MIDDLE_PIP, MIDDLE_MCP = 12, 10, 9
RING_TIP, RING_PIP = 16, 14
PINKY_TIP, PINKY_PIP = 20, 18

FINGERS = {
    "index": (INDEX_TIP, INDEX_PIP),
    "middle": (MIDDLE_TIP, MIDDLE_PIP),
    "ring": (RING_TIP, RING_PIP),
    "pinky": (PINKY_TIP, PINKY_PIP),
}

# Pinned because MediaPipe 0.10.30+ / 1.x removed the legacy
# mp.solutions.hands API used below; 0.10.21 is the last release line
# that still ships it (Python 3.12 Windows wheel available).
# It also needs numpy<2, so OpenCV is pinned to a numpy-1.x build.
MEDIAPIPE_PIN = "mediapipe==0.10.21"
GESTURE_PIP_COMMAND = (
    'py -3.12 -m pip install "mediapipe==0.10.21" '
    '"numpy==1.26.4" "opencv-python==4.9.0.80" pyautogui'
)
INSTALL_HINT = (
    "Gesture control needs MediaPipe 0.10.21 + OpenCV + pyautogui.\n"
    "Newer MediaPipe removed the hand-tracking API JARVIS uses, "
    "so install the pinned versions:\n"
    f"  {GESTURE_PIP_COMMAND}\n"
    "(or run: py -3.12 -m pip install -r requirements.txt)"
)


def mediapipe_solutions_error(mp):
    """Return a friendly message if this MediaPipe lacks mp.solutions.

    MediaPipe 0.10.30+ / 1.x removed the legacy solutions API, which
    used to crash gesture mode with:
        AttributeError: module 'mediapipe' has no attribute 'solutions'
    Returns None when the API is present and usable.
    """
    solutions = getattr(mp, "solutions", None)
    hands = getattr(solutions, "hands", None) if solutions is not None else None
    if hands is None or not hasattr(hands, "Hands"):
        version = getattr(mp, "__version__", "unknown")
        return (
            f"Your MediaPipe version ({version}) is too new for JARVIS "
            "gesture control: it removed the mp.solutions hand-tracking "
            "API. Please install the pinned version, then run gestures "
            f"again:\n  {GESTURE_PIP_COMMAND}"
        )
    return None


def _xy(point):
    """Accept (x, y) tuples or objects with .x/.y (MediaPipe landmarks)."""
    if hasattr(point, "x") and hasattr(point, "y"):
        return float(point.x), float(point.y)
    return float(point[0]), float(point[1])


def distance(a, b):
    ax, ay = _xy(a)
    bx, by = _xy(b)
    return math.hypot(ax - bx, ay - by)


def hand_size(landmarks):
    """Wrist -> middle-finger knuckle distance; scale reference."""
    return distance(landmarks[WRIST], landmarks[MIDDLE_MCP]) or 1e-6


def pinch_ratio(landmarks):
    """Thumb-tip to index-tip distance, normalised by hand size.

    Small = pinching. Scale-invariant, so it works near or far
    from the camera.
    """
    return distance(landmarks[THUMB_TIP], landmarks[INDEX_TIP]) / hand_size(landmarks)


def is_pinch(landmarks, threshold=0.35):
    return pinch_ratio(landmarks) < threshold


def finger_up(landmarks, finger):
    """True if fingertip is above its PIP joint (image y grows downward)."""
    tip, pip = FINGERS[finger]
    return _xy(landmarks[tip])[1] < _xy(landmarks[pip])[1]


def fingers_up(landmarks):
    return {name: finger_up(landmarks, name) for name in FINGERS}


def classify_gesture(landmarks, pinch_threshold=0.35):
    """Return one of: fist, open_palm, pinch, scroll, point, unknown."""
    if not landmarks or len(landmarks) < 21:
        return "unknown"
    up = fingers_up(landmarks)
    raised = [name for name, is_up in up.items() if is_up]
    if not raised:
        return "fist"
    if len(raised) == 4 and not is_pinch(landmarks, pinch_threshold):
        return "open_palm"
    if is_pinch(landmarks, pinch_threshold):
        return "pinch"
    if up["index"] and up["middle"] and not up["ring"] and not up["pinky"]:
        return "scroll"
    if up["index"] and not up["middle"] and not up["ring"] and not up["pinky"]:
        return "point"
    return "unknown"


class ExponentialSmoother:
    """Simple exponential smoothing for cursor positions."""

    def __init__(self, alpha=0.35):
        self.alpha = min(max(alpha, 0.01), 1.0)
        self.value = None

    def update(self, x, y):
        if self.value is None:
            self.value = (float(x), float(y))
        else:
            px, py = self.value
            a = self.alpha
            self.value = (px + a * (x - px), py + a * (y - py))
        return self.value

    def reset(self):
        self.value = None


class OneEuroFilter:
    """One Euro filter (Casiez et al.): smooth when slow, responsive when fast."""

    def __init__(self, min_cutoff=1.0, beta=0.02, d_cutoff=1.0):
        self.min_cutoff = min_cutoff
        self.beta = beta
        self.d_cutoff = d_cutoff
        self._x = None
        self._dx = 0.0
        self._t = None

    @staticmethod
    def _alpha(cutoff, dt):
        tau = 1.0 / (2 * math.pi * cutoff)
        return 1.0 / (1.0 + tau / dt)

    def update(self, x, t=None):
        t = time.time() if t is None else t
        if self._x is None or self._t is None or t <= self._t:
            self._x, self._t = float(x), t
            return self._x
        dt = t - self._t
        dx = (x - self._x) / dt
        a_d = self._alpha(self.d_cutoff, dt)
        self._dx = a_d * dx + (1 - a_d) * self._dx
        cutoff = self.min_cutoff + self.beta * abs(self._dx)
        a = self._alpha(cutoff, dt)
        self._x = a * x + (1 - a) * self._x
        self._t = t
        return self._x

    def reset(self):
        self._x = None
        self._dx = 0.0
        self._t = None


class CursorSmoother:
    """Two-axis One Euro smoothing for (x, y) cursor points."""

    def __init__(self, min_cutoff=1.0, beta=0.02):
        self.fx = OneEuroFilter(min_cutoff, beta)
        self.fy = OneEuroFilter(min_cutoff, beta)

    def update(self, x, y, t=None):
        return self.fx.update(x, t), self.fy.update(y, t)

    def reset(self):
        self.fx.reset()
        self.fy.reset()


def map_to_screen(x, y, screen_w, screen_h, sensitivity=1.4, margin=0.15, mirror=True):
    """Map normalised camera coords (0..1) to screen pixels.

    Only the central camera area (inside `margin`) is used, so you do
    not need to stretch to the frame edges. `sensitivity` scales travel.
    Camera view is mirrored so moving your hand right moves cursor right.
    """
    if mirror:
        x = 1.0 - x
    span = max(1.0 - 2 * margin, 0.1)
    nx = (x - margin) / span
    ny = (y - margin) / span
    cx = 0.5 + (nx - 0.5) * sensitivity
    cy = 0.5 + (ny - 0.5) * sensitivity
    px = min(max(cx, 0.0), 1.0) * (screen_w - 1)
    py = min(max(cy, 0.0), 1.0) * (screen_h - 1)
    return int(round(px)), int(round(py))


def synthetic_landmarks(gesture):
    """Build fake 21 landmarks for a gesture (tests / --gesture-test)."""
    pts = [(0.5, 0.9)] * 21  # wrist area default
    pts = list(pts)
    pts[WRIST] = (0.5, 0.9)
    pts[MIDDLE_MCP] = (0.5, 0.65)
    # knuckles / PIP joints
    for pip, x in ((INDEX_PIP, 0.42), (MIDDLE_PIP, 0.5), (RING_PIP, 0.58), (PINKY_PIP, 0.66)):
        pts[pip] = (x, 0.5)
    up = {"point": ["index"], "scroll": ["index", "middle"],
          "open_palm": ["index", "middle", "ring", "pinky"],
          "pinch": ["middle", "ring", "pinky"], "fist": []}.get(gesture, [])
    for name, (tip, pip) in FINGERS.items():
        px, py = pts[pip]
        pts[tip] = (px, py - 0.18) if name in up else (px, py + 0.12)
    if gesture == "pinch":
        pts[INDEX_TIP] = (0.42, 0.38)
        pts[THUMB_TIP] = (0.44, 0.40)  # close to index tip
    elif gesture == "open_palm":
        pts[THUMB_TIP] = (0.30, 0.55)
    else:
        pts[THUMB_TIP] = (0.34, 0.62)
    return pts


def run_gesture_test():
    """Synthetic self-test, no camera/packages needed. Returns summary."""
    lines = ["Gesture synthetic test (no camera needed):"]
    ok = True
    for gesture in ("point", "pinch", "scroll", "open_palm", "fist"):
        got = classify_gesture(synthetic_landmarks(gesture))
        status = "OK" if got == gesture else "MISMATCH"
        ok = ok and got == gesture
        lines.append(f"  {gesture:10s} -> {got:10s} {status}")
    smoother = CursorSmoother()
    pts = [smoother.update(100 + i * 10, 200, t=i * 0.033) for i in range(5)]
    lines.append(f"  smoothing sample: {[(round(x), round(y)) for x, y in pts]}")
    lines.append("Gesture logic OK." if ok else "Gesture logic has mismatches!")
    return "\n".join(lines)


class GestureController:
    """Camera gesture control: MediaPipe Hands + pyautogui virtual mouse."""

    def __init__(self, config=None, on_event=None):
        cfg = (config or {}).get("gestures", {})
        self.camera_index = cfg.get("camera_index", (config or {}).get("motion", {}).get("camera_index", 0))
        self.sensitivity = cfg.get("sensitivity", 1.4)
        self.pinch_threshold = cfg.get("pinch_threshold", 0.35)
        self.smoothing = cfg.get("smoothing", 1.0)          # One Euro min cutoff
        self.smoothing_beta = cfg.get("smoothing_beta", 0.02)
        self.margin = cfg.get("margin", 0.15)
        self.scroll_speed = cfg.get("scroll_speed", 900)
        self.drag_hold_seconds = cfg.get("drag_hold_seconds", 0.35)
        self.show_window = cfg.get("show_window", True)
        self.on_event = on_event or (lambda msg: print(msg))

    def run(self, max_seconds=None):
        try:
            import cv2
            import mediapipe as mp
            import pyautogui
        except ImportError:
            return INSTALL_HINT
        version_error = mediapipe_solutions_error(mp)
        if version_error:
            return version_error
        pyautogui.FAILSAFE = True   # slam cursor to a corner to abort
        pyautogui.PAUSE = 0
        cap = cv2.VideoCapture(self.camera_index)
        if not cap.isOpened():
            return ("Camera not found or permission denied. Check: camera connected, "
                    "Windows Settings > Privacy > Camera allowed for desktop apps, "
                    "and no other app is using the camera.")
        screen_w, screen_h = pyautogui.size()
        smoother = CursorSmoother(self.smoothing, self.smoothing_beta)
        hands = mp.solutions.hands.Hands(
            max_num_hands=1, min_detection_confidence=0.6, min_tracking_confidence=0.6)
        pinch_since = None
        dragging = False
        last_scroll_y = None
        fist_frames = 0
        start = time.time()
        self.on_event("Gesture control started. Point=move, pinch=click, "
                      "hold pinch=drag, two fingers=scroll, open palm=pause, "
                      "fist or Q=stop.")
        try:
            while True:
                ok, frame = cap.read()
                if not ok:
                    return "Camera stopped sending frames. Please restart JARVIS."
                frame = cv2.flip(frame, 1)  # mirror view feels natural
                rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                result = hands.process(rgb)
                label = "no hand"
                if result.multi_hand_landmarks:
                    lm = result.multi_hand_landmarks[0].landmark
                    gesture = classify_gesture(lm, self.pinch_threshold)
                    label = gesture
                    ix, iy = _xy(lm[INDEX_TIP])
                    # frame already mirrored, so do not mirror again in mapping
                    sx, sy = map_to_screen(ix, iy, screen_w, screen_h,
                                           self.sensitivity, self.margin, mirror=False)
                    sx, sy = smoother.update(sx, sy)
                    now = time.time()
                    if gesture == "fist":
                        fist_frames += 1
                        if fist_frames >= 15:  # hold fist ~0.5s to stop
                            break
                    else:
                        fist_frames = 0
                    if gesture == "open_palm":
                        pass  # paused: cursor frozen
                    elif gesture == "scroll":
                        if last_scroll_y is not None:
                            dy = iy - last_scroll_y
                            if abs(dy) > 0.004:
                                pyautogui.scroll(int(-dy * self.scroll_speed))
                        last_scroll_y = iy
                        pyautogui.moveTo(sx, sy)
                    elif gesture == "pinch":
                        pyautogui.moveTo(sx, sy)
                        if pinch_since is None:
                            pinch_since = now
                        elif not dragging and now - pinch_since >= self.drag_hold_seconds:
                            pyautogui.mouseDown()
                            dragging = True
                            label = "drag"
                    else:  # point / unknown: move, release pinch actions
                        if dragging:
                            pyautogui.mouseUp()
                            dragging = False
                        elif pinch_since is not None:
                            pyautogui.click()  # quick pinch = click
                        pinch_since = None
                        last_scroll_y = None
                        if gesture == "point":
                            pyautogui.moveTo(sx, sy)
                    if gesture != "scroll":
                        last_scroll_y = None
                    h, w = frame.shape[:2]
                    cv2.circle(frame, (int(ix * w), int(iy * h)), 10, (0, 255, 0), -1)
                else:
                    fist_frames = 0
                    if dragging:
                        pyautogui.mouseUp()
                        dragging = False
                    pinch_since = None
                    last_scroll_y = None
                if self.show_window:
                    cv2.putText(frame, f"Gesture: {label}", (10, 30),
                                cv2.FONT_HERSHEY_SIMPLEX, 0.9, (0, 255, 0), 2)
                    cv2.imshow("JARVIS Gesture Control - fist or Q to stop", frame)
                    if cv2.waitKey(1) & 0xFF == ord("q"):
                        break
                if max_seconds and time.time() - start >= max_seconds:
                    break
        except Exception as exc:  # includes pyautogui failsafe abort
            return f"Gesture control stopped: {exc}"
        finally:
            if dragging:
                try:
                    pyautogui.mouseUp()
                except Exception:
                    pass
            cap.release()
            try:
                cv2.destroyAllWindows()
            except Exception:
                pass
            try:
                hands.close()
            except Exception:
                pass
        return "Gesture control stopped."
