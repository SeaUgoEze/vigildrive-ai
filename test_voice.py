import pyttsx3

print("Initializing text-to-speech...")
engine = pyttsx3.init()

print("Setting properties...")
engine.setProperty('rate', 150)
engine.setProperty('volume', 1.0)

print("Speaking...")
engine.say("This is a test. Can you hear me?")
engine.runAndWait()

print("✅ Voice test complete!")