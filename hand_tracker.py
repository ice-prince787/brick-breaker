import threading
import time
import os
import urllib.request

try:
    import cv2
    import mediapipe as mp
    from mediapipe.tasks import python as mp_python
    from mediapipe.tasks.python import vision as mp_vision
    MEDIAPIPE_AVAILABLE = True
except ImportError:
    MEDIAPIPE_AVAILABLE = False

PINCH_THRESHOLD = 0.07
SMOOTHING       = 0.30
MODEL_PATH      = os.path.join(os.path.dirname(os.path.abspath(__file__)), "hand_landmarker.task")

def _ensure_model():
    if not os.path.exists(MODEL_PATH):
        print("[HandTracker] Downloading model (~8MB)...")
        urllib.request.urlretrieve(
            "https://storage.googleapis.com/mediapipe-models/"
            "hand_landmarker/hand_landmarker/float16/latest/hand_landmarker.task",
            MODEL_PATH
        )
        print("[HandTracker] Model downloaded!")

class HandTracker:
    def __init__(self):
        self._smooth_x = None
        self._running  = False
        self._thread   = None
        self._lock     = threading.Lock()
        self.available = MEDIAPIPE_AVAILABLE
        self.error     = None if MEDIAPIPE_AVAILABLE else "mediapipe not installed"

    def start(self):
        if not self.available or self._running:
            return
        self._running = True
        self._thread  = threading.Thread(target=self._loop, daemon=True)
        self._thread.start()

    def stop(self):
        self._running = False
        if self._thread:
            self._thread.join(timeout=2.0)
            self._thread = None
        with self._lock:
            self._smooth_x = None

    def get_pinch_x(self):
        with self._lock:
            return self._smooth_x

    def _loop(self):
        if not MEDIAPIPE_AVAILABLE:
            return
        try:
            _ensure_model()
        except Exception as e:
            self.error     = f"Model download failed: {e}"
            self.available = False
            self._running  = False
            return

        # Use CAP_MSMF — works best on Windows
        cap = cv2.VideoCapture(0, cv2.CAP_MSMF)
        if not cap.isOpened():
            cap = cv2.VideoCapture(0, cv2.CAP_DSHOW)
        if not cap.isOpened():
            cap = cv2.VideoCapture(0)
        if not cap.isOpened():
            self.error     = "Cannot open webcam"
            self.available = False
            self._running  = False
            return

        cap.set(cv2.CAP_PROP_FRAME_WIDTH,  640)
        cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
        cap.set(cv2.CAP_PROP_FPS,          30)
        cap.set(cv2.CAP_PROP_BUFFERSIZE,   1)

        # Warmup — MSMF needs frames before giving real image
        for _ in range(30):
            cap.read()
            time.sleep(0.03)

        options = mp_vision.HandLandmarkerOptions(
            base_options=mp_python.BaseOptions(model_asset_path=MODEL_PATH),
            running_mode=mp_vision.RunningMode.IMAGE,
            num_hands=1,
            min_hand_detection_confidence=0.4,
            min_hand_presence_confidence=0.4,
            min_tracking_confidence=0.3,
        )
        detector = mp_vision.HandLandmarker.create_from_options(options)
        smooth_x = None

        try:
            while self._running:
                ret, frame = cap.read()
                if not ret or frame is None or frame.mean() < 2:
                    time.sleep(0.01)
                    continue

                frame  = cv2.flip(frame, 1)
                rgb    = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                mp_img = mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb)
                result = detector.detect(mp_img)

                pinch_x = None
                if result.hand_landmarks:
                    lm    = result.hand_landmarks[0]
                    thumb = lm[4]
                    index = lm[8]
                    dist  = ((thumb.x - index.x)**2 + (thumb.y - index.y)**2) ** 0.5
                    if dist < PINCH_THRESHOLD:
                        pinch_x = (thumb.x + index.x) / 2.0

                if pinch_x is not None:
                    smooth_x = pinch_x if smooth_x is None else smooth_x + SMOOTHING * (pinch_x - smooth_x)
                else:
                    smooth_x = None

                with self._lock:
                    self._smooth_x = smooth_x
        finally:
            detector.close()
            cap.release()
