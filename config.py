"""
Configuration file for Vision Proctor System
Contains all system parameters and thresholds
"""

import os

# ============================================================================
# CAMERA SETTINGS
# ============================================================================
CAMERA_INDEX = 0  # Default webcam
CAMERA_WIDTH = 640  # Reduced from 1280 for better performance
CAMERA_HEIGHT = 480  # Reduced from 720 for better performance
CAMERA_FPS = 30

# ============================================================================
# FACE DETECTION SETTINGS
# ============================================================================
FACE_DETECTION_CONFIDENCE = 0.7  # MediaPipe face detection confidence threshold
FACE_RECOGNITION_TOLERANCE = 0.6  # Lower = stricter matching (0.6 is default)

# ============================================================================
# ATTENDANCE SETTINGS
# ============================================================================
ATTENDANCE_DURATION = 60.0  # Seconds of continuous face detection to mark present (1 minute)

# ============================================================================
# BEHAVIOR MONITORING SETTINGS
# ============================================================================
# Head pose angle thresholds (in degrees)
HEAD_YAW_THRESHOLD = 25  # Looking left/right
HEAD_PITCH_DOWN_THRESHOLD = 20  # Looking down
HEAD_PITCH_UP_THRESHOLD = 15  # Looking up

# Absence detection
ABSENCE_THRESHOLD = 5.0  # Seconds before marking as absent from frame

# Behavior tracking
BEHAVIOR_COOLDOWN = 2.0  # Seconds between logging same behavior
MAX_BEHAVIOR_HISTORY = 10  # Number of recent behaviors to track

# ============================================================================
# MOBILE PHONE DETECTION SETTINGS
# ============================================================================
PHONE_DETECTION_CONFIDENCE = 0.5  # YOLOv8 confidence threshold
PHONE_CLASSES = ['cell phone', 'mobile phone']  # COCO dataset class names

# ============================================================================
# SUSPICION SCORE SETTINGS
# ============================================================================
SUSPICION_WEIGHTS = {
    'head_turn_left': 5,
    'head_turn_right': 5,
    'head_down': 3,
    'head_up': 2,
    'absence': 10,
    'multiple_faces': 15,
    'mobile_detected': 50
}

SUSPICION_DECAY_RATE = 0.5  # Points to decay per second when behaving normally
MAX_SUSPICION_SCORE = 100

# Severity levels
SEVERITY_LOW = 'LOW'
SEVERITY_MEDIUM = 'MEDIUM'
SEVERITY_HIGH = 'HIGH'
SEVERITY_CRITICAL = 'CRITICAL'

# ============================================================================
# FILE PATHS
# ============================================================================
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE_DIR, 'data')
REGISTERED_STUDENTS_DIR = os.path.join(DATA_DIR, 'registered_students')
LOGS_DIR = os.path.join(DATA_DIR, 'logs')
SNAPSHOTS_DIR = os.path.join(LOGS_DIR, 'snapshots')
MODELS_DIR = os.path.join(BASE_DIR, 'models')

# Log files
VIOLATION_LOG_FILE = os.path.join(LOGS_DIR, 'violations.csv')
ATTENDANCE_LOG_FILE = os.path.join(LOGS_DIR, 'attendance.csv')
REPORT_FILE = os.path.join(LOGS_DIR, 'exam_integrity_report.txt')

# ============================================================================
# UI SETTINGS
# ============================================================================
# Colors (BGR format for OpenCV)
COLOR_NORMAL = (0, 255, 0)  # Green
COLOR_WARNING = (0, 165, 255)  # Orange
COLOR_VIOLATION = (0, 0, 255)  # Red
COLOR_INFO = (255, 255, 255)  # White

# Font settings
FONT = 0  # cv2.FONT_HERSHEY_SIMPLEX
FONT_SCALE = 0.6
FONT_THICKNESS = 2

# UI Layout
STATUS_PANEL_WIDTH = 400
STATUS_PANEL_X = 10
STATUS_PANEL_Y = 30
LINE_HEIGHT = 30

# ============================================================================
# SYSTEM SETTINGS
# ============================================================================
WINDOW_NAME = "Vision Proctor - Exam Monitoring System"
ESC_KEY = 27
QUIT_KEY = ord('q')

# Create necessary directories
os.makedirs(REGISTERED_STUDENTS_DIR, exist_ok=True)
os.makedirs(LOGS_DIR, exist_ok=True)
os.makedirs(SNAPSHOTS_DIR, exist_ok=True)
os.makedirs(MODELS_DIR, exist_ok=True)
