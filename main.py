
import cv2
import numpy as np
import time
import os
import threading
import platform

# -----------------------------
# Cross-platform alert sound
# -----------------------------
def beep():
    try:
        if platform.system() == "Windows":
            import winsound
            winsound.Beep(2500, 700)
        else:
            # Fallback: terminal bell
            print('\a')
    except Exception:
        print("ALERT!")

# -----------------------------
# Load Haar cascades (face & eyes)
# -----------------------------
face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')
eye_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_eye.xml')

# -----------------------------
# (Optional) YOLO phone detector (stub)
# You can plug in YOLOv5/YOLOv8 weights later.
# -----------------------------
class PhoneDetector:
    def __init__(self, enabled=False):
        self.enabled = enabled
        # Placeholder: integrate a real model here (e.g., Ultralytics YOLO)
        # Example:
        # from ultralytics import YOLO
        # self.model = YOLO('yolov8n.pt')

    def detect(self, frame):
        # Return list of bounding boxes for phones
        # For now, returns empty list (no detection)
        # Replace with real inference:
        # results = self.model(frame)
        # parse results to get 'cell phone' class boxes
        return []

# -----------------------------
# Config
# -----------------------------
EYE_CLOSED_FRAMES_THRESHOLD = 20
SAVE_DIR = "captures"
os.makedirs(SAVE_DIR, exist_ok=True)

# -----------------------------
# Initialize
# -----------------------------
cap = cv2.VideoCapture(0)
phone_detector = PhoneDetector(enabled=False)  # set True after integrating YOLO

closed_eyes_counter = 0
last_capture_time = 0
CAPTURE_COOLDOWN = 2  # seconds

def save_event(frame, label):
    global last_capture_time
    now = time.time()
    if now - last_capture_time < CAPTURE_COOLDOWN:
        return
    last_capture_time = now
    ts = time.strftime("%Y%m%d_%H%M%S")
    filename = os.path.join(SAVE_DIR, f"{label}_{ts}.jpg")
    cv2.imwrite(filename, frame)

while True:
    ret, frame = cap.read()
    if not ret:
        break

    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    faces = face_cascade.detectMultiScale(gray, 1.3, 5)

    drowsy = False
    for (x, y, w, h) in faces:
        roi_gray = gray[y:y+h, x:x+w]
        roi_color = frame[y:y+h, x:x+w]

        eyes = eye_cascade.detectMultiScale(roi_gray)

        if len(eyes) == 0:
            closed_eyes_counter += 1
        else:
            closed_eyes_counter = 0

        for (ex, ey, ew, eh) in eyes:
            cv2.rectangle(roi_color, (ex, ey), (ex+ew, ey+eh), (0,255,0), 2)

        if closed_eyes_counter > EYE_CLOSED_FRAMES_THRESHOLD:
            drowsy = True
            cv2.putText(frame, "DROWSINESS ALERT!", (30, 40),
                        cv2.FONT_HERSHEY_SIMPLEX, 1, (0,0,255), 2)

    # Phone detection (stub)
    phone_boxes = phone_detector.detect(frame)
    using_phone = len(phone_boxes) > 0

    for (x1, y1, x2, y2) in phone_boxes:
        cv2.rectangle(frame, (x1, y1), (x2, y2), (255, 0, 0), 2)
        cv2.putText(frame, "PHONE", (x1, y1-10),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255,0,0), 2)

    # Alerts
    if drowsy:
        threading.Thread(target=beep, daemon=True).start()
        save_event(frame, "drowsy")

    if using_phone:
        cv2.putText(frame, "PHONE USAGE ALERT!", (30, 80),
                    cv2.FONT_HERSHEY_SIMPLEX, 1, (255,0,0), 2)
        threading.Thread(target=beep, daemon=True).start()
        save_event(frame, "phone")

    cv2.imshow("Driver Alert System (v2)", frame)

    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()
