
# Driver Alert System (v2)

## Features
- Face & eye detection (drowsiness alert)
- Alert sound (cross-platform)
- Captures and saves frames on alert (`captures/`)
- Ready structure to plug in YOLO for phone detection

## Setup
```bash
pip install -r requirements.txt
```

## Run
```bash
python main.py
```

Press `q` to exit.

## Phone Detection (Upgrade)
To enable phone detection:
1. Install Ultralytics:
```bash
pip install ultralytics
```
2. In `main.py`, update `PhoneDetector` to load a YOLO model (e.g., `yolov8n.pt`)
3. Parse detections for the class `cell phone` and return bounding boxes

## Notes
- Works best with good lighting
- Ensure webcam access is enabled
