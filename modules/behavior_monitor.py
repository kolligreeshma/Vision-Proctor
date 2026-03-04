"""
Behavior Monitoring Module
Tracks student behavior including head pose, absence, and multiple face detection
"""

import cv2
import mediapipe as mp
import numpy as np
import time
from typing import Dict, List, Optional
import config


class BehaviorMonitor:
    def __init__(self):
        """Initialize behavior monitoring components"""
        # MediaPipe Face Mesh for head pose estimation
        self.mp_face_mesh = mp.solutions.face_mesh
        self.face_mesh = self.mp_face_mesh.FaceMesh(
            min_detection_confidence=0.5,
            min_tracking_confidence=0.5
        )
        
        # Track student states
        self.student_states = {}  # student_name -> state dict
        
        # Track session start time
        self.session_start = time.time()
        
    def _initialize_student_state(self, student_name: str) -> Dict:
        """Initialize tracking state for a student"""
        return {
            'suspicion_score': 0.0,
            'last_seen': time.time(),
            'absence_start': None,
            'last_behavior': None,
            'last_behavior_time': 0,
            'behavior_history': [],
            'current_behavior': None,  # Track current ongoing behavior
            'behavior_start_time': None  # When current behavior started
        }
    
    def _get_student_state(self, student_name: str) -> Dict:
        """Get or create student state"""
        if student_name not in self.student_states:
            self.student_states[student_name] = self._initialize_student_state(student_name)
        return self.student_states[student_name]
    
    def estimate_head_pose(self, frame: np.ndarray, face_box: tuple) -> Optional[Dict]:
        """
        Estimate head pose angles (yaw, pitch, roll)
        
        Args:
            frame: Input BGR image
            face_box: Face bounding box (x, y, w, h)
            
        Returns:
            Dict with 'yaw', 'pitch', 'roll' angles in degrees, or None if failed
        """
        x, y, w, h = face_box
        
        # Extract face region with some padding
        padding = 20
        x1 = max(0, x - padding)
        y1 = max(0, y - padding)
        x2 = min(frame.shape[1], x + w + padding)
        y2 = min(frame.shape[0], y + h + padding)
        
        face_region = frame[y1:y2, x1:x2]
        
        if face_region.size == 0:
            return None
        
        # Convert to RGB
        rgb_face = cv2.cvtColor(face_region, cv2.COLOR_BGR2RGB)
        
        # Process with Face Mesh
        results = self.face_mesh.process(rgb_face)
        
        if not results.multi_face_landmarks:
            return None
        
        # Get first face landmarks
        landmarks = results.multi_face_landmarks[0]
        
        # Extract key points for pose estimation
        h_face, w_face, _ = face_region.shape
        
        # Nose tip, chin, left eye, right eye, left mouth, right mouth
        points_2d = []
        points_3d = []
        
        # Key landmark indices
        key_points = [1, 33, 263, 61, 291, 199]  # Nose, left eye, right eye, left mouth, right mouth, chin
        
        for idx in key_points:
            lm = landmarks.landmark[idx]
            x_px = int(lm.x * w_face)
            y_px = int(lm.y * h_face)
            points_2d.append([x_px, y_px])
            points_3d.append([lm.x * w_face, lm.y * h_face, lm.z * 3000])
        
        points_2d = np.array(points_2d, dtype=np.float64)
        points_3d = np.array(points_3d, dtype=np.float64)
        
        # Camera matrix (approximate)
        focal_length = w_face
        center = (w_face / 2, h_face / 2)
        camera_matrix = np.array([
            [focal_length, 0, center[0]],
            [0, focal_length, center[1]],
            [0, 0, 1]
        ], dtype=np.float64)
        
        dist_coeffs = np.zeros((4, 1))
        
        # Solve PnP
        success, rotation_vec, translation_vec = cv2.solvePnP(
            points_3d, points_2d, camera_matrix, dist_coeffs
        )
        
        if not success:
            return None
        
        # Convert rotation vector to rotation matrix
        rotation_mat, _ = cv2.Rodrigues(rotation_vec)
        
        # Calculate Euler angles
        sy = np.sqrt(rotation_mat[0, 0] ** 2 + rotation_mat[1, 0] ** 2)
        
        pitch = np.arctan2(-rotation_mat[2, 0], sy) * 180 / np.pi
        yaw = np.arctan2(rotation_mat[1, 0], rotation_mat[0, 0]) * 180 / np.pi
        roll = np.arctan2(rotation_mat[2, 1], rotation_mat[2, 2]) * 180 / np.pi
        
        return {
            'yaw': yaw,
            'pitch': pitch,
            'roll': roll
        }
    
    def analyze_behavior(self, recognized_faces: List[Dict], frame: np.ndarray, 
                        current_time: float) -> Dict[str, List[Dict]]:
        """
        Analyze student behavior and detect violations
        
        Args:
            recognized_faces: List of recognized faces from FaceDetector
            frame: Current video frame
            current_time: Current timestamp
            
        Returns:
            Dict mapping student names to list of detected behaviors/violations
        """
        violations = {}
        
        # Track which students are currently visible
        visible_students = set()
        
        for face_data in recognized_faces:
            student_name = face_data['name']
            visible_students.add(student_name)
            
            state = self._get_student_state(student_name)
            state['last_seen'] = current_time
            state['absence_start'] = None  # Reset absence
            
            student_violations = []
            
            # Estimate head pose
            head_pose = self.estimate_head_pose(frame, face_data['box'])
            
            if head_pose:
                yaw = head_pose['yaw']
                pitch = head_pose['pitch']
                
                # Check for abnormal head movements
                behavior_detected = None
                severity = config.SEVERITY_LOW
                
                if abs(yaw) > config.HEAD_YAW_THRESHOLD:
                    if yaw > 0:
                        behavior_detected = 'head_turn_right'
                    else:
                        behavior_detected = 'head_turn_left'
                    severity = config.SEVERITY_MEDIUM
                
                elif pitch < -config.HEAD_PITCH_DOWN_THRESHOLD:
                    behavior_detected = 'head_down'
                    severity = config.SEVERITY_MEDIUM
                
                elif pitch > config.HEAD_PITCH_UP_THRESHOLD:
                    behavior_detected = 'head_up'
                    severity = config.SEVERITY_LOW
                
                # Log behavior if detected and sustained for 3+ seconds
                if behavior_detected:
                    # Check if this is the same behavior as before
                    if state['current_behavior'] == behavior_detected:
                        # Same behavior continuing - check duration
                        duration = current_time - state['behavior_start_time']
                        
                        # Only flag as violation if sustained for 3+ seconds
                        if duration >= 3.0:
                            time_since_last = current_time - state['last_behavior_time']
                            
                            # Log violation every 2 seconds while behavior continues
                            if time_since_last > config.BEHAVIOR_COOLDOWN:
                                student_violations.append({
                                    'type': behavior_detected,
                                    'severity': severity,
                                    'timestamp': current_time,
                                    'details': f"Yaw: {yaw:.1f}°, Pitch: {pitch:.1f}° (sustained {duration:.1f}s)"
                                })
                                
                                # Update suspicion score
                                state['suspicion_score'] += config.SUSPICION_WEIGHTS.get(behavior_detected, 0)
                                state['last_behavior'] = behavior_detected
                                state['last_behavior_time'] = current_time
                    else:
                        # New behavior detected - start tracking
                        state['current_behavior'] = behavior_detected
                        state['behavior_start_time'] = current_time
                else:
                    # Normal behavior - reset tracking and decay suspicion score
                    state['current_behavior'] = None
                    state['behavior_start_time'] = None
                    time_since_last = current_time - state['last_behavior_time']
                    decay = config.SUSPICION_DECAY_RATE * time_since_last
                    state['suspicion_score'] = max(0, state['suspicion_score'] - decay)
            
            # Cap suspicion score
            state['suspicion_score'] = min(state['suspicion_score'], config.MAX_SUSPICION_SCORE)
            
            if student_violations:
                violations[student_name] = student_violations
        
        # Check for absence (students not currently visible)
        for student_name, state in self.student_states.items():
            if student_name not in visible_students:
                # Student not visible
                if state['absence_start'] is None:
                    state['absence_start'] = current_time
                else:
                    absence_duration = current_time - state['absence_start']
                    
                    if absence_duration > config.ABSENCE_THRESHOLD:
                        # Log absence violation
                        time_since_last = current_time - state['last_behavior_time']
                        
                        if time_since_last > config.BEHAVIOR_COOLDOWN:
                            if student_name not in violations:
                                violations[student_name] = []
                            
                            violations[student_name].append({
                                'type': 'absence',
                                'severity': config.SEVERITY_HIGH,
                                'timestamp': current_time,
                                'details': f"Absent for {absence_duration:.1f}s"
                            })
                            
                            state['suspicion_score'] += config.SUSPICION_WEIGHTS['absence']
                            state['last_behavior_time'] = current_time
        
        # Check for multiple faces in same area (potential cheating)
        if len(recognized_faces) > 1:
            # Simple check: if faces are very close together
            for i, face1 in enumerate(recognized_faces):
                for face2 in recognized_faces[i+1:]:
                    x1, y1, w1, h1 = face1['box']
                    x2, y2, w2, h2 = face2['box']
                    
                    # Calculate distance between face centers
                    center1 = (x1 + w1/2, y1 + h1/2)
                    center2 = (x2 + w2/2, y2 + h2/2)
                    distance = np.sqrt((center1[0] - center2[0])**2 + (center1[1] - center2[1])**2)
                    
                    # If faces are very close (within 200 pixels), flag it
                    if distance < 200:
                        for face in [face1, face2]:
                            student_name = face['name']
                            if student_name not in violations:
                                violations[student_name] = []
                            
                            violations[student_name].append({
                                'type': 'multiple_faces',
                                'severity': config.SEVERITY_HIGH,
                                'timestamp': current_time,
                                'details': 'Multiple faces detected in close proximity'
                            })
                            
                            state = self._get_student_state(student_name)
                            state['suspicion_score'] += config.SUSPICION_WEIGHTS['multiple_faces']
        
        return violations
    
    def get_suspicion_score(self, student_name: str) -> float:
        """Get current suspicion score for a student"""
        if student_name in self.student_states:
            return self.student_states[student_name]['suspicion_score']
        return 0.0
    
    def reset_student(self, student_name: str):
        """Reset a student's state"""
        if student_name in self.student_states:
            self.student_states[student_name] = self._initialize_student_state(student_name)
    
    def __del__(self):
        """Cleanup resources"""
        if hasattr(self, 'face_mesh'):
            self.face_mesh.close()
