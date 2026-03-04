"""
Face Detection and Recognition Module (Windows-Compatible Version)
Uses MediaPipe for both detection and recognition (no dlib dependency)
"""

import cv2
import mediapipe as mp
import numpy as np
import pickle
import os
from typing import List, Tuple, Dict
import config


class FaceDetector:
    def __init__(self):
        """Initialize face detection and recognition components"""
        # MediaPipe Face Detection
        self.mp_face_detection = mp.solutions.face_detection
        self.face_detection = self.mp_face_detection.FaceDetection(
            min_detection_confidence=config.FACE_DETECTION_CONFIDENCE
        )
        
        # MediaPipe Face Mesh for feature extraction
        self.mp_face_mesh = mp.solutions.face_mesh
        self.face_mesh = self.mp_face_mesh.FaceMesh(
            static_image_mode=False,
            max_num_faces=10,
            min_detection_confidence=0.5
        )
        
        # Load registered students
        self.registered_students = self._load_registered_students()
        print(f"Loaded {len(self.registered_students)} registered students")
    
    def _load_registered_students(self) -> Dict[str, np.ndarray]:
        """Load all registered student face encodings from disk"""
        students = {}
        
        if not os.path.exists(config.REGISTERED_STUDENTS_DIR):
            return students
        
        for filename in os.listdir(config.REGISTERED_STUDENTS_DIR):
            if filename.endswith('.pkl'):
                filepath = os.path.join(config.REGISTERED_STUDENTS_DIR, filename)
                try:
                    with open(filepath, 'rb') as f:
                        data = pickle.load(f)
                        student_name = data['name']
                        encoding = data['encoding']
                        students[student_name] = encoding
                except Exception as e:
                    print(f"Error loading {filename}: {e}")
        
        return students
    
    def detect_faces(self, frame: np.ndarray) -> List[Tuple[int, int, int, int]]:
        """
        Detect faces in the frame using MediaPipe
        
        Args:
            frame: Input BGR image
            
        Returns:
            List of face bounding boxes as (x, y, w, h)
        """
        # Convert BGR to RGB
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        
        # Detect faces
        results = self.face_detection.process(rgb_frame)
        
        face_boxes = []
        if results.detections:
            h, w, _ = frame.shape
            for detection in results.detections:
                bbox = detection.location_data.relative_bounding_box
                x = int(bbox.xmin * w)
                y = int(bbox.ymin * h)
                width = int(bbox.width * w)
                height = int(bbox.height * h)
                
                # Ensure coordinates are within frame bounds
                x = max(0, x)
                y = max(0, y)
                width = min(width, w - x)
                height = min(height, h - y)
                
                face_boxes.append((x, y, width, height))
        
        return face_boxes
    
    def _extract_face_features(self, frame: np.ndarray, face_box: Tuple[int, int, int, int]) -> np.ndarray:
        """
        Extract face features using MediaPipe Face Mesh
        
        Args:
            frame: Input BGR image
            face_box: Face bounding box (x, y, w, h)
            
        Returns:
            Feature vector (numpy array)
        """
        x, y, w, h = face_box
        
        # Extract face region with padding
        padding = 20
        x1 = max(0, x - padding)
        y1 = max(0, y - padding)
        x2 = min(frame.shape[1], x + w + padding)
        y2 = min(frame.shape[0], y + h + padding)
        
        face_region = frame[y1:y2, x1:x2]
        
        if face_region.size == 0:
            return np.array([])
        
        # Convert to RGB
        rgb_face = cv2.cvtColor(face_region, cv2.COLOR_BGR2RGB)
        
        # Process with Face Mesh
        results = self.face_mesh.process(rgb_face)
        
        if not results.multi_face_landmarks:
            return np.array([])
        
        # Get first face landmarks
        landmarks = results.multi_face_landmarks[0]
        
        # Extract key landmark coordinates as features
        # Using a subset of landmarks for efficiency
        key_indices = [1, 33, 61, 199, 263, 291, 4, 5, 6, 168, 197, 195, 5, 4, 1, 0]
        features = []
        
        for idx in key_indices:
            if idx < len(landmarks.landmark):
                lm = landmarks.landmark[idx]
                features.extend([lm.x, lm.y, lm.z])
        
        return np.array(features)
    
    def recognize_faces(self, frame: np.ndarray, face_boxes: List[Tuple[int, int, int, int]]) -> List[Dict]:
        """
        Recognize faces by matching against registered students
        
        Args:
            frame: Input BGR image
            face_boxes: List of face bounding boxes from detect_faces()
            
        Returns:
            List of dicts containing face info
        """
        if not self.registered_students:
            # No registered students, return unknown for all faces
            return [
                {
                    'box': box,
                    'name': f'Unknown_{i+1}',
                    'recognized': False
                }
                for i, box in enumerate(face_boxes)
            ]
        
        recognized_faces = []
        
        for i, box in enumerate(face_boxes):
            name = f'Unknown_{i+1}'
            recognized = False
            
            # Extract features for this face
            features = self._extract_face_features(frame, box)
            
            if len(features) > 0:
                # Compare with registered students
                best_match_name = None
                best_match_distance = float('inf')
                
                for student_name, student_features in self.registered_students.items():
                    # Calculate Euclidean distance
                    if len(features) == len(student_features):
                        distance = np.linalg.norm(features - student_features)
                        
                        # Debug: Print distance for troubleshooting
                        print(f"Distance to {student_name}: {distance:.3f}")
                        
                        if distance < best_match_distance:
                            best_match_distance = distance
                            best_match_name = student_name
                
                # Use threshold for recognition
                # Higher threshold = more tolerant (better for different angles)
                # Lower threshold = stricter (less false positives)
                recognition_threshold = 2.5  # Significantly increased for better angle tolerance
                
                print(f"Best match: {best_match_name} with distance {best_match_distance:.3f} (threshold: {recognition_threshold})")
                
                if best_match_distance < recognition_threshold and best_match_name:
                    name = best_match_name
                    recognized = True
            
            recognized_faces.append({
                'box': box,
                'name': name,
                'recognized': recognized
            })
        
        return recognized_faces
    
    def process_frame(self, frame: np.ndarray) -> List[Dict]:
        """
        Complete face detection and recognition pipeline
        
        Args:
            frame: Input BGR image
            
        Returns:
            List of recognized faces with bounding boxes and names
        """
        # Detect faces
        face_boxes = self.detect_faces(frame)
        
        # Recognize faces
        recognized_faces = self.recognize_faces(frame, face_boxes)
        
        return recognized_faces
    
    def __del__(self):
        """Cleanup resources"""
        if hasattr(self, 'face_detection'):
            self.face_detection.close()
        if hasattr(self, 'face_mesh'):
            self.face_mesh.close()
