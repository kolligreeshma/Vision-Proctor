# Vision Proctor - Offline Exam Proctoring System

![Python](https://img.shields.io/badge/Python-3.8%2B-blue)
![OpenCV](https://img.shields.io/badge/OpenCV-4.8-green)
![License](https://img.shields.io/badge/License-MIT-yellow)

An offline, AI-powered exam proctoring prototype that uses computer vision to assist invigilators during physical examinations. Designed for college project demonstrations with a focus on clarity, explainability, and visual feedback.

## 🎯 Features

### Core Capabilities
- **✅ Face Detection & Recognition**: Automatically detect and identify registered students
- **✅ Automated Attendance**: Mark attendance when student face is detected for a defined duration
- **✅ Behavior Monitoring**: Track abnormal head movements (looking left/right/down)
- **✅ Absence Detection**: Alert when student leaves camera frame
- **✅ Mobile Phone Detection**: Detect prohibited mobile devices using YOLOv8
- **✅ Multi-Student Support**: Monitor 5-6 students simultaneously with individual tracking
- **✅ Violation Logging**: Timestamped event logs with frame snapshots
- **✅ Exam Integrity Report**: Comprehensive report with suspicion scores and violation summary

### Privacy & Ethics
- 🔒 **100% Offline** - No cloud uploads or internet dependency
- 📝 **Event-Based Logging** - Only violations are logged, not continuous video
- 👤 **Human-Assisted** - Designed to assist, not replace, human invigilators
- 🗑️ **Local Storage** - All data stored locally on your machine

## 🛠️ Tech Stack

| Component | Technology |
|-----------|-----------|
| **Language** | Python 3.8+ |
| **Face Detection** | MediaPipe Face Detection |
| **Face Recognition** | face_recognition library |
| **Head Pose** | MediaPipe Face Mesh |
| **Object Detection** | YOLOv8 (Ultralytics) |
| **Computer Vision** | OpenCV |
| **Data Processing** | NumPy, Pandas |

## 📋 Prerequisites

- Python 3.8 or higher
- Webcam (built-in laptop camera or external)
- Windows/Linux/macOS

## 🚀 Installation

### 1. Clone or Download the Project

```bash
cd "d:\BTECH projects\vision-proctor"
```

### 2. Create Virtual Environment (Recommended)

```bash
# Windows
python -m venv venv
venv\Scripts\activate

# Linux/macOS
python3 -m venv venv
source venv/bin/activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

**Note**: The first time you run the system, YOLOv8 will automatically download the model weights (~6MB).

## 📖 Usage Guide

### Step 1: Register Students

Before starting an exam session, you must register students:

```bash
python register_student.py
```

**Instructions:**
1. Enter the student's name when prompted
2. Position the student's face in the camera frame
3. Press **SPACE** to capture the face
4. Press **ESC** to cancel

Repeat this process for each student (recommended: 5-6 students for demo).

### Step 2: Start Monitoring

Run the main proctoring application:

```bash
python main.py
```

**Controls:**
- **Q** or **ESC**: Quit and generate final report
- **R**: Generate interim exam integrity report

### Step 3: Review Results

After the session ends, check the following files:

- **`data/logs/violations.csv`** - Detailed violation log
- **`data/logs/attendance.csv`** - Attendance records
- **`data/logs/exam_integrity_report.txt`** - Comprehensive exam report
- **`data/logs/snapshots/`** - Frame snapshots of critical violations

## 🎬 Demo Scenarios

Test the system with these scenarios:

| Scenario | Expected Behavior |
|----------|-------------------|
| **Normal Sitting** | Green bounding box, "Normal" status, low suspicion score |
| **Looking Left/Right** | Warning displayed, suspicion score increases |
| **Looking Down** | Warning displayed, suspicion score increases |
| **Show Mobile Phone** | Red bounding box, "MOBILE PHONE DETECTED" alert, critical violation logged |
| **Leave Frame** | Absence warning after 5 seconds, high severity violation |
| **Multiple Students** | Each student tracked independently with separate scores |

## 📊 System Architecture

```
vision-proctor/
├── main.py                 # Main application entry point
├── register_student.py     # Student registration script
├── config.py              # System configuration
├── requirements.txt       # Python dependencies
├── modules/
│   ├── face_detector.py   # Face detection & recognition
│   ├── behavior_monitor.py # Head pose & behavior analysis
│   ├── object_detector.py  # Mobile phone detection (YOLOv8)
│   ├── logger.py          # Event logging & reporting
│   ├── attendance.py      # Attendance tracking
│   └── ui_overlay.py      # Visual overlays & alerts
└── data/
    ├── registered_students/ # Face encodings & images
    └── logs/               # Violation logs & reports
        └── snapshots/      # Violation frame captures
```

## ⚙️ Configuration

Edit `config.py` to customize system parameters:

```python
# Camera Settings
CAMERA_WIDTH = 1280
CAMERA_HEIGHT = 720

# Detection Thresholds
HEAD_YAW_THRESHOLD = 25        # Degrees for left/right detection
HEAD_PITCH_DOWN_THRESHOLD = 20 # Degrees for looking down
ABSENCE_THRESHOLD = 5.0        # Seconds before marking absent

# Attendance
ATTENDANCE_DURATION = 3.0      # Seconds to mark present

# Mobile Detection
PHONE_DETECTION_CONFIDENCE = 0.5  # YOLOv8 confidence threshold
```

## 🔧 Troubleshooting

### Camera Not Opening
- Ensure no other application is using the webcam
- Try changing `CAMERA_INDEX` in `config.py` (0, 1, or 2)

### Face Recognition Not Working
- Ensure students are properly registered using `register_student.py`
- Check lighting conditions (good lighting improves accuracy)
- Adjust `FACE_RECOGNITION_TOLERANCE` in `config.py` (lower = stricter)

### Mobile Phone Not Detected
- Lower `PHONE_DETECTION_CONFIDENCE` in `config.py`
- Ensure phone is clearly visible in frame
- Note: Detection accuracy depends on phone size and angle

### YOLOv8 Download Fails
- Check internet connection (required only for first-time model download)
- Manually download `yolov8n.pt` from [Ultralytics](https://github.com/ultralytics/ultralytics) and place in `models/` directory

## 📝 Privacy & Ethics

This system is designed with privacy and ethics in mind:

- **No Cloud Storage**: All processing happens locally
- **No Continuous Recording**: Only violation events are logged with timestamps
- **Transparent Logging**: Students can review what was logged
- **Human Oversight**: System assists invigilators, not replaces them
- **Educational Purpose**: Designed for demonstration and learning

See [PRIVACY.md](PRIVACY.md) for detailed privacy policy.

## 🎓 Educational Use

This project is ideal for:
- Computer Vision course projects
- AI/ML demonstrations
- Final year B.Tech projects
- Understanding real-world CV applications
- Learning about ethical AI implementation

## 📄 License

This project is for educational purposes. Feel free to modify and use for your college projects.

## 🤝 Contributing

This is a college project prototype. Suggestions and improvements are welcome!

## 📧 Support

For issues or questions:
1. Check the troubleshooting section above
2. Review the configuration in `config.py`
3. Ensure all dependencies are installed correctly

## 🙏 Acknowledgments

- **MediaPipe** - Face detection and mesh
- **face_recognition** - Face encoding and matching
- **Ultralytics YOLOv8** - Object detection
- **OpenCV** - Computer vision framework

---

**⚠️ Disclaimer**: This is a demonstration prototype for educational purposes. It is not intended for production use in actual exam environments without proper validation, testing, and ethical review.
