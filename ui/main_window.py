import tkinter as tk
from tkinter import ttk, messagebox
from PIL import Image, ImageTk
import cv2
import threading
import time
import queue

from core.emotion.detector import HybridEmotionDetector
from core.voice.stt import OfflineSpeechRecognizer
from core.voice.tts import OfflineTTS
from core.voice.wake_word import WakeWordDetector
from core.database.crud import DatabaseManager
from core.calendar.integration import CalendarManager
from config import constants, settings

class SARAApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("SARA - Emotional AI Assistant")
        self.geometry("1000x700")
        self.configure(bg=settings.UI_BACKGROUND)
        self.protocol("WM_DELETE_WINDOW", self.on_close)

        # Core modules
        self.emotion_detector = HybridEmotionDetector()
        self.speech_recognizer = OfflineSpeechRecognizer()
        self.tts = OfflineTTS()
        self.db = DatabaseManager()
        self.calendar = CalendarManager()
        self.wake_word_detector = WakeWordDetector()

        # UI Elements
        self.setup_ui()
        self.running = True
        self.emotion = "neutral"
        self.confidence = 1.0

        # Start threads
        threading.Thread(target=self.camera_loop, daemon=True).start()
        threading.Thread(target=self.wake_word_loop, daemon=True).start()

    def setup_ui(self):
        self.camera_label = ttk.Label(self)
        self.camera_label.pack(pady=10)
        self.emotion_label = ttk.Label(self, text="Emotion: Neutral", font=("Segoe UI", 16))
        self.emotion_label.pack(pady=5)
        self.chat_display = tk.Text(self, height=15, width=80, state='disabled', bg="#e6f2ff")
        self.chat_display.pack(pady=10)
        self.status_label = ttk.Label(self, text="Status: Ready", anchor=tk.W)
        self.status_label.pack(fill=tk.X, side=tk.BOTTOM)

    def camera_loop(self):
        cap = cv2.VideoCapture(settings.CAMERA_INDEX)
        while self.running:
            ret, frame = cap.read()
            if ret:
                emotion, conf = self.emotion_detector.detect_emotion(frame)
                self.emotion = emotion
                self.confidence = conf
                self.emotion_label.config(text=f"Emotion: {emotion.capitalize()} (Conf: {conf:.2f})")
                # Display camera feed
                rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                img = Image.fromarray(rgb)
                imgtk = ImageTk.PhotoImage(image=img)
                self.camera_label.imgtk = imgtk
                self.camera_label.config(image=imgtk)
            time.sleep(0.2)
        cap.release()

    def wake_word_loop(self):
        while self.running:
            self.status_label.config(text="Listening for wake word...")
            self.wake_word_detector.listen_for_wake_word()
            self.status_label.config(text="Wake word detected! Listening for command...")
            self.tts.speak("Yes? How can I help?")
            self.handle_voice_command()

    def handle_voice_command(self):
        # Pause emotion detection during voice input
        self.status_label.config(text="Listening...")
        text = self.speech_recognizer.recognize(duration=6)
        self.status_label.config(text="Processing...")
        if text:
            self.log_chat("You", text)
            response = self.generate_response(text)
            self.log_chat("SARA", response)
            self.tts.speak(response)
            self.db.log_interaction(self.emotion, text, response, self.confidence)
        else:
            self.tts.speak("Sorry, I didn't catch that.")

    def generate_response(self, user_text):
        # Check for calendar/reminder keywords
        if "remind" in user_text or "reminder" in user_text:
            # Parse and add a reminder (implement NLP as needed)
            self.calendar.create_event("Reminder", datetime.now() + timedelta(minutes=1))
            return "I've set a reminder for you."
        # Emotion-based response
        responses = constants.EMOTION_RESPONSES.get(self.emotion, constants.EMOTION_RESPONSES["neutral"])
        import random
        return random.choice(responses)

    def log_chat(self, sender, message):
        self.chat_display.config(state='normal')
        self.chat_display.insert(tk.END, f"{sender}: {message}\n")
        self.chat_display.config(state='disabled')
        self.chat_display.see(tk.END)

    def on_close(self):
        self.running = False
        self.db.close()
        self.destroy()

if __name__ == "__main__":
    app = SARAApp()
    app.mainloop()
