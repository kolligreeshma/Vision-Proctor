"""
Event Logging Module
Handles logging of violations, attendance, and report generation
"""

import csv
import os
import time
from datetime import datetime
from typing import Dict, List
import cv2
import pandas as pd
import config


class EventLogger:
    def __init__(self):
        """Initialize event logger"""
        self.violation_log = []
        self.attendance_log = {}
        
        # Create log files with headers if they don't exist
        self._initialize_log_files()
    
    def _initialize_log_files(self):
        """Create log files with headers"""
        # Violation log
        if not os.path.exists(config.VIOLATION_LOG_FILE):
            with open(config.VIOLATION_LOG_FILE, 'w', newline='') as f:
                writer = csv.writer(f)
                writer.writerow(['Timestamp', 'DateTime', 'Student', 'Event Type', 'Severity', 'Details', 'Snapshot'])
        
        # Attendance log
        if not os.path.exists(config.ATTENDANCE_LOG_FILE):
            with open(config.ATTENDANCE_LOG_FILE, 'w', newline='') as f:
                writer = csv.writer(f)
                writer.writerow(['Student', 'Status', 'Timestamp', 'DateTime'])
    
    def log_violation(self, student_name: str, event_type: str, severity: str, 
                     details: str = '', frame: object = None):
        """
        Log a violation event
        
        Args:
            student_name: Name of the student
            event_type: Type of violation
            severity: Severity level
            details: Additional details
            frame: Optional frame to save as snapshot
        """
        timestamp = time.time()
        dt_string = datetime.fromtimestamp(timestamp).strftime('%Y-%m-%d %H:%M:%S')
        
        snapshot_path = ''
        
        # Save frame snapshot for critical violations
        if frame is not None and severity in [config.SEVERITY_HIGH, config.SEVERITY_CRITICAL]:
            snapshot_filename = f"{student_name}_{event_type}_{int(timestamp)}.jpg"
            snapshot_path = os.path.join(config.SNAPSHOTS_DIR, snapshot_filename)
            cv2.imwrite(snapshot_path, frame)
        
        # Add to in-memory log
        self.violation_log.append({
            'timestamp': timestamp,
            'datetime': dt_string,
            'student': student_name,
            'event_type': event_type,
            'severity': severity,
            'details': details,
            'snapshot': snapshot_path
        })
        
        # Write to CSV
        with open(config.VIOLATION_LOG_FILE, 'a', newline='') as f:
            writer = csv.writer(f)
            writer.writerow([timestamp, dt_string, student_name, event_type, severity, details, snapshot_path])
    
    def mark_attendance(self, student_name: str, status: str = 'Present'):
        """
        Mark student attendance
        
        Args:
            student_name: Name of the student
            status: Attendance status (Present/Absent)
        """
        if student_name not in self.attendance_log:
            timestamp = time.time()
            dt_string = datetime.fromtimestamp(timestamp).strftime('%Y-%m-%d %H:%M:%S')
            
            self.attendance_log[student_name] = {
                'status': status,
                'timestamp': timestamp,
                'datetime': dt_string
            }
            
            # Write to CSV
            with open(config.ATTENDANCE_LOG_FILE, 'a', newline='') as f:
                writer = csv.writer(f)
                writer.writerow([student_name, status, timestamp, dt_string])
            
            print(f"✓ Attendance marked for {student_name}")
    
    def generate_report(self, student_states: Dict, session_duration: float):
        """
        Generate exam integrity report
        
        Args:
            student_states: Dict of student states from BehaviorMonitor
            session_duration: Total exam duration in seconds
        """
        report_lines = []
        
        report_lines.append("=" * 80)
        report_lines.append("EXAM INTEGRITY REPORT")
        report_lines.append("=" * 80)
        report_lines.append(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        report_lines.append(f"Session Duration: {session_duration/60:.1f} minutes")
        report_lines.append("")
        
        # Attendance Summary
        report_lines.append("-" * 80)
        report_lines.append("ATTENDANCE SUMMARY")
        report_lines.append("-" * 80)
        
        if self.attendance_log:
            for student, data in self.attendance_log.items():
                report_lines.append(f"  {student}: {data['status']} at {data['datetime']}")
        else:
            report_lines.append("  No attendance recorded")
        
        report_lines.append("")
        
        # Violation Summary
        report_lines.append("-" * 80)
        report_lines.append("VIOLATION SUMMARY")
        report_lines.append("-" * 80)
        
        if self.violation_log:
            # Count violations by student
            violation_counts = {}
            for violation in self.violation_log:
                student = violation['student']
                if student not in violation_counts:
                    violation_counts[student] = {
                        'total': 0,
                        'by_type': {},
                        'by_severity': {
                            config.SEVERITY_LOW: 0,
                            config.SEVERITY_MEDIUM: 0,
                            config.SEVERITY_HIGH: 0,
                            config.SEVERITY_CRITICAL: 0
                        }
                    }
                
                violation_counts[student]['total'] += 1
                
                event_type = violation['event_type']
                violation_counts[student]['by_type'][event_type] = \
                    violation_counts[student]['by_type'].get(event_type, 0) + 1
                
                severity = violation['severity']
                violation_counts[student]['by_severity'][severity] += 1
            
            for student, counts in violation_counts.items():
                report_lines.append(f"\n  Student: {student}")
                report_lines.append(f"    Total Violations: {counts['total']}")
                report_lines.append(f"    Suspicion Score: {student_states.get(student, {}).get('suspicion_score', 0):.1f}")
                
                report_lines.append(f"    By Type:")
                for event_type, count in counts['by_type'].items():
                    report_lines.append(f"      - {event_type}: {count}")
                
                report_lines.append(f"    By Severity:")
                for severity, count in counts['by_severity'].items():
                    if count > 0:
                        report_lines.append(f"      - {severity}: {count}")
        else:
            report_lines.append("  No violations recorded")
        
        report_lines.append("")
        
        # Detailed Violation Log
        report_lines.append("-" * 80)
        report_lines.append("DETAILED VIOLATION LOG")
        report_lines.append("-" * 80)
        
        if self.violation_log:
            for violation in self.violation_log:
                report_lines.append(f"\n  [{violation['datetime']}] {violation['student']}")
                report_lines.append(f"    Type: {violation['event_type']}")
                report_lines.append(f"    Severity: {violation['severity']}")
                if violation['details']:
                    report_lines.append(f"    Details: {violation['details']}")
                if violation['snapshot']:
                    report_lines.append(f"    Snapshot: {violation['snapshot']}")
        
        report_lines.append("")
        report_lines.append("=" * 80)
        report_lines.append("END OF REPORT")
        report_lines.append("=" * 80)
        
        # Write report to file
        report_content = '\n'.join(report_lines)
        
        with open(config.REPORT_FILE, 'w') as f:
            f.write(report_content)
        
        print(f"\n✓ Exam integrity report generated: {config.REPORT_FILE}")
        
        return report_content
    
    def get_violation_count(self, student_name: str = None) -> int:
        """Get total violation count for a student or all students"""
        if student_name:
            return sum(1 for v in self.violation_log if v['student'] == student_name)
        return len(self.violation_log)
