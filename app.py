from fastapi import FastAPI, WebSocket, Request
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
import uvicorn
import cv2
import numpy as np
import base64
import asyncio
import json
import requests
import io

# Groq API Constants
import io
import os
from dotenv import load_dotenv

load_dotenv()

# Groq API Constants
GROQ_API_KEY = os.getenv("GROQ_API_KEY")
GROQ_CHAT_URL = "https://api.groq.com/openai/v1/chat/completions"
GROQ_AUDIO_URL = "https://api.groq.com/openai/v1/audio/transcriptions"
MODEL = "llama-3.1-8b-instant"

# Initialize models logic:
# We will try to import the real detector. If it fails, we print the error but DO NOT Mock it silently anymore.
try:
    from core.emotion.detector import HybridEmotionDetector
    print("SUCCESS: HybridEmotionDetector imported successfully.")
except ImportError as e:
    print(f"CRITICAL ERROR: Failed to import HybridEmotionDetector. Reason: {e}")
    # Re-raise to stop execution and see the log
    raise e
except Exception as e:
    print(f"CRITICAL ERROR: Unexpected error during import. Reason: {e}")
    raise e

app = FastAPI()

app.mount("/static", StaticFiles(directory="static"), name="static")
emotion_detector = HybridEmotionDetector()

@app.get("/", response_class=FileResponse)
async def read_root():
    return FileResponse("static/index.html")

# Global state
latest_emotions = {}
chat_histories = {}

def get_llama_response(user_message, emotion_data, history):
    emotion = emotion_data.get("label", "neutral")
    confidence = emotion_data.get("confidence", 0.0)
    
    style_guide = "Be helpful and polite."
    if emotion == "happy":
        style_guide = "Match their energy. Be energetic, concise, and vibrant."
    elif emotion == "sad":
        style_guide = "Be extra gentle, supportive, and warm. Use longer sentences."
    elif emotion == "angry":
        style_guide = "Be calm, validating, and concise. De-escalate."
    elif emotion == "fear":
        style_guide = "Be reassuring and grounding."
    elif emotion == "surprise":
        style_guide = "Be engaging and curious."
    else:
        style_guide = "Be conversational, balanced, and witty."

    intensity_prompt = f"The user is visibly {emotion}."
    if confidence > 0.8:
        intensity_prompt = f"The user's emotion ({emotion}) is VERY strong. Resonate deeply."
    elif confidence < 0.4:
        intensity_prompt = f"The user looks slightly {emotion} (subtle)."

    system_prompt = (
        f"You are SARA, an advanced Emotion-Aware AI.\n"
        f"CURRENT EMOTION: {intensity_prompt}\n"
        f"GUIDELINES: {style_guide}\n"
        f"IMPORTANT: Maintain conversation context. Remember what the user just said."
    )

    headers = {
        "Authorization": f"Bearer {GROQ_API_KEY}",
        "Content-Type": "application/json"
    }
    
    api_messages = [{"role": "system", "content": system_prompt}] + history[-10:] + [{"role": "user", "content": user_message}]
    
    payload = {
        "model": MODEL,
        "messages": api_messages,
        "temperature": 0.7,
        "max_tokens": 300
    }
    try:
        response = requests.post(GROQ_CHAT_URL, headers=headers, json=payload)
        response_data = response.json()
        if "choices" not in response_data:
            print(f"Groq Chat Error: {response.text}")
            return "I'm having trouble thinking right now."
        return response_data["choices"][0]["message"]["content"]
    except Exception as e:
        print(f"Chat Request Exception: {e}")
        return "Connection Error."

def transcribe_audio(audio_bytes):
    headers = {
        "Authorization": f"Bearer {GROQ_API_KEY}"
    }
    # Groq requires file-like object with a filename
    files = {
        "file": ("input.wav", audio_bytes, "audio/wav"),
        "model": (None, "whisper-large-v3"),
        "temperature": (None, "0.0"),
        "response_format": (None, "json")
    }
    try:
        response = requests.post(GROQ_AUDIO_URL, headers=headers, files=files)
        return response.json().get("text", "")
    except Exception as e:
        print(f"Transcription Error: {e}")
        return ""

@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    await websocket.accept()
    print("Client connected")
    client_id = id(websocket)
    latest_emotions[client_id] = {"label": "neutral", "confidence": 0.0}
    chat_histories[client_id] = []
    
    try:
        while True:
            data = await websocket.receive_text()
            payload = json.loads(data)
            
            if payload['type'] == 'frame':
                try:
                    if ',' not in payload['data']: continue
                    img_data = payload['data'].split(',')[1]
                    if not img_data: continue
                    nparr = np.frombuffer(base64.b64decode(img_data), np.uint8)
                    if nparr.size == 0: continue
                    frame = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
                    
                    if frame is not None:
                        try:
                            emotion, confidence = emotion_detector.detect_emotion(frame)
                            latest_emotions[client_id] = {"label": emotion, "confidence": float(confidence)}
                            await websocket.send_json({
                                "type": "emotion",
                                "emotion": emotion,
                                "confidence": float(confidence)
                            })
                        except Exception as e:
                            pass 
                except Exception as e:
                    pass

            elif payload['type'] == 'audio':
                try:
                    # Expecting base64 audio data
                    audio_b64 = payload['data'].split(',')[1] if ',' in payload['data'] else payload['data']
                    audio_bytes = base64.b64decode(audio_b64)
                    
                    # Transcribe
                    user_text = await asyncio.to_thread(transcribe_audio, audio_bytes)
                    
                    if user_text.strip():
                        # Echo back transcription
                        await websocket.send_json({
                            "type": "transcription",
                            "text": user_text
                        })
                        
                        # Process as chat message
                        current_emotion_data = latest_emotions.get(client_id, {"label": "neutral", "confidence": 0.0})
                        current_history = chat_histories.get(client_id, [])
                        
                        response_text = await asyncio.to_thread(get_llama_response, user_text, current_emotion_data, current_history)
                        
                        chat_histories[client_id].append({"role": "user", "content": user_text})
                        chat_histories[client_id].append({"role": "assistant", "content": response_text})
                        
                        await websocket.send_json({
                            "type": "chat",
                            "role": "assistant",
                            "text": response_text
                        })
                except Exception as e:
                    print(f"Audio processing error: {e}")

            elif payload['type'] == 'message':
                user_text = payload['text']
                current_emotion_data = latest_emotions.get(client_id, {"label": "neutral", "confidence": 0.0})
                current_history = chat_histories.get(client_id, [])
                
                response_text = await asyncio.to_thread(get_llama_response, user_text, current_emotion_data, current_history)
                
                chat_histories[client_id].append({"role": "user", "content": user_text})
                chat_histories[client_id].append({"role": "assistant", "content": response_text})
                
                await websocket.send_json({
                    "type": "chat",
                    "role": "assistant",
                    "text": response_text
                })

    except Exception as e:
        print(f"WebSocket disconnect: {e}")
        if client_id in latest_emotions: del latest_emotions[client_id]
        if client_id in chat_histories: del chat_histories[client_id]

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)
