# 67-controlled Volume

A real-time hand tracking application that controls system volume using 67. This project uses MediaPipe for hand detection and OpenCV for video processing.

## Features

- Real-time hand tracking using MediaPipe
- Volume control based on hand gestures
- Supports tracking up to 2 hands simultaneously
- Visual feedback with hand landmarks and connections
- FPS display
- Volume decay over time when no gesture is detected

## Requirements

- Python 3.12+
- macOS (uses `osascript` for volume control)
- Webcam

## Dependencies

- OpenCV (`cv2`)
- MediaPipe
- Standard library modules: `subprocess`, `threading`, `time`

## Installation

1. Clone this repository:
```bash
git clone <repository-url>
cd hand-track
```

2. Create a virtual environment:
```bash
python3 -m venv .venv
```

3. Activate the virtual environment:
```bash
source .venv/bin/activate
```

4. Install dependencies:
```bash
pip install opencv-python mediapipe
```

## Usage

Run the main script:
```bash
python main.py
```

### How It Works

- The application captures video from your default webcam
- It tracks up to 2 hands in real-time
- When both hands are detected, it draws a line between the wrists
- Volume increases when the gradient between the two hands changes from positive to negative (or vice versa) within a 0.3 second window
- Volume gradually decays over time when no gesture is detected
- The current volume and FPS are displayed on the video feed

### Controls

- Press `q` or close the window to exit

## Notes

- This application is macOS-specific due to the use of `osascript` for volume control
- Make sure your webcam permissions are enabled
- The volume control requires appropriate system permissions

