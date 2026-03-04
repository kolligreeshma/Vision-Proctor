# Quick Start Guide

## Vision Proctor - Offline Exam Proctoring System

### 🚀 Quick Installation

```bash
# Navigate to project directory
cd "d:\BTECH projects\vision-proctor"

# Run automated setup
python setup.py
```

### 📝 Register Students (First Time)

```bash
python register_student.py
```

- Enter student name
- Position face in frame
- Press **SPACE** to capture
- Repeat for 5-6 students

### ▶️ Start Monitoring

```bash
python main.py
```

**Controls:**
- **Q** or **ESC**: Quit
- **R**: Generate report

### 📊 View Results

Check these files after the session:
- `data/logs/exam_integrity_report.txt` - Main report
- `data/logs/violations.csv` - Detailed violations
- `data/logs/attendance.csv` - Attendance records
- `data/logs/snapshots/` - Violation images

### 🧪 Test Scenarios

1. **Normal**: Sit and look at camera → Green box, low score
2. **Head Turn**: Look left/right → Warning, score increases
3. **Mobile**: Show phone → Red box, critical alert
4. **Absence**: Leave frame for 5+ sec → Absence warning
5. **Multi-Student**: 5-6 people → Individual tracking

### ⚙️ Adjust Settings

Edit `config.py` to change:
- Detection thresholds
- Suspicion weights
- Camera resolution
- Attendance duration

### 🆘 Troubleshooting

**Camera won't open?**
- Change `CAMERA_INDEX` in `config.py` (try 0, 1, or 2)

**Face not recognized?**
- Re-register the student
- Improve lighting
- Adjust `FACE_RECOGNITION_TOLERANCE` in `config.py`

**Phone not detected?**
- Lower `PHONE_DETECTION_CONFIDENCE` in `config.py`
- Ensure phone is clearly visible

### 📚 Full Documentation

See `README.md` for complete documentation.

---

**Ready to demo!** 🎉
