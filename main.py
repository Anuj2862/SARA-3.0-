import streamlit as st
from streamlit_webrtc import webrtc_streamer, VideoProcessorBase
from audio_recorder_streamlit import audio_recorder
import av
import cv2
import numpy as np
from tensorflow.keras.models import load_model
import requests
from gtts import gTTS
from io import BytesIO
import speech_recognition as sr
from db import log_interaction  # MongoDB integration
import os
from dotenv import load_dotenv

load_dotenv()

# --- PAGE CONFIG: MUST BE FIRST STREAMLIT COMMAND ---
st.set_page_config(page_title="SARA - Emotion AI Assistant", layout="wide")

# --- GROQ API CONFIGURATION ---
GROQ_API_KEY = os.getenv("GROQ_API_KEY")
GROQ_API_URL = "https://api.groq.com/openai/v1/chat/completions"
MODEL = "llama3-8b-8192"

@st.cache_resource
def load_emotion_model():
    return load_model("emotion_model.hdf5", compile=False)

def get_llama_response(user_message, emotion):
    headers = {
        "Authorization": f"Bearer {GROQ_API_KEY}",
        "Content-Type": "application/json"
    }
    messages = [
        {
            "role": "system",
            "content": f"You are SARA, an empathetic AI assistant. The user is currently feeling {emotion}. Respond compassionately."
        },
        {
            "role": "user",
            "content": user_message
        }
    ]
    payload = {
        "model": MODEL,
        "messages": messages,
        "temperature": 0.7,
        "max_tokens": 150
    }
    try:
        response = requests.post(GROQ_API_URL, headers=headers, json=payload)
        return response.json()["choices"][0]["message"]["content"]
    except Exception as e:
        return f"Error: {str(e)}"

def speak_text(text, lang='en'):
    tts = gTTS(text=text, lang=lang)
    mp3_fp = BytesIO()
    tts.write_to_fp(mp3_fp)
    mp3_fp.seek(0)
    return mp3_fp

# Load model and initialize
model = load_emotion_model()
emotion_labels = ['Angry', 'Disgust', 'Fear', 'Happy', 'Sad', 'Surprise', 'Neutral']
face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + "haarcascade_frontalface_default.xml")

# --- SESSION STATE INITIALIZATION ---
if 'messages' not in st.session_state:
    st.session_state.messages = []
if 'latest_emotion' not in st.session_state:
    st.session_state.latest_emotion = 'Neutral'

st.title("🤖 SARA - Your Emotion-Aware AI Assistant")

# Create columns
col1, col2 = st.columns([1, 1])

with col1:
    st.subheader("📹 Emotion Detection")
    
    class EmotionProcessor(VideoProcessorBase):
        def recv(self, frame):
            img = frame.to_ndarray(format="bgr24")
            gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
            faces = face_cascade.detectMultiScale(gray, 1.3, 5)
            
            for (x, y, w, h) in faces:
                roi_gray = gray[y:y+h, x:x+w]
                try:
                    roi_gray = cv2.resize(roi_gray, (48, 48))
                    roi = roi_gray.astype("float32") / 255.0
                    roi = np.expand_dims(roi, axis=0)
                    roi = np.expand_dims(roi, axis=-1)
                    predictions = model.predict(roi)[0]
                    label = emotion_labels[np.argmax(predictions)]
                    st.session_state.latest_emotion = label
                    
                    # Draw UI elements
                    cv2.rectangle(img, (x, y), (x+w, y+h), (0, 255, 0), 2)
                    cv2.putText(img, f"{label}", (x, y-10), 
                               cv2.FONT_HERSHEY_SIMPLEX, 0.9, (0, 255, 0), 2)
                except Exception as e:
                    continue
            return av.VideoFrame.from_ndarray(img, format="bgr24")

    webrtc_streamer(
        key="emotion",
        video_processor_factory=EmotionProcessor,
        rtc_configuration={"iceServers": [{"urls": ["stun:stun.l.google.com:19302"]}]}
    )

with col2:
    st.subheader("💬 Chat with SARA(Text/Voice Input & Output)")

    # Display chat history
    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])
            if message["role"] == "assistant":
                st.caption(f"Detected emotion: {message.get('emotion', '')}")
                if "audio" in message:
                    st.audio(message["audio"], format="audio/mp3")

    # --- Voice input ---
    st.markdown("🎤 Speak your message (then wait for transcription):")
    audio_bytes = audio_recorder()
    if audio_bytes:
        st.audio(audio_bytes, format="audio/wav")
        recognizer = sr.Recognizer()
        try:
            with sr.AudioFile(BytesIO(audio_bytes)) as source:
                audio_data = recognizer.record(source)
                user_text = recognizer.recognize_google(audio_data)
            st.success(f"You said: {user_text}")
            current_emotion = st.session_state.latest_emotion

            # Add user message to chat history
            st.session_state.messages.append({"role": "user", "content": user_text})

            # Get bot response
            with st.chat_message("assistant"):
                with st.spinner("SARA is thinking..."):
                    response = get_llama_response(user_text, current_emotion)
                    audio_fp = speak_text(response)
                st.markdown(response)
                st.caption(f"Detected emotion: {current_emotion}")
                st.audio(audio_fp, format="audio/mp3")

            # MongoDB logging
            log_interaction(user_text, current_emotion, response)

            # Store in session
            st.session_state.messages.append({
                "role": "assistant",
                "content": response,
                "emotion": current_emotion,
                "audio": audio_fp
            })
        except sr.UnknownValueError:
            st.error("Sorry, could not understand the audio.")
        except sr.RequestError as e:
            st.error(f"Speech Recognition error: {e}")

    # --- Text input ---
    if prompt := st.chat_input("Type your message..."):
        current_emotion = st.session_state.latest_emotion

        # User message
        st.session_state.messages.append({"role": "user", "content": prompt})
        with st.chat_message("user"):
            st.markdown(prompt)

        # Bot response
        with st.chat_message("assistant"):
            with st.spinner("SARA is thinking..."):
                response = get_llama_response(prompt, current_emotion)
                audio_fp = speak_text(response)
            st.markdown(response)
            st.caption(f"Detected emotion: {current_emotion}")
            st.audio(audio_fp, format="audio/mp3")

        # MongoDB logging
        log_interaction(prompt, current_emotion, response)

        # Store in session
        st.session_state.messages.append({
            "role": "assistant",
            "content": response,
            "emotion": current_emotion,
            "audio": audio_fp
        })

# Sidebar
with st.sidebar:
    st.markdown("### ℹ️ About SARA")
    st.markdown("""
    SARA is an emotion-aware AI assistant that:
    - Detects emotions in real-time via webcam
    - Provides empathetic responses using AI
    - Supports both text and voice interactions
    - Maintains conversation history
    """)
    
    if st.button("🗑️ Clear Chat History"):
        st.session_state.messages = []
        st.rerun()
        