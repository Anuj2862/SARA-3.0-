import os
import sys
import queue
import tempfile
import sounddevice as sd
import numpy as np

sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(__file__))))
from config import settings

class OfflineSpeechRecognizer:
    def __init__(self):
        if settings.USE_WHISPER:
            import whisper
            self.model = whisper.load_model(settings.WHISPER_MODEL_SIZE)
        else:
            from vosk import Model, KaldiRecognizer
            self.model = Model(str(settings.VOSK_MODEL_PATH))

    def record_audio(self, duration=5, fs=16000):
        print("Recording...")
        audio = sd.rec(int(duration * fs), samplerate=fs, channels=1, dtype='int16')
        sd.wait()
        return np.squeeze(audio)

    def recognize(self, duration=5):
        audio = self.record_audio(duration)
        if settings.USE_WHISPER:
            import whisper
            with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as f:
                from scipy.io.wavfile import write
                write(f.name, 16000, audio)
                result = self.model.transcribe(f.name)
                os.unlink(f.name)
                return result["text"]
        else:
            from vosk import KaldiRecognizer
            import json
            rec = KaldiRecognizer(self.model, 16000)
            rec.AcceptWaveform(audio.tobytes())
            result = json.loads(rec.Result())
            return result.get("text", "")
