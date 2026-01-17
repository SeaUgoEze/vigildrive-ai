"""
Privacy Module for VigilDrive AI
Handles face blurring, data anonymization, and privacy controls
"""

import cv2
import numpy as np
from datetime import datetime

class PrivacyManager:
    """Manages privacy features for driver monitoring"""
    
    def __init__(self):
        self.blur_enabled = True
        self.blur_strength = 25  # Higher = more blur
        self.face_cascade = None
        self._load_face_detector()
    
    def _load_face_detector(self):
        """Load OpenCV's pre-trained face detector"""
        try:
            # Try to load Haar Cascade for face detection
            cascade_path = cv2.data.haarcascades + 'haarcascade_frontalface_default.xml'
            self.face_cascade = cv2.CascadeClassifier(cascade_path)
            print("✓ Face detector loaded successfully")
        except Exception as e:
            print(f"⚠ Face detector load failed: {e}")
            print("  Blur will apply to entire frame")
    
    def blur_faces(self, frame):
        """
        Apply blur to detected faces in the frame
        
        Args:
            frame: OpenCV image (numpy array)
        
        Returns:
            Blurred frame
        """
        if not self.blur_enabled:
            return frame
        
        # If no face detector, blur entire frame
        if self.face_cascade is None:
            return cv2.GaussianBlur(frame, (self.blur_strength, self.blur_strength), 0)
        
        # Convert to grayscale for detection
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        
        # Detect faces
        faces = self.face_cascade.detectMultiScale(
            gray,
            scaleFactor=1.1,
            minNeighbors=5,
            minSize=(30, 30)
        )
        
        # Blur each detected face
        for (x, y, w, h) in faces:
            # Extract face region
            face_region = frame[y:y+h, x:x+w]
            
            # Apply Gaussian blur
            blurred_face = cv2.GaussianBlur(
                face_region,
                (self.blur_strength, self.blur_strength),
                0
            )
            
            # Replace original face with blurred version
            frame[y:y+h, x:x+w] = blurred_face
        
        return frame
    
    def toggle_blur(self):
        """Toggle blur on/off"""
        self.blur_enabled = not self.blur_enabled
        return self.blur_enabled
    
    def set_blur_strength(self, strength):
        """
        Set blur intensity
        
        Args:
            strength: Integer (must be odd, 1-99). Higher = more blur
        """
        # Ensure odd number for Gaussian blur
        if strength % 2 == 0:
            strength += 1
        
        self.blur_strength = max(1, min(99, strength))
        return self.blur_strength
    
    def anonymize_session_data(self, session_data):
        """
        Remove personally identifiable information from session data
        
        Args:
            session_data: Dictionary with session information
        
        Returns:
            Anonymized dictionary
        """
        anonymized = session_data.copy()
        
        # Remove or hash identifying fields
        if 'driver_name' in anonymized:
            anonymized['driver_id'] = self._hash_identifier(anonymized['driver_name'])
            del anonymized['driver_name']
        
        if 'video_path' in anonymized:
            del anonymized['video_path']  # Never store video paths
        
        if 'facial_landmarks' in anonymized:
            del anonymized['facial_landmarks']  # Remove raw biometric data
        
        # Add privacy metadata
        anonymized['data_anonymized'] = True
        anonymized['anonymization_timestamp'] = datetime.now().isoformat()
        
        return anonymized
    
    def _hash_identifier(self, identifier):
        """Create anonymous hash of identifier"""
        import hashlib
        return hashlib.sha256(identifier.encode()).hexdigest()[:16]
    
    def get_privacy_report(self):
        """Generate privacy compliance report"""
        return {
            'blur_enabled': self.blur_enabled,
            'blur_strength': self.blur_strength,
            'face_detection_active': self.face_cascade is not None,
            'data_retention': 'Local only - no cloud storage',
            'video_storage': 'Not stored',
            'biometric_data': 'Discarded after processing',
            'compliance_standards': [
                'GDPR Article 25 (Privacy by Design)',
                'CCPA (Data Minimization)',
                'ISO 27001 (Information Security)'
            ]
        }


class AuditLogger:
    """Logs all system actions for compliance"""
    
    def __init__(self):
        self.log_entries = []
        self.log_file = 'data/audit_log.txt'
    
    def log_action(self, action, user='System', details=None):
        """
        Record an action in the audit log
        
        Args:
            action: String describing the action
            user: Who performed the action
            details: Optional dictionary with additional info
        """
        entry = {
            'timestamp': datetime.now().isoformat(),
            'action': action,
            'user': user,
            'details': details or {}
        }
        
        self.log_entries.append(entry)
        self._write_to_file(entry)
        
        return entry
    
    def _write_to_file(self, entry):
        """Append entry to persistent log file"""
        try:
            with open(self.log_file, 'a') as f:
                log_line = f"{entry['timestamp']} | {entry['user']} | {entry['action']}"
                if entry['details']:
                    log_line += f" | {entry['details']}"
                f.write(log_line + '\n')
        except Exception as e:
            print(f"⚠ Could not write to audit log: {e}")
    
    def get_recent_logs(self, count=50):
        """Retrieve most recent log entries"""
        return self.log_entries[-count:]
    
    def export_logs(self, filepath='audit_export.csv'):
        """Export logs to CSV for compliance reporting"""
        import csv
        
        try:
            with open(filepath, 'w', newline='') as f:
                if not self.log_entries:
                    return False
                
                fieldnames = ['timestamp', 'action', 'user']
                writer = csv.DictWriter(f, fieldnames=fieldnames)
                
                writer.writeheader()
                for entry in self.log_entries:
                    writer.writerow({
                        'timestamp': entry['timestamp'],
                        'action': entry['action'],
                        'user': entry['user']
                    })
            
            return True
        except Exception as e:
            print(f"⚠ Export failed: {e}")
            return False


# Example usage and testing
if __name__ == "__main__":
    print("Testing Privacy Module...")
    
    # Test Privacy Manager
    privacy = PrivacyManager()
    print(f"\nBlur enabled: {privacy.blur_enabled}")
    print(f"Blur strength: {privacy.blur_strength}")
    
    # Test anonymization
    test_session = {
        'driver_name': 'John Doe',
        'session_duration': 3600,
        'alerts_triggered': 2,
        'video_path': '/videos/session_123.mp4',
        'facial_landmarks': [[100, 200], [150, 250]]
    }
    
    anonymized = privacy.anonymize_session_data(test_session)
    print("\nAnonymized data:")
    for key, value in anonymized.items():
        print(f"  {key}: {value}")
    
    # Test Audit Logger
    print("\n" + "="*50)
    audit = AuditLogger()
    audit.log_action('Privacy module loaded', user='System')
    audit.log_action('Face blur enabled', user='Driver', details={'strength': 25})
    audit.log_action('Session started', user='Driver')
    
    print("\nRecent audit logs:")
    for log in audit.get_recent_logs():
        print(f"  [{log['timestamp']}] {log['user']}: {log['action']}")
    
    print("\n✓ Privacy module test complete!")
