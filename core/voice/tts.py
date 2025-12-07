import pyttsx3
from config import settings

class OfflineTTS:
    def __init__(self):
        self.engine = pyttsx3.init()
        self.engine.setProperty('rate', settings.TTS_RATE)
        self.engine.setProperty('volume', settings.TTS_VOLUME)
        voices = self.engine.getProperty('voices')
        if len(voices) > settings.FEMALE_VOICE_ID:
            self.engine.setProperty('voice', voices[settings.FEMALE_VOICE_ID].id)

    def speak(self, text):
        self.engine.say(text)
        self.engine.runAndWait()
