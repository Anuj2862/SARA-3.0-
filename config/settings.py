import os
from pathlib import Path

# Base directory and paths
BASE_DIR = Path(__file__).parent.parent
MODELS_DIR = BASE_DIR / "models"

# Emotion detection settings
EMOTION_MODEL_PATH = MODELS_DIR / "emotion_model.hdf5"
FACE_DETECTION_CONFIDENCE = 0.5

# Camera settings
CAMERA_INDEX = 0
FRAME_WIDTH = 640
FRAME_HEIGHT = 480
FPS = 30

# Voice processing settings
WHISPER_MODEL_SIZE = "base"  # Options: tiny, base, small, medium
VOSK_MODEL_PATH = MODELS_DIR / "vosk-model-small-en-us"
USE_WHISPER = True  # Set to False to use Vosk instead

# Voice synthesis settings
TTS_RATE = 170
TTS_VOLUME = 1.0
FEMALE_VOICE_ID = 1  # May vary by system

# Wake word detection
PICOVOICE_ACCESS_KEY = os.getenv("PICOVOICE_KEY", "")
SENSITIVITY = 0.7

# Database settings
DATABASE_URL = f"sqlite:///{BASE_DIR / 'sara.db'}"

# UI settings
UI_THEME = "light"  # Options: light, dark
UI_PRIMARY_COLOR = "#3B82F6"  # Blue
UI_ACCENT_COLOR = "#10B981"   # Green
UI_BACKGROUND = "#F0F4F8"     # Light gray

# Calendar settings
GOOGLE_CREDENTIALS_PATH = BASE_DIR / "config" / "credentials.json"
CALENDAR_CACHE_DAYS = 7  # How many days of events to cache locally
