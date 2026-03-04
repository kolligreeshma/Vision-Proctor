# Privacy & Ethics Policy

## Vision Proctor - Offline Exam Proctoring System

### Overview

Vision Proctor is designed with privacy and ethical considerations at its core. This document outlines our approach to data handling, student privacy, and ethical AI implementation.

---

## 🔒 Privacy Principles

### 1. Local Processing Only

**All data processing happens on your local machine.**

- ✅ No cloud uploads
- ✅ No internet connectivity required (except for initial model download)
- ✅ No external servers or third-party services
- ✅ Complete data sovereignty

### 2. Event-Based Logging

**We do NOT record continuous video.**

- ✅ Only specific violation events are logged with timestamps
- ✅ Frame snapshots captured only for critical violations (mobile phone detection)
- ✅ No audio recording
- ✅ No background monitoring when application is closed

### 3. Transparent Data Storage

**All logged data is accessible and reviewable.**

Students and invigilators can review:
- `data/logs/violations.csv` - All logged violations
- `data/logs/attendance.csv` - Attendance records
- `data/logs/snapshots/` - Frame captures (only for critical violations)
- `data/logs/exam_integrity_report.txt` - Final exam report

### 4. Data Minimization

**We collect only what is necessary.**

Stored data includes:
- Face encodings (mathematical representations, not actual images)
- Violation timestamps and types
- Suspicion scores
- Attendance status

We do NOT store:
- Continuous video footage
- Audio recordings
- Personal information beyond names
- Behavioral data outside exam sessions

---

## 🤝 Ethical Considerations

### Human-in-the-Loop Approach

**Vision Proctor is designed to ASSIST, not REPLACE, human invigilators.**

- System provides alerts and suspicion scores
- Final decisions remain with human invigilators
- False positives are expected and acceptable
- Students should be informed about the system's use

### Explainability Over Accuracy

**This is a demonstration prototype focused on transparency.**

- Detection methods are explainable (head pose angles, face locations)
- Suspicion scores are calculated using visible, rule-based logic
- Not a "black box" AI system
- Designed for educational understanding, not production deployment

### Informed Consent

**Students should be informed before monitoring begins.**

Recommended practices:
- Inform students that AI-assisted proctoring will be used
- Explain what behaviors are monitored
- Allow students to review their violation logs
- Provide opportunity to dispute false positives

### Bias and Fairness

**We acknowledge potential biases in computer vision systems.**

Known limitations:
- Face detection may have varying accuracy across different skin tones
- Head pose estimation depends on facial features and angles
- Mobile phone detection depends on object size and visibility
- Lighting conditions affect all detection modules

**Mitigation strategies:**
- Adjustable confidence thresholds in `config.py`
- Human review of all flagged violations
- Transparent logging for accountability
- Educational focus rather than punitive enforcement

---

## 📊 Data Handling

### What We Store

| Data Type | Storage Location | Purpose | Retention |
|-----------|-----------------|---------|-----------|
| Face Encodings | `data/registered_students/*.pkl` | Student identification | Until manually deleted |
| Reference Images | `data/registered_students/*.jpg` | Visual reference | Until manually deleted |
| Violation Logs | `data/logs/violations.csv` | Exam integrity tracking | Until manually deleted |
| Attendance Records | `data/logs/attendance.csv` | Attendance tracking | Until manually deleted |
| Violation Snapshots | `data/logs/snapshots/*.jpg` | Evidence for critical violations | Until manually deleted |

### What We DON'T Store

- ❌ Continuous video recordings
- ❌ Audio data
- ❌ Personal information (ID numbers, contact details)
- ❌ Biometric data beyond face encodings
- ❌ Data outside exam sessions

### Data Deletion

**Students have the right to delete their data.**

To delete a student's data:

```bash
# Delete face encoding and reference image
rm "data/registered_students/StudentName.pkl"
rm "data/registered_students/StudentName.jpg"

# Delete all logs (optional)
rm data/logs/*.csv
rm data/logs/snapshots/*
```

---

## ⚖️ Ethical Guidelines for Use

### DO:
- ✅ Inform students before use
- ✅ Use as a supplementary tool alongside human invigilators
- ✅ Allow students to review their logs
- ✅ Adjust thresholds based on your environment
- ✅ Use for educational and demonstration purposes
- ✅ Acknowledge system limitations

### DON'T:
- ❌ Use as the sole basis for academic misconduct accusations
- ❌ Deploy without student knowledge
- ❌ Share violation logs publicly
- ❌ Use in production without proper validation
- ❌ Rely solely on automated decisions
- ❌ Ignore false positives

---

## 🎓 Educational Context

**This system is designed for college project demonstrations.**

Purpose:
- Demonstrate computer vision applications in education
- Explore ethical AI implementation
- Learn about real-world CV challenges
- Understand privacy-preserving design

**NOT intended for:**
- Production deployment in actual exams
- High-stakes academic integrity enforcement
- Unsupervised automated proctoring
- Commercial use without proper validation

---

## 🔐 Security Considerations

### Local Data Protection

- Store the project directory in a secure location
- Limit access to `data/` directory
- Use file system permissions to protect student data
- Regularly backup data if needed for record-keeping

### Responsible Disclosure

If you discover security or privacy issues:
1. Do not exploit the vulnerability
2. Document the issue clearly
3. Report to the project maintainer
4. Allow time for resolution before public disclosure

---

## 📋 Compliance

### Educational Use Exemptions

This prototype is designed for educational demonstration and may not comply with:
- GDPR (General Data Protection Regulation)
- FERPA (Family Educational Rights and Privacy Act)
- Other data protection regulations

**For production use**, ensure compliance with:
- Local data protection laws
- Educational institution policies
- Student privacy regulations
- Informed consent requirements

---

## 🤔 Philosophical Stance

**We believe:**
- Technology should augment, not replace, human judgment
- Privacy is a fundamental right, even in exam settings
- Transparency builds trust in AI systems
- Educational tools should prioritize learning over enforcement
- Ethical considerations must guide technical implementation

---

## 📞 Questions or Concerns

If you have questions about privacy or ethics:
1. Review this document thoroughly
2. Examine the source code (all processing is transparent)
3. Test the system to understand its behavior
4. Consult with your educational institution's ethics board

---

**Last Updated**: February 2026

**Version**: 1.0

---

*This privacy policy is part of an educational project and should be adapted for any real-world deployment.*
