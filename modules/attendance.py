"""
Attendance Tracking Module
Manages student attendance based on face detection duration
"""

import time
from typing import Dict, Set
import config


class AttendanceTracker:
    def __init__(self, logger):
        """
        Initialize attendance tracker
        
        Args:
            logger: EventLogger instance for marking attendance
        """
        self.logger = logger
        self.student_timers = {}  # student_name -> first_seen_time
        self.marked_students = set()  # Students whose attendance has been marked
    
    def update(self, recognized_faces: list, current_time: float):
        """
        Update attendance tracking based on currently visible faces
        
        Args:
            recognized_faces: List of recognized faces from FaceDetector
            current_time: Current timestamp
        """
        visible_students = set()
        
        for face_data in recognized_faces:
            student_name = face_data['name']
            
            # Only track recognized students (not Unknown)
            if not face_data['recognized']:
                continue
            
            visible_students.add(student_name)
            
            # Start timer if first time seeing this student
            if student_name not in self.student_timers:
                self.student_timers[student_name] = current_time
            
            # Check if attendance should be marked
            if student_name not in self.marked_students:
                time_visible = current_time - self.student_timers[student_name]
                
                if time_visible >= config.ATTENDANCE_DURATION:
                    # Mark attendance
                    self.logger.mark_attendance(student_name, 'Present')
                    self.marked_students.add(student_name)
        
        # Reset timers for students who are no longer visible
        students_to_reset = set(self.student_timers.keys()) - visible_students
        for student in students_to_reset:
            if student not in self.marked_students:
                # Only reset if attendance hasn't been marked yet
                del self.student_timers[student]
    
    def is_marked(self, student_name: str) -> bool:
        """Check if a student's attendance has been marked"""
        return student_name in self.marked_students
    
    def get_attendance_status(self) -> Dict[str, str]:
        """Get attendance status for all students"""
        status = {}
        for student in self.marked_students:
            status[student] = 'Present'
        return status
    
    def reset(self):
        """Reset all attendance tracking"""
        self.student_timers.clear()
        self.marked_students.clear()
