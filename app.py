"""
Vision Proctor - Web Application
Flask server with real-time monitoring dashboard
"""

from flask import Flask, render_template, Response, jsonify, request, send_file
from flask_socketio import SocketIO, emit
import cv2
import numpy as np
import threading
import time
import os
import sys

# Add parent directory to path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import config
from modules import (
    FaceDetector,
    BehaviorMonitor,
    ObjectDetector,
    EventLogger,
    AttendanceTracker,
    UIOverlay
)

app = Flask(__name__, 
            template_folder='web/templates',
            static_folder='web/static')
app.config['SECRET_KEY'] = 'vision-proctor-secret-key'
socketio = SocketIO(app, cors_allowed_origins="*")

# Global state
monitoring_active = False
camera = None
frame_lock = threading.Lock()
latest_frame = None
stats = {
    'total_students': 0,
    'attendance_marked': 0,
    'total_violations': 0,
    'phones_detected': 0,
    'faces_detected': 0
}
students_data = {}


class MonitoringSystem:
    def __init__(self):
        self.face_detector = None
        self.behavior_monitor = None
        self.object_detector = None
        self.logger = None
        self.attendance_tracker = None
        self.ui_overlay = None
        self.running = False
        
    def initialize(self):
        """Initialize all monitoring components"""
        print("Initializing monitoring system...")
        self.face_detector = FaceDetector()
        self.behavior_monitor = BehaviorMonitor()
        self.object_detector = ObjectDetector()
        self.logger = EventLogger()
        self.attendance_tracker = AttendanceTracker(self.logger)
        self.ui_overlay = UIOverlay()
        self.last_detected_faces = []  # Cache for frame skipping
        print("✓ System initialized")
        
    def process_frame(self, frame):
        """Process a single frame"""
        global stats, students_data
        
        # Detect and recognize faces
        recognized_faces = self.face_detector.process_frame(frame)
        self.last_detected_faces = recognized_faces  # Cache for frame skipping
        stats['faces_detected'] = len(recognized_faces)
        
        # Update attendance
        self.attendance_tracker.update(recognized_faces, time.time())
        stats['attendance_marked'] = len(self.attendance_tracker.marked_students)
        
        # Monitor behavior for all faces
        current_time = time.time()
        behavior_violations = self.behavior_monitor.analyze_behavior(
            recognized_faces, frame, current_time
        )
        
        # Update student data and log violations
        for face_data in recognized_faces:
            student_name = face_data['name']
            
            # Update student data
            if student_name not in students_data:
                students_data[student_name] = {
                    'is_present': True,
                    'suspicion_score': 0,
                    'violations': 0
                }
            
            students_data[student_name]['is_present'] = True
            students_data[student_name]['suspicion_score'] = \
                self.behavior_monitor.student_states.get(student_name, {}).get('suspicion_score', 0)
            
            # Log violations for this student
            if student_name in behavior_violations:
                for violation in behavior_violations[student_name]:
                    self.logger.log_violation(
                        student_name=student_name,
                        event_type=violation['type'],
                        severity=violation['severity'],
                        details=violation.get('details', ''),
                        frame=frame if violation['severity'] in [config.SEVERITY_HIGH, config.SEVERITY_CRITICAL] else None
                    )
                    
                    # Emit violation to web clients
                    socketio.emit('new_violation', {
                        'student': student_name,
                        'type': violation['type'],
                        'severity': violation['severity'],
                        'details': violation.get('details', ''),
                        'timestamp': time.time()
                    })
                    
                    stats['total_violations'] += 1
        
        # Detect mobile phones
        phone_detections = self.object_detector.detect_phones(frame)
        
        if phone_detections:
            stats['phones_detected'] += len(phone_detections)
            
            for detection in phone_detections:
                # Find closest student
                student_name = "Unknown"
                if recognized_faces:
                    student_name = recognized_faces[0]['name']
                
                self.logger.log_violation(
                    student_name=student_name,
                    event_type='mobile_detected',
                    severity=config.SEVERITY_CRITICAL,
                    details=f"Mobile phone detected (confidence: {detection['confidence']:.2f})",
                    frame=frame
                )
                
                # Emit violation
                socketio.emit('new_violation', {
                    'student': student_name,
                    'type': 'mobile_detected',
                    'severity': 'CRITICAL',
                    'details': f"Confidence: {detection['confidence']:.2f}",
                    'timestamp': time.time()
                })
        
        
        # Draw UI overlays
        for face_data in recognized_faces:
            self.ui_overlay.draw_face_box(frame, face_data)
        
        for phone_data in phone_detections:
            self.ui_overlay.draw_phone_box(frame, phone_data)
        
        # Update stats periodically
        stats['total_students'] = len(students_data)
        
        return frame


monitoring_system = MonitoringSystem()


def capture_frames():
    """Background thread to capture and process frames"""
    global monitoring_active, camera, latest_frame
    
    camera = cv2.VideoCapture(config.CAMERA_INDEX)
    camera.set(cv2.CAP_PROP_FRAME_WIDTH, config.CAMERA_WIDTH)
    camera.set(cv2.CAP_PROP_FRAME_HEIGHT, config.CAMERA_HEIGHT)
    camera.set(cv2.CAP_PROP_FPS, config.CAMERA_FPS)
    
    monitoring_system.initialize()
    monitoring_active = True
    
    print("✓ Camera opened, starting monitoring...")
    
    frame_count = 0
    last_detection_results = []  # Cache last detection results
    
    while monitoring_active:
        ret, frame = camera.read()
        
        if not ret:
            print("Error: Failed to read frame")
            break
        
        frame_count += 1
        
        # Process every other frame to reduce CPU load
        # This improves video smoothness while maintaining detection accuracy
        if frame_count % 2 == 0:
            # Full processing pipeline
            processed_frame = monitoring_system.process_frame(frame)
            # Cache the detection results for next frame
            last_detection_results = monitoring_system.last_detected_faces if hasattr(monitoring_system, 'last_detected_faces') else []
        else:
            # Skip heavy processing, but still draw bounding boxes from last detection
            # This prevents blinking boxes while maintaining performance
            processed_frame = frame.copy()
            
            # Draw cached bounding boxes on skipped frames
            for face_data in last_detection_results:
                x, y, w, h = face_data['box']
                name = face_data['name']
                recognized = face_data['recognized']
                
                # Draw bounding box
                color = (0, 255, 0) if recognized else (0, 165, 255)
                cv2.rectangle(processed_frame, (x, y), (x + w, y + h), color, 2)
                
                # Draw name label
                label_y = y - 10 if y - 10 > 10 else y + h + 20
                cv2.putText(processed_frame, name, (x, label_y),
                           cv2.FONT_HERSHEY_SIMPLEX, 0.6, color, 2)
        
        # Store latest frame
        with frame_lock:
            latest_frame = processed_frame.copy()
        
        # Emit stats update every second (only on processed frames)
        if frame_count % 2 == 0 and int(time.time()) % 1 == 0:
            socketio.emit('stats_update', stats)
            socketio.emit('students_update', {'students': students_data})
        
        time.sleep(0.033)  # ~30 FPS
    
    camera.release()
    print("✓ Camera released")


def generate_frames():
    """Generate frames for video streaming"""
    global latest_frame
    
    # Create placeholder frame with visible background
    placeholder = np.full((480, 640, 3), 50, dtype=np.uint8)  # Dark gray background
    
    # Add icon/emoji effect
    cv2.circle(placeholder, (320, 180), 60, (100, 100, 100), -1)
    cv2.circle(placeholder, (320, 180), 40, (150, 150, 150), -1)
    cv2.circle(placeholder, (320, 180), 20, (80, 80, 80), -1)
    
    # Add text
    text = "Camera Not Active"
    text_size = cv2.getTextSize(text, cv2.FONT_HERSHEY_SIMPLEX, 1.0, 2)[0]
    text_x = (640 - text_size[0]) // 2
    cv2.putText(placeholder, text, (text_x, 280),
                cv2.FONT_HERSHEY_SIMPLEX, 1.0, (255, 255, 255), 2)
    
    text2 = "Click 'Start Monitoring' to begin"
    text_size2 = cv2.getTextSize(text2, cv2.FONT_HERSHEY_SIMPLEX, 0.7, 2)[0]
    text_x2 = (640 - text_size2[0]) // 2
    cv2.putText(placeholder, text2, (text_x2, 320),
                cv2.FONT_HERSHEY_SIMPLEX, 0.7, (200, 200, 200), 2)
    
    while True:
        with frame_lock:
            if latest_frame is not None and monitoring_active:
                # Use actual monitoring frame
                frame_to_encode = latest_frame.copy()
            else:
                # Use placeholder
                frame_to_encode = placeholder.copy()
        
        # Encode frame as JPEG
        ret, buffer = cv2.imencode('.jpg', frame_to_encode, [cv2.IMWRITE_JPEG_QUALITY, 85])
        
        if ret:
            frame_bytes = buffer.tobytes()
            
            # Yield frame in multipart format
            yield (b'--frame\r\n'
                   b'Content-Type: image/jpeg\r\n\r\n' + frame_bytes + b'\r\n')
        
        time.sleep(0.033)  # ~30 FPS


@app.route('/')
def index():
    """Main dashboard page"""
    return render_template('index.html')


@app.route('/video_feed')
def video_feed():
    """Video streaming route"""
    return Response(generate_frames(),
                    mimetype='multipart/x-mixed-replace; boundary=frame')


@app.route('/generate_report', methods=['POST'])
def generate_report():
    """Generate exam integrity report"""
    try:
        import time
        session_duration = time.time() - monitoring_system.behavior_monitor.session_start if hasattr(monitoring_system.behavior_monitor, 'session_start') else 0
        monitoring_system.logger.generate_report(
            monitoring_system.behavior_monitor.student_states,
            session_duration
        )
        return jsonify({'success': True})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})


@app.route('/start_monitoring', methods=['POST'])
def start_monitoring_route():
    """Start monitoring session"""
    global monitoring_active
    
    if monitoring_active:
        return jsonify({'success': False, 'error': 'Monitoring already active'})
    
    # Start monitoring in background thread
    start_monitoring_thread()
    
    # Give system time to initialize
    time.sleep(2)
    
    return jsonify({'success': True, 'message': 'Monitoring started'})


@app.route('/stop_monitoring', methods=['POST'])
def stop_monitoring():
    """Stop monitoring session"""
    global monitoring_active
    
    if not monitoring_active:
        return jsonify({'success': False, 'error': 'Monitoring not active'})
    
    monitoring_active = False
    
    # Generate report with student states and session duration
    session_duration = time.time() - monitoring_system.behavior_monitor.session_start if hasattr(monitoring_system.behavior_monitor, 'session_start') else 0
    monitoring_system.logger.generate_report(
        monitoring_system.behavior_monitor.student_states,
        session_duration
    )
    
    return jsonify({'success': True})


@app.route('/register')
def register_page():
    """Student registration page"""
    return render_template('register.html')


@app.route('/register_student', methods=['POST'])
def register_student_api():
    """Handle student registration from web interface"""
    try:
        import base64
        import pickle
        import numpy as np
        import sys
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
        from register_student import extract_face_features
        
        data = request.get_json()
        student_name = data.get('name', '').strip()
        images = data.get('images', [])
        
        if not student_name:
            return jsonify({'success': False, 'error': 'Student name is required'})
        
        if len(images) != 3:
            return jsonify({'success': False, 'error': 'All 3 angles must be captured'})
        
        # Process each image and extract features
        captured_features = []
        
        for img_data in images:
            angle = img_data['angle']
            image_base64 = img_data['data'].split(',')[1]  # Remove data:image/jpeg;base64,
            image_bytes = base64.b64decode(image_base64)
            
            # Convert to numpy array
            nparr = np.frombuffer(image_bytes, np.uint8)
            frame = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
            
            # Detect face and extract features
            import mediapipe as mp
            mp_face_detection = mp.solutions.face_detection
            face_detection = mp_face_detection.FaceDetection(min_detection_confidence=0.5)
            
            rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            results = face_detection.process(rgb_frame)
            
            if not results.detections:
                return jsonify({'success': False, 'error': f'No face detected in {angle} image'})
            
            # Get first face
            detection = results.detections[0]
            h, w, _ = frame.shape
            bbox = detection.location_data.relative_bounding_box
            x = int(bbox.xmin * w)
            y = int(bbox.ymin * h)
            width = int(bbox.width * w)
            height = int(bbox.height * h)
            
            x = max(0, x)
            y = max(0, y)
            
            # Extract features
            features = extract_face_features(frame, (x, y, width, height))
            
            if features is None or len(features) == 0:
                return jsonify({'success': False, 'error': f'Could not extract features from {angle} image'})
            
            captured_features.append(features)
            
            # Save image
            image_file = os.path.join(config.REGISTERED_STUDENTS_DIR, f"{student_name}_{angle}.jpg")
            cv2.imwrite(image_file, frame)
        
        # Average features from all angles
        averaged_features = np.mean(captured_features, axis=0)
        
        # Save student data
        student_file = os.path.join(config.REGISTERED_STUDENTS_DIR, f"{student_name}.pkl")
        student_data = {
            'name': student_name,
            'encoding': averaged_features,
            'angles': {
                'front': captured_features[0],
                'left': captured_features[1],
                'right': captured_features[2]
            }
        }
        
        with open(student_file, 'wb') as f:
            pickle.dump(student_data, f)
        
        # Reload students in face detector if monitoring is active
        if monitoring_system and hasattr(monitoring_system, 'face_detector') and monitoring_system.face_detector:
            monitoring_system.face_detector.load_registered_students()
        
        return jsonify({'success': True, 'message': f'Student {student_name} registered successfully'})
        
    except Exception as e:
        import traceback
        traceback.print_exc()
        return jsonify({'success': False, 'error': str(e)})


@app.route('/manage_students')
def manage_students_page():
    """Student management page"""
    return render_template('manage_students.html')


@app.route('/api/students', methods=['GET'])
def list_students():
    """List all registered students"""
    try:
        students = []
        
        if not os.path.exists(config.REGISTERED_STUDENTS_DIR):
            return jsonify({'students': []})
        
        for filename in os.listdir(config.REGISTERED_STUDENTS_DIR):
            if filename.endswith('.pkl'):
                student_name = filename[:-4]  # Remove .pkl extension
                student_file = os.path.join(config.REGISTERED_STUDENTS_DIR, filename)
                
                # Get file modification time
                import datetime
                mtime = os.path.getmtime(student_file)
                registered_date = datetime.datetime.fromtimestamp(mtime).strftime('%Y-%m-%d %H:%M')
                
                # Check which angle images exist
                angles = []
                for angle in ['front', 'left', 'right']:
                    image_file = os.path.join(config.REGISTERED_STUDENTS_DIR, f"{student_name}_{angle}.jpg")
                    if os.path.exists(image_file):
                        angles.append(angle)
                
                # If no angle-specific images, check for single image
                if not angles:
                    single_image = os.path.join(config.REGISTERED_STUDENTS_DIR, f"{student_name}.jpg")
                    if os.path.exists(single_image):
                        angles = ['single']
                
                students.append({
                    'name': student_name,
                    'registered_date': registered_date,
                    'angles': angles
                })
        
        # Sort by name
        students.sort(key=lambda x: x['name'])
        
        return jsonify({'students': students})
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/students/<name>', methods=['DELETE'])
def delete_student(name):
    """Delete a registered student"""
    try:
        # Delete .pkl file
        student_file = os.path.join(config.REGISTERED_STUDENTS_DIR, f"{name}.pkl")
        if os.path.exists(student_file):
            os.remove(student_file)
        
        # Delete all image files
        for angle in ['front', 'left', 'right']:
            image_file = os.path.join(config.REGISTERED_STUDENTS_DIR, f"{name}_{angle}.jpg")
            if os.path.exists(image_file):
                os.remove(image_file)
        
        # Delete single image if exists
        single_image = os.path.join(config.REGISTERED_STUDENTS_DIR, f"{name}.jpg")
        if os.path.exists(single_image):
            os.remove(single_image)
        
        # Reload students in face detector if monitoring is active
        if monitoring_system and hasattr(monitoring_system, 'face_detector') and monitoring_system.face_detector:
            monitoring_system.face_detector.load_registered_students()
        
        return jsonify({'success': True, 'message': f'Student {name} deleted successfully'})
        
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/student_image/<name>/<angle>')
def student_image(name, angle):
    """Serve student image"""
    try:
        if angle == 'single':
            image_file = os.path.join(config.REGISTERED_STUDENTS_DIR, f"{name}.jpg")
        else:
            image_file = os.path.join(config.REGISTERED_STUDENTS_DIR, f"{name}_{angle}.jpg")
        
        if os.path.exists(image_file):
            return send_file(image_file, mimetype='image/jpeg')
        else:
            return '', 404
    except Exception as e:
        return str(e), 500


@app.route('/report')
def view_report():
    """View exam integrity report"""
    report_path = os.path.join(config.LOGS_DIR, 'exam_integrity_report.txt')
    
    if os.path.exists(report_path):
        with open(report_path, 'r') as f:
            report_content = f.read()
        
        return f"<pre style='padding: 2rem; background: #1e293b; color: #f1f5f9; font-family: monospace;'>{report_content}</pre>"
    else:
        return "<h1>No report available yet</h1>"


@socketio.on('connect')
def handle_connect():
    """Handle client connection"""
    print('Client connected')
    emit('stats_update', stats)
    emit('students_update', {'students': students_data})


@socketio.on('disconnect')
def handle_disconnect():
    """Handle client disconnection"""
    print('Client disconnected')


def start_monitoring_thread():
    """Start monitoring in background thread"""
    thread = threading.Thread(target=capture_frames, daemon=True)
    thread.start()


if __name__ == '__main__':
    print("=" * 80)
    print("VISION PROCTOR - Web Dashboard")
    print("=" * 80)
    print("\n✓ System ready!")
    print("\n" + "=" * 80)
    print("Open your browser and navigate to:")
    print("  http://localhost:5000")
    print("\nClick 'Start Monitoring' to begin camera monitoring")
    print("=" * 80 + "\n")
    
    # Start Flask server (monitoring will start on user request)
    socketio.run(app, host='0.0.0.0', port=5000, debug=False, allow_unsafe_werkzeug=True)

