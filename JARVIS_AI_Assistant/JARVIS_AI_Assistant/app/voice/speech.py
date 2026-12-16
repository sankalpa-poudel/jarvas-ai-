import threading

class VoiceOutput:
    def __init__(self):
        self.engine = None
        try:
            import pyttsx3
            self.engine = pyttsx3.init()
            self.engine.setProperty("rate", 180)
        except Exception:
            self.engine = None

    def speak(self, text):
        if not self.engine or not text:
            return
        def worker():
            try:
                self.engine.say(text)
                self.engine.runAndWait()
            except Exception:
                pass
        threading.Thread(target=worker, daemon=True).start()

def listen_once():
    """Uses SpeechRecognition's Google Web Speech recognizer; internet is required."""
    import speech_recognition as sr
    recognizer = sr.Recognizer()
    with sr.Microphone() as source:
        recognizer.adjust_for_ambient_noise(source, duration=0.5)
        audio = recognizer.listen(source, timeout=5, phrase_time_limit=15)
    return recognizer.recognize_google(audio)
