"""
Vision Proctor - Main Application
Offline Exam Proctoring System using Computer Vision and AI
"""

import cv2
import time
import sys
import config
from modules import (
    FaceDetector,
    BehaviorMonitor,
    ObjectDetector,
    EventLogger,
    AttendanceTracker,
    UIOverlay
)


class VisionProctor:
    def __init__(self):
        """Initialize the Vision Proctor system"""
        print("=" * 80)
        print("VISION PROCTOR - Offline Exam Proctoring System")
        print("=" * 80)
        print("\nInitializing system components...")
        
        # Initialize modules
        print("  [1/6] Loading face detector...")
        self.face_detector = FaceDetector()
        
        print("  [2/6] Loading behavior monitor...")
        self.behavior_monitor = BehaviorMonitor()
        
        print("  [3/6] Loading object detector...")
        self.object_detector = ObjectDetector()
        
        print("  [4/6] Initializing event logger...")
        self.logger = EventLogger()
        
        print("  [5/6] Initializing attendance tracker...")
        self.attendance_tracker = AttendanceTracker(self.logger)
        
        print("  [6/6] Initializing UI overlay...")
        self.ui = UIOverlay()
        
        # System state
        self.running = False
        self.start_time = None
        self.frame_count = 0
        
        print("\n✓ System initialized successfully!")
        print("\nPress 'Q' or ESC to quit")
        print("Press 'R' to generate exam integrity report")
        print("=" * 80)
    
    def start_monitoring(self):
        """Start the exam monitoring session"""
        # Initialize camera
        print("\nOpening camera...")
        cap = cv2.VideoCapture(config.CAMERA_INDEX)
        cap.set(cv2.CAP_PROP_FRAME_WIDTH, config.CAMERA_WIDTH)
        cap.set(cv2.CAP_PROP_FRAME_HEIGHT, config.CAMERA_HEIGHT)
        cap.set(cv2.CAP_PROP_FPS, config.CAMERA_FPS)
        
        if not cap.isOpened():
            print("Error: Could not open camera")
            return
        
        print("✓ Camera opened successfully")
        print("\n" + "=" * 80)
        print("MONITORING SESSION STARTED")
        print("=" * 80 + "\n")
        
        self.running = True
        self.start_time = time.time()
        
        try:
            while self.running:
                ret, frame = cap.read()
                
                if not ret:
                    print("Error: Failed to read frame")
                    break
                
                self.frame_count += 1
                current_time = time.time()
                
                # Process frame
                self.process_frame(frame, current_time)
                
                # Display frame
                cv2.imshow(config.WINDOW_NAME, frame)
                
                # Handle keyboard input
                key = cv2.waitKey(1) & 0xFF
                
                if key == config.ESC_KEY or key == config.QUIT_KEY:
                    print("\nStopping monitoring session...")
                    self.running = False
                
                elif key == ord('r') or key == ord('R'):
                    print("\nGenerating exam integrity report...")
                    self.generate_report()
        
        except KeyboardInterrupt:
            print("\n\nMonitoring interrupted by user")
        
        finally:
            # Cleanup
            session_duration = time.time() - self.start_time
            
            cap.release()
            cv2.destroyAllWindows()
            
            print("\n" + "=" * 80)
            print("MONITORING SESSION ENDED")
            print("=" * 80)
            print(f"Duration: {session_duration/60:.1f} minutes")
            print(f"Frames processed: {self.frame_count}")
            
            # Generate final report
            print("\nGenerating final exam integrity report...")
            self.generate_report()
    
    def process_frame(self, frame, current_time):
        """
        Process a single frame
        
        Args:
            frame: Input video frame
            current_time: Current timestamp
        """
        # 1. Detect and recognize faces
        recognized_faces = self.face_detector.process_frame(frame)
        
        # 2. Update attendance
        self.attendance_tracker.update(recognized_faces, current_time)
        
        # 3. Analyze behavior
        violations = self.behavior_monitor.analyze_behavior(recognized_faces, frame, current_time)
        
        # 4. Detect mobile phones
        phones = self.object_detector.detect_phones(frame)
        
        # 5. Log violations
        self._log_violations(violations, current_time, frame)
        
        # 6. Handle mobile phone detections
        if phones:
            for phone in phones:
                # Log mobile phone violation for all visible students
                for face_data in recognized_faces:
                    student_name = face_data['name']
                    
                    self.logger.log_violation(
                        student_name=student_name,
                        event_type='mobile_detected',
                        severity=config.SEVERITY_CRITICAL,
                        details=f"Mobile phone detected (confidence: {phone['confidence']:.2f})",
                        frame=frame
                    )
                    
                    # Update suspicion score
                    state = self.behavior_monitor._get_student_state(student_name)
                    state['suspicion_score'] += config.SUSPICION_WEIGHTS['mobile_detected']
            
            # Add alert
            self.ui.add_alert("MOBILE PHONE DETECTED!", config.COLOR_VIOLATION, current_time)
        
        # 7. Draw UI overlays
        self._draw_ui(frame, recognized_faces, phones, current_time)
    
    def _log_violations(self, violations, current_time, frame):
        """Log detected violations"""
        for student_name, student_violations in violations.items():
            for violation in student_violations:
                self.logger.log_violation(
                    student_name=student_name,
                    event_type=violation['type'],
                    severity=violation['severity'],
                    details=violation['details'],
                    frame=frame if violation['severity'] in [config.SEVERITY_HIGH, config.SEVERITY_CRITICAL] else None
                )
                
                # Add alert for high severity violations
                if violation['severity'] in [config.SEVERITY_HIGH, config.SEVERITY_CRITICAL]:
                    alert_msg = f"{student_name}: {violation['type'].replace('_', ' ').title()}"
                    self.ui.add_alert(alert_msg, config.COLOR_WARNING, current_time)
    
    def _draw_ui(self, frame, recognized_faces, phones, current_time):
        """Draw all UI elements on frame"""
        # Draw face boxes
        for face_data in recognized_faces:
            self.ui.draw_face_box(frame, face_data)
        
        # Draw phone boxes
        for phone in phones:
            self.ui.draw_phone_box(frame, phone)
        
        # Prepare status data
        student_scores = {
            name: self.behavior_monitor.get_suspicion_score(name)
            for face in recognized_faces
            for name in [face['name']]
        }
        
        status_data = {
            'num_faces': len(recognized_faces),
            'attendance_marked': len(self.attendance_tracker.marked_students),
            'phones_detected': len(phones),
            'student_scores': student_scores
        }
        
        # Draw status panel
        self.ui.draw_status_panel(frame, status_data, current_time)
        
        # Draw instructions
        self.ui.draw_instructions(frame)
    
    def generate_report(self):
        """Generate and display exam integrity report"""
        session_duration = time.time() - self.start_time if self.start_time else 0
        
        report = self.logger.generate_report(
            self.behavior_monitor.student_states,
            session_duration
        )
        
        print("\n" + report)


def main():
    """Main entry point"""
    try:
        # Create and start the proctoring system
        proctor = VisionProctor()
        proctor.start_monitoring()
    
    except Exception as e:
        print(f"\nError: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()
