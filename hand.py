import cv2
import time
import mediapipe as mp
import urllib.request, os

print("Using CAP_MSMF (backend=700), warming up...")

cap = cv2.VideoCapture(0, cv2.CAP_MSMF)
cap.set(cv2.CAP_PROP_FRAME_WIDTH,  640)
cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
cap.set(cv2.CAP_PROP_BUFFERSIZE,   1)

# Warmup — MSMF needs ~30 frames before it gives real image
print("Warming up camera (reading 30 frames)...")
for i in range(30):
    cap.read()
    time.sleep(0.05)
print("Camera warm!")

model_path = os.path.join(os.path.dirname(__file__), "hand_landmarker.task")
if not os.path.exists(model_path):
    print("Downloading model...")
    urllib.request.urlretrieve(
        "https://storage.googleapis.com/mediapipe-models/hand_landmarker/hand_landmarker/float16/latest/hand_landmarker.task",
        model_path
    )

from mediapipe.tasks import python as mp_python
from mediapipe.tasks.python import vision as mp_vision

options = mp_vision.HandLandmarkerOptions(
    base_options=mp_python.BaseOptions(model_asset_path=model_path),
    running_mode=mp_vision.RunningMode.IMAGE,
    num_hands=1,
    min_hand_detection_confidence=0.4,
    min_hand_presence_confidence=0.4,
    min_tracking_confidence=0.3,
)
detector = mp_vision.HandLandmarker.create_from_options(options)
print("Ready! Show your hand. Press Q to quit.\n")

while True:
    ret, frame = cap.read()
    if not ret or frame is None:
        continue

    # Check if frame is actually black
    if frame.mean() < 2:
        cv2.putText(frame, "BLACK FRAME - camera not ready", (10,30),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0,0,255), 2)
        cv2.imshow("Hand Test", frame)
        cv2.waitKey(1)
        continue

    frame = cv2.flip(frame, 1)
    h, w  = frame.shape[:2]
    rgb   = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

    # Pass image dimensions explicitly — fixes NORM_RECT warning
    mp_img = mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb)
    result = detector.detect(mp_img)

    if result.hand_landmarks:
        lm    = result.hand_landmarks[0]
        thumb = lm[4]
        index = lm[8]
        dist  = ((thumb.x - index.x)**2 + (thumb.y - index.y)**2) ** 0.5
        pinch = dist < 0.07
        cv2.circle(frame, (int(thumb.x*w), int(thumb.y*h)), 10, (255, 0, 255), -1)
        cv2.circle(frame, (int(index.x*w), int(index.y*h)), 10, (0, 255, 255), -1)
        cv2.line(frame,   (int(thumb.x*w), int(thumb.y*h)),
                          (int(index.x*w), int(index.y*h)), (255,255,0), 2)
        cv2.putText(frame, f"PINCH: {'YES!!!' if pinch else 'no'}  dist={dist:.3f}",
                    (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.8,
                    (0, 255, 0) if pinch else (0, 100, 255), 2)
        mid_x = (thumb.x + index.x) / 2.0
        cv2.putText(frame, f"Paddle X: {mid_x:.2f}",
                    (10, 60), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255,255,255), 1)
    else:
        cv2.putText(frame, "NO HAND DETECTED", (10, 30),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 0, 255), 2)
        cv2.putText(frame, "Try better lighting or move hand closer",
                    (10, 60), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (100,100,255), 1)

    cv2.imshow("Hand Test — Q to quit", frame)
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

detector.close()
cap.release()
cv2.destroyAllWindows()
