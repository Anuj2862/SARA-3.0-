import cv2
import numpy as np
from deepface import DeepFace
from tensorflow.keras.models import load_model
from collections import deque
import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(__file__))))
from config import settings, constants


class AdvancedEmotionFilter:
    def __init__(self, alpha=0.95, hysteresis=0.10):
        self.alpha = alpha  # Smoothing factor (0.0=frozen, 1.0=instant). Lower = smoother.
        self.hysteresis = hysteresis # Required advantage to switch state
        
        # Current state
        self.ema_scores = {e: 0.0 for e in constants.EMOTION_LABELS}
        self.current_emotion = "neutral"
        self.last_update_time = 0
        
    def update(self, raw_scores):
        """
        raw_scores: dict {'happy': 0.8, 'sad': 0.1 ...}
        """
        # 1. Update Exponential Moving Average (EMA)
        # This acts like a low-pass filter to remove jitter
        for emotion, score in raw_scores.items():
            if emotion not in self.ema_scores:
                self.ema_scores[emotion] = 0.0
            
            # Dynamic Alpha: React faster to 'Positive' emotions, slower to 'Negative/Neutral'
            # This makes the AI feel "Perceptive" but "Stable"
            current_alpha = self.alpha
            if emotion in ['happy', 'surprise'] and score > self.ema_scores[emotion]:
                current_alpha = 0.3 # Fast up (responsive)
            elif emotion == 'neutral':
                 current_alpha = 0.1 # Very smooth neutral
            else:
                 current_alpha = 0.15 # Normal smooth
                 
            self.ema_scores[emotion] = (current_alpha * score) + ((1 - current_alpha) * self.ema_scores[emotion])

        # 2. Hysteresis Check (Sticky Logic)
        # Find the highest EMA score
        candidate_emotion = max(self.ema_scores, key=self.ema_scores.get)
        candidate_score = self.ema_scores[candidate_emotion]
        
        current_score_in_ema = self.ema_scores.get(self.current_emotion, 0.0)
        
        # Rule: Only switch if candidate is significantly stronger than current
        # OR if candidate IS the current (maintenance)
        threshold = self.hysteresis
        
        # Exception: Easy to switch TO happy, Hard to switch FROM happy
        if candidate_emotion == 'happy':
            threshold = 0.05 # Easy entry
        if self.current_emotion == 'happy':
            threshold = 0.20 # Sticky exit
            
        if candidate_emotion != self.current_emotion:
            if candidate_score > (current_score_in_ema + threshold):
                self.current_emotion = candidate_emotion
        else:
             self.current_emotion = candidate_emotion
             
        return self.current_emotion, self.ema_scores[self.current_emotion]

class HybridEmotionDetector:
    def __init__(self):
        # Load custom model
        try:
            self.model = load_model(settings.EMOTION_MODEL_PATH)
            print(f"Loaded custom emotion model from {settings.EMOTION_MODEL_PATH}")
        except Exception as e:
            print(f"WARNING: No custom model ({e}). Using DeepFace Backup.")
            self.model = None

        self.face_cascade = cv2.CascadeClassifier(
            cv2.data.haarcascades + 'haarcascade_frontalface_default.xml'
        )
        
        # --- NEW BRAIN ---
        self.filter = AdvancedEmotionFilter()

    def detect_emotion(self, frame):
        # 1. Face Detection
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        faces = self.face_cascade.detectMultiScale(gray, scaleFactor=1.3, minNeighbors=5)
        
        # If no face, decay slowly to neutral (handled by filter if called, but if no face, we skip)
        # Ideally we should decay logic, but for now just return neutral if no face seen
        if len(faces) == 0:
            # We could decay the filter here, but simpler to just pause
            return self.filter.current_emotion, 0.0

        raw_scores = {}

        # 2. Get Raw Probabilities
        if self.model: # CUSTOM MODEL PATH
            try:
                (x, y, w, h) = faces[0]
                roi = cv2.resize(gray[y:y+h, x:x+w], (48, 48))
                roi = roi.astype("float") / 255.0
                roi = np.expand_dims(roi, axis=0) # (1, 48, 48)
                roi = np.expand_dims(roi, axis=-1) # (1, 48, 48, 1)

                preds = self.model.predict(roi, verbose=0)[0]
                # Map to dict: {'angry': 0.1, ...}
                for i, label in enumerate(constants.EMOTION_LABELS):
                    raw_scores[label] = float(preds[i])
            except Exception:
                self.model = None

        if not self.model: # DEEPFACE BACKUP PATH
            try:
                df_results = DeepFace.analyze(frame, actions=['emotion'], enforce_detection=False, detector_backend='opencv')
                if df_results:
                    # DeepFace returns 0-100 scores
                    for emo, score in df_results[0]['emotion'].items():
                        raw_scores[emo] = score / 100.0
            except Exception:
                pass
        
        if not raw_scores:
            return "neutral", 0.0

        # 3. Apply Advanced Filtering
        final_emotion, final_confidence = self.filter.update(raw_scores)
        
        # Clamp output
        final_confidence = min(final_confidence, 1.0)
        
        return final_emotion, final_confidence
