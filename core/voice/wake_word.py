import pvporcupine
import pyaudio
import struct
from config import settings, constants

class WakeWordDetector:
    def __init__(self):
        self.porcupine = pvporcupine.create(
            access_key=settings.PICOVOICE_ACCESS_KEY,
            keyword_paths=[str(path) for path in settings.WAKE_WORD_MODELS],
            sensitivities=[settings.SENSITIVITY] * len(settings.WAKE_WORD_MODELS)
        )
        self.pa = pyaudio.PyAudio()
        self.stream = self.pa.open(
            rate=self.porcupine.sample_rate,
            channels=1,
            format=pyaudio.paInt16,
            input=True,
            frames_per_buffer=self.porcupine.frame_length
        )

    def listen_for_wake_word(self):
        print("Listening for wake word...")
        while True:
            pcm = self.stream.read(self.porcupine.frame_length, exception_on_overflow=False)
            pcm = struct.unpack_from("h" * self.porcupine.frame_length, pcm)
            result = self.porcupine.process(pcm)
            if result >= 0:
                print("Wake word detected!")
                return True
