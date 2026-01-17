"""
Alert System for VigilDrive AI - Simplified Version with Beeps
"""

from datetime import datetime, timedelta
import threading
import sys
import time

# Try to import winsound for Windows alerts (loudest on Windows)
try:
    import winsound
    WINSOUND_AVAILABLE = True
except ImportError:
    WINSOUND_AVAILABLE = False

# Try to import pyttsx3 for voice alerts
try:
    import pyttsx3
    PYTTSX3_AVAILABLE = True
except ImportError:
    PYTTSX3_AVAILABLE = False

class AlertManager:
    def __init__(self):
        self.last_alert_time = None
        self.alert_count = 0
        self.alert_cooldown = 5
        print("✅ Alert system initialized (beep mode)")
    
    def trigger_alert(self, level, reason="", metrics=None):
        """Trigger alert with beep sounds and voice"""
        now = datetime.now()
        
        # Cooldown
        if self.last_alert_time and level != "HIGH":
            time_since_last = (now - self.last_alert_time).total_seconds()
            if time_since_last < self.alert_cooldown:
                return False
        
        if level == "LOW":
            return False
        
        # Visual alert
        self.visual_alert(level, reason, metrics)
        
        # Beep alert
        if level == "MEDIUM":
            self.beep_alert(2)  # 2 beeps
        elif level == "HIGH":
            self.beep_alert(5)  # 5 urgent beeps
            # Voice alert for HIGH level
            self.voice_alert("You appear fatigued. Please pull over.")
        
        self.last_alert_time = now
        self.alert_count += 1
        return True
    
    def visual_alert(self, level, reason="", metrics=None):
        """Print visual alert"""
        print(f"\n{'='*60}")
        print(f"🚨 ALERT LEVEL: {level}")
        if reason:
            print(f"📋 Reason: {reason}")
        if metrics:
            print(f"📊 Metrics:")
            for key, value in metrics.items():
                print(f"   {key}: {value}")
        print(f"{'='*60}\n")
    
    def voice_alert(self, message):
        """Play voice alert using pyttsx3"""
        def speak():
            try:
                if PYTTSX3_AVAILABLE:
                    engine = pyttsx3.init()
                    engine.setProperty('rate', 150)  # Slightly slower for clarity
                    engine.setProperty('volume', 1.0)  # Max volume
                    print(f"🔊 Voice Alert: {message}")
                    engine.say(message)
                    engine.runAndWait()
                else:
                    print(f"🔊 [Voice Alert would say]: {message}")
            except Exception as e:
                print(f"Error playing voice alert: {e}")
        
        thread = threading.Thread(target=speak)
        thread.daemon = True
        thread.start()
    
    def beep_alert(self, count):
        """Play system beeps - uses winsound on Windows for loudness"""
        def beep():
            try:
                if WINSOUND_AVAILABLE:
                    # Windows beep is MUCH louder
                    for i in range(count):
                        # winsound.Beep(frequency, duration_ms)
                        # Use high frequency (1000 Hz) for alertness
                        winsound.Beep(1000, 500)  # 1000 Hz, 500ms duration
                        time.sleep(0.2)  # 200ms pause between beeps
                else:
                    # Fallback to system bell
                    for i in range(count):
                        print('\a', end='', flush=True)  # System beep
                        time.sleep(0.3)
            except Exception as e:
                print(f"Error playing alert sound: {e}")
        
        thread = threading.Thread(target=beep)
        thread.daemon = True
        thread.start()


# Test
if __name__ == "__main__":
    print("Testing Alert Manager (Beep Version)...")
    manager = AlertManager()
    
    print("\n1. Testing LOW alert (should not trigger)")
    manager.trigger_alert("LOW", "Normal state")
    
    print("\n2. Testing MEDIUM alert (2 beeps)")
    manager.trigger_alert("MEDIUM", "Reduced blink rate", {"blink_rate": 8})
    
    import time
    time.sleep(3)
    
    print("\n3. Testing HIGH alert (5 beeps)")
    manager.trigger_alert("HIGH", "Eyes closed >2 seconds", {"eye_closed_duration": 2.5})
    
    time.sleep(2)
    print("\n✅ Test complete!")