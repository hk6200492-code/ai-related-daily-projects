"""Motion detection: pure-python diff (testable) + OpenCV webcam mode."""
import os, time
from datetime import datetime

def frame_diff_score(prev, curr, threshold=25):
    """prev/curr: list of lists of grayscale ints. Returns (changed_pixels, ratio)."""
    if not prev or not curr or len(prev) != len(curr):
        return 0, 0.0
    changed = total = 0
    for pr, cr in zip(prev, curr):
        for p, c in zip(pr, cr):
            total += 1
            if abs(int(p) - int(c)) > threshold:
                changed += 1
    return changed, (changed / total if total else 0.0)

def is_motion(prev, curr, threshold=25, min_ratio=0.02):
    changed, ratio = frame_diff_score(prev, curr, threshold)
    return ratio >= min_ratio, changed, ratio

class MotionDetector:
    def __init__(self, config=None, on_motion=None):
        cfg = (config or {}).get("motion", {})
        self.camera_index = cfg.get("camera_index", 0)
        self.sensitivity = cfg.get("sensitivity", 25)
        self.min_area = cfg.get("min_area", 500)
        self.cooldown = cfg.get("cooldown_seconds", 5)
        self.save_snapshots = cfg.get("save_snapshots", True)
        self.snapshot_dir = cfg.get("snapshot_dir", "data/snapshots")
        self.show_window = cfg.get("show_window", True)
        self.on_motion = on_motion or (lambda msg: print(msg))

    def run(self, max_seconds=None):
        try:
            import cv2
        except ImportError:
            return ("OpenCV is not installed. Motion detection needs it.\n"
                    "Install with: pip install opencv-python")
        cap = cv2.VideoCapture(self.camera_index)
        if not cap.isOpened():
            return ("Camera not found or permission denied. Check: camera connected, "
                    "Windows Settings > Privacy > Camera allowed for desktop apps, "
                    "and no other app is using the camera.")
        back_sub = cv2.createBackgroundSubtractorMOG2(history=500, varThreshold=50, detectShadows=True)
        os.makedirs(self.snapshot_dir, exist_ok=True)
        last_alert = 0.0; start = time.time(); alerts = 0
        self.on_motion("Motion detection started. Press Q in the camera window to stop.")
        try:
            while True:
                ok, frame = cap.read()
                if not ok:
                    return "Camera stopped sending frames. Please restart JARVIS."
                mask = back_sub.apply(frame)
                _, mask = cv2.threshold(mask, 200, 255, cv2.THRESH_BINARY)
                mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5)))
                contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
                big = [c for c in contours if cv2.contourArea(c) >= self.min_area]
                now = time.time()
                if big and now - last_alert >= self.cooldown:
                    last_alert = now; alerts += 1
                    stamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                    msg = f"Motion detected at {stamp} ({len(big)} moving area(s))."
                    if self.save_snapshots:
                        path = os.path.join(self.snapshot_dir, f"motion_{datetime.now():%Y%m%d_%H%M%S}.jpg")
                        cv2.imwrite(path, frame); msg += f" Snapshot saved: {path}"
                    self.on_motion(msg)
                for c in big:
                    x, y, w, h = cv2.boundingRect(c)
                    cv2.rectangle(frame, (x, y), (x + w, y + h), (0, 255, 0), 2)
                if self.show_window:
                    cv2.imshow("JARVIS Motion Detection - press Q to stop", frame)
                    if cv2.waitKey(1) & 0xFF == ord("q"):
                        break
                if max_seconds and time.time() - start >= max_seconds:
                    break
        finally:
            cap.release()
            try: cv2.destroyAllWindows()
            except Exception: pass
        return f"Motion detection stopped. Total alerts: {alerts}."
