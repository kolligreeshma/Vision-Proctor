"""
UI Overlay Module
Handles visual overlays, status panels, and on-screen alerts
"""

import cv2
import numpy as np
from typing import List, Dict
import config


class UIOverlay:
    def __init__(self):
        """Initialize UI overlay"""
        self.alert_messages = []  # List of (message, color, timestamp)
        self.alert_duration = 3.0  # seconds
    
    def draw_face_box(self, frame: np.ndarray, face_data: Dict, color: tuple = None):
        """
        Draw bounding box around detected face
        
        Args:
            frame: Input frame to draw on
            face_data: Face data dict from FaceDetector
            color: Optional color override
        """
        x, y, w, h = face_data['box']
        name = face_data['name']
        recognized = face_data['recognized']
        
        # Choose color based on recognition status
        if color is None:
            color = config.COLOR_NORMAL if recognized else config.COLOR_WARNING
        
        # Draw rectangle
        cv2.rectangle(frame, (x, y), (x + w, y + h), color, 2)
        
        # Draw name label
        label = name
        label_size, _ = cv2.getTextSize(label, config.FONT, config.FONT_SCALE, config.FONT_THICKNESS)
        
        # Background for text
        cv2.rectangle(frame, (x, y - label_size[1] - 10), (x + label_size[0], y), color, -1)
        
        # Text
        cv2.putText(frame, label, (x, y - 5), config.FONT, config.FONT_SCALE, 
                   (255, 255, 255), config.FONT_THICKNESS)
    
    def draw_phone_box(self, frame: np.ndarray, phone_data: Dict):
        """
        Draw bounding box around detected phone
        
        Args:
            frame: Input frame to draw on
            phone_data: Phone detection data from ObjectDetector
        """
        x, y, w, h = phone_data['box']
        confidence = phone_data['confidence']
        
        # Draw red rectangle for phone
        cv2.rectangle(frame, (x, y), (x + w, y + h), config.COLOR_VIOLATION, 3)
        
        # Draw label
        label = f"MOBILE PHONE {confidence:.2f}"
        label_size, _ = cv2.getTextSize(label, config.FONT, config.FONT_SCALE, config.FONT_THICKNESS)
        
        cv2.rectangle(frame, (x, y - label_size[1] - 10), (x + label_size[0] + 10, y), 
                     config.COLOR_VIOLATION, -1)
        cv2.putText(frame, label, (x + 5, y - 5), config.FONT, config.FONT_SCALE, 
                   (255, 255, 255), config.FONT_THICKNESS)
    
    def draw_status_panel(self, frame: np.ndarray, status_data: Dict, current_time: float):
        """
        Draw status panel with system information
        
        Args:
            frame: Input frame to draw on
            status_data: Dict containing status information
            current_time: Current timestamp
        """
        h, w, _ = frame.shape
        
        # Create semi-transparent overlay
        overlay = frame.copy()
        panel_height = 350
        cv2.rectangle(overlay, (0, 0), (config.STATUS_PANEL_WIDTH, panel_height), 
                     (0, 0, 0), -1)
        cv2.addWeighted(overlay, 0.7, frame, 0.3, 0, frame)
        
        y = config.STATUS_PANEL_Y
        x = config.STATUS_PANEL_X
        
        # Title
        cv2.putText(frame, "VISION PROCTOR", (x, y), config.FONT, 0.7, 
                   config.COLOR_INFO, 2)
        y += config.LINE_HEIGHT
        
        # Separator
        cv2.line(frame, (x, y), (config.STATUS_PANEL_WIDTH - 10, y), config.COLOR_INFO, 1)
        y += config.LINE_HEIGHT
        
        # Face detection status
        num_faces = status_data.get('num_faces', 0)
        face_color = config.COLOR_NORMAL if num_faces > 0 else config.COLOR_WARNING
        cv2.putText(frame, f"Faces Detected: {num_faces}", (x, y), config.FONT, 
                   config.FONT_SCALE, face_color, 1)
        y += config.LINE_HEIGHT
        
        # Attendance status
        attendance_marked = status_data.get('attendance_marked', 0)
        cv2.putText(frame, f"Attendance: {attendance_marked} marked", (x, y), config.FONT, 
                   config.FONT_SCALE, config.COLOR_INFO, 1)
        y += config.LINE_HEIGHT
        
        # Mobile detection status
        phones_detected = status_data.get('phones_detected', 0)
        phone_color = config.COLOR_VIOLATION if phones_detected > 0 else config.COLOR_NORMAL
        phone_status = "DETECTED!" if phones_detected > 0 else "None"
        cv2.putText(frame, f"Mobile Phones: {phone_status}", (x, y), config.FONT, 
                   config.FONT_SCALE, phone_color, 2 if phones_detected > 0 else 1)
        y += config.LINE_HEIGHT
        
        # Separator
        y += 10
        cv2.line(frame, (x, y), (config.STATUS_PANEL_WIDTH - 10, y), config.COLOR_INFO, 1)
        y += config.LINE_HEIGHT
        
        # Student suspicion scores
        cv2.putText(frame, "Suspicion Scores:", (x, y), config.FONT, config.FONT_SCALE, 
                   config.COLOR_INFO, 1)
        y += config.LINE_HEIGHT
        
        student_scores = status_data.get('student_scores', {})
        if student_scores:
            for student, score in student_scores.items():
                # Color based on score
                if score >= 70:
                    score_color = config.COLOR_VIOLATION
                elif score >= 40:
                    score_color = config.COLOR_WARNING
                else:
                    score_color = config.COLOR_NORMAL
                
                # Truncate long names
                display_name = student[:15] + "..." if len(student) > 15 else student
                cv2.putText(frame, f"  {display_name}: {score:.0f}", (x, y), config.FONT, 
                           0.5, score_color, 1)
                y += 25
        else:
            cv2.putText(frame, "  No students detected", (x, y), config.FONT, 0.5, 
                       config.COLOR_WARNING, 1)
        
        # Draw alerts
        self._draw_alerts(frame, current_time)
    
    def _draw_alerts(self, frame: np.ndarray, current_time: float):
        """Draw alert messages on screen"""
        h, w, _ = frame.shape
        
        # Remove expired alerts
        self.alert_messages = [
            (msg, color, timestamp) for msg, color, timestamp in self.alert_messages
            if current_time - timestamp < self.alert_duration
        ]
        
        # Draw active alerts
        y_offset = h - 50
        for msg, color, timestamp in reversed(self.alert_messages):
            # Calculate fade based on age
            age = current_time - timestamp
            alpha = 1.0 - (age / self.alert_duration)
            
            # Draw alert box
            text_size, _ = cv2.getTextSize(msg, config.FONT, 0.7, 2)
            box_w = text_size[0] + 40
            box_h = text_size[1] + 20
            
            x_center = w // 2
            box_x = x_center - box_w // 2
            
            overlay = frame.copy()
            cv2.rectangle(overlay, (box_x, y_offset - box_h), (box_x + box_w, y_offset), 
                         color, -1)
            cv2.addWeighted(overlay, alpha * 0.8, frame, 1 - alpha * 0.8, 0, frame)
            
            # Draw text
            text_x = box_x + 20
            text_y = y_offset - 10
            cv2.putText(frame, msg, (text_x, text_y), config.FONT, 0.7, (255, 255, 255), 2)
            
            y_offset -= (box_h + 10)
    
    def add_alert(self, message: str, color: tuple, current_time: float):
        """
        Add an alert message to display
        
        Args:
            message: Alert message text
            color: Alert color (BGR)
            current_time: Current timestamp
        """
        self.alert_messages.append((message, color, current_time))
    
    def draw_violation_indicator(self, frame: np.ndarray, student_name: str, 
                                 violation_type: str, face_box: tuple):
        """
        Draw violation indicator near student's face
        
        Args:
            frame: Input frame
            student_name: Student name
            violation_type: Type of violation
            face_box: Face bounding box (x, y, w, h)
        """
        x, y, w, h = face_box
        
        # Draw warning icon (exclamation mark)
        icon_x = x + w + 10
        icon_y = y + h // 2
        
        cv2.circle(frame, (icon_x, icon_y), 15, config.COLOR_VIOLATION, -1)
        cv2.putText(frame, "!", (icon_x - 5, icon_y + 8), config.FONT, 0.8, 
                   (255, 255, 255), 2)
    
    def draw_instructions(self, frame: np.ndarray):
        """Draw usage instructions on frame"""
        h, w, _ = frame.shape
        
        instructions = [
            "Press 'Q' or ESC to quit",
            "Press 'R' to generate report"
        ]
        
        y = h - 60
        for instruction in reversed(instructions):
            cv2.putText(frame, instruction, (w - 300, y), config.FONT, 0.5, 
                       config.COLOR_INFO, 1)
            y += 25
