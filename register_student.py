"""
Student Registration Script (Windows-Compatible Version)
Uses MediaPipe for face feature extraction
"""

import cv2
import mediapipe as mp
import pickle
import numpy as np
import os
import sys
import config


def extract_face_features(frame, face_box):
    """Extract face features using MediaPipe Face Mesh"""
    mp_face_mesh = mp.solutions.face_mesh
    face_mesh = face_mesh = mp_face_mesh.FaceMesh(
        static_image_mode=True,
        max_num_faces=1,
        min_detection_confidence=0.5
    )
    
    x, y, w, h = face_box
    
    # Extract face region with padding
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
    results = face_mesh.process(rgb_face)
    
    face_mesh.close()
    
    if not results.multi_face_landmarks:
        return None
    
    # Get first face landmarks
    landmarks = results.multi_face_landmarks[0]
    
    # Extract key landmark coordinates as features
    key_indices = [1, 33, 61, 199, 263, 291, 4, 5, 6, 168, 197, 195, 5, 4, 1, 0]
    features = []
    
    for idx in key_indices:
        if idx < len(landmarks.landmark):
            lm = landmarks.landmark[idx]
            features.extend([lm.x, lm.y, lm.z])
    
    return np.array(features)


def register_student():
    """Register a new student by capturing their face from multiple angles"""
    print("=" * 60)
    print("VISION PROCTOR - Student Registration")
    print("=" * 60)
    
    # Get student information
    student_name = input("\nEnter student name: ").strip()
    
    if not student_name:
        print("Error: Student name cannot be empty")
        return
    
    # Check if student already exists
    student_file = os.path.join(config.REGISTERED_STUDENTS_DIR, f"{student_name}.pkl")
    if os.path.exists(student_file):
        overwrite = input(f"Student '{student_name}' already registered. Overwrite? (y/n): ")
        if overwrite.lower() != 'y':
            print("Registration cancelled")
            return
    
    print(f"\nRegistering student: {student_name}")
    print("\nYou will be asked to capture your face from 3 different angles:")
    print("  1. Looking straight at the camera (FRONT)")
    print("  2. Looking slightly to your LEFT")
    print("  3. Looking slightly to your RIGHT")
    print("\nPress SPACE to capture each angle")
    print("Press ESC to cancel")
    
    input("\nPress ENTER to start...")
    
    # Initialize camera
    cap = cv2.VideoCapture(config.CAMERA_INDEX)
    cap.set(cv2.CAP_PROP_FRAME_WIDTH, config.CAMERA_WIDTH)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, config.CAMERA_HEIGHT)
    
    if not cap.isOpened():
        print("Error: Could not open camera")
        return
    
    # Initialize MediaPipe Face Detection
    mp_face_detection = mp.solutions.face_detection
    face_detection = mp_face_detection.FaceDetection(min_detection_confidence=0.5)
    
    # Capture 3 angles
    angles = [
        ("FRONT - Look straight at camera", "front"),
        ("LEFT - Turn your head slightly LEFT", "left"),
        ("RIGHT - Turn your head slightly RIGHT", "right")
    ]
    
    captured_features = []
    captured_frames = []
    
    for instruction, angle_name in angles:
        print(f"\n{instruction}")
        print("Position your face and press SPACE to capture...")
        
        face_features = None
        captured_frame = None
        
        while True:
            ret, frame = cap.read()
            
            if not ret:
                print("Error: Failed to read frame")
                break
            
            # Display frame
            display_frame = frame.copy()
            h, w, _ = display_frame.shape
            
            # Draw instruction box at top
            cv2.rectangle(display_frame, (0, 0), (w, 100), (0, 0, 0), -1)
            cv2.putText(display_frame, instruction, (20, 40), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 255, 0), 2)
            cv2.putText(display_frame, "Press SPACE to capture | ESC to cancel", (20, 75), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 1)
            
            # Detect faces in current frame
            rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            results = face_detection.process(rgb_frame)
            
            face_count = 0
            face_boxes = []
            
            if results.detections:
                for detection in results.detections:
                    bbox = detection.location_data.relative_bounding_box
                    x = int(bbox.xmin * w)
                    y = int(bbox.ymin * h)
                    width = int(bbox.width * w)
                    height = int(bbox.height * h)
                    
                    x = max(0, x)
                    y = max(0, y)
                    
                    cv2.rectangle(display_frame, (x, y), (x + width, y + height), (0, 255, 0), 2)
                    face_boxes.append((x, y, width, height))
                    face_count += 1
            
            # Show face count
            status_color = (0, 255, 0) if face_count == 1 else (0, 165, 255)
            cv2.putText(display_frame, f"Faces: {face_count}", (20, h - 20), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.7, status_color, 2)
            
            cv2.imshow("Student Registration", display_frame)
            
            key = cv2.waitKey(1) & 0xFF
            
            if key == 27:  # ESC
                print("\nRegistration cancelled")
                cap.release()
                face_detection.close()
                cv2.destroyAllWindows()
                return
            
            elif key == 32:  # SPACE
                if face_count == 0:
                    print("No face detected! Please position your face in the frame.")
                    continue
                
                if face_count > 1:
                    print("Multiple faces detected! Please ensure only one person is in frame.")
                    continue
                
                print(f"Capturing {angle_name} angle...")
                
                # Extract features
                features = extract_face_features(frame, face_boxes[0])
                
                if features is not None and len(features) > 0:
                    face_features = features
                    captured_frame = frame.copy()
                    captured_features.append(features)
                    captured_frames.append((captured_frame, angle_name))
                    print(f"✓ {angle_name.upper()} angle captured successfully!")
                    break
                else:
                    print("Error: Could not extract face features. Please try again.")
    
    cap.release()
    face_detection.close()
    cv2.destroyAllWindows()
    
    if len(captured_features) == 3:
        # Average the feature vectors from all angles for more robust recognition
        averaged_features = np.mean(captured_features, axis=0)
        
        # Save face encoding
        data = {
            'name': student_name,
            'encoding': averaged_features,
            'angles': {
                'front': captured_features[0],
                'left': captured_features[1],
                'right': captured_features[2]
            }
        }
        
        with open(student_file, 'wb') as f:
            pickle.dump(data, f)
        
        # Save reference images
        for frame, angle_name in captured_frames:
            image_file = os.path.join(config.REGISTERED_STUDENTS_DIR, f"{student_name}_{angle_name}.jpg")
            cv2.imwrite(image_file, frame)
        
        print(f"\n{'='*60}")
        print("✓ Student registered successfully!")
        print(f"{'='*60}")
        print(f"  - Name: {student_name}")
        print(f"  - Encoding saved: {student_file}")
        print(f"  - Images saved:")
        for _, angle_name in captured_frames:
            print(f"    • {student_name}_{angle_name}.jpg")
        print(f"{'='*60}")
    else:
        print("\nRegistration failed - not all angles captured")


if __name__ == "__main__":
    try:
        register_student()
    except KeyboardInterrupt:
        print("\n\nRegistration interrupted by user")
    except Exception as e:
        print(f"\nError during registration: {e}")
        import traceback
        traceback.print_exc()

