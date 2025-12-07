# SARA 3.0: Emotion-Aware AI Assistant 🧠👁️🗣️

> **"An AI that doesn't just listen, but *sees* how you feel."**

SARA (Smart Autonomous Responsive Assistant) is a next-generation AI that combines **Vision**, **Voice**, and **Intelligence** into a single, cohesive interface. She detects your real-time emotions via camera, listens to your voice via Whisper, and responds with empathy using Llama 3.

![Project Banner](https://img.shields.io/badge/Status-Active-success) ![Python](https://img.shields.io/badge/Python-3.12-blue) ![FastAPI](https://img.shields.io/badge/Backend-FastAPI-green) ![Vue.js](https://img.shields.io/badge/Frontend-Vue.js-orange)

## ✨ Key Features

*   **👁️ Emotion Intelligence**: Uses `DeepFace` and `TensorFlow` to detect 7 emotions (Happy, Sad, Angry, Neutral, Surprise, Fear, Disgust) in real-time.
*   **🧠 Advanced Signal Processing**: Features **Exponential Smoothing** and **Hysteresis** (Sticky Logic) for professional-grade, jitter-free emotion detection.
*   **🗣️ Human-Like Voice**: Integrated **Groq Whisper V3** for near-instant Speech-to-Text and browser-based Text-to-Speech.
*   **💬 Contextual Chat**: Powered by **Llama 3 (via Groq)**, SARA adapts her personality based on *your* current emotion (e.g., she cheers you up if you look sad).
*   **🎨 Glassmorphism UI**: A stunning, modern interface built with **Vue.js 3** and **TailwindCSS** (No node_modules required!).
*   **⚡ High Performance**: Fully Async Python backend using FastAPI and WebSockets for <100ms latency.

## 🚀 Installation

### Prerequisites
*   Python 3.10 or higher
*   A Webcam (or Phone via DroidCam)
*   Microphone

### Setup
1.  **Clone the Repository**
    ```bash
    git clone https://github.com/YourUsername/SARA2.git
    cd SARA2
    ```

2.  **Install Dependencies**
    ```bash
    pip install -r requirements.txt
    ```

3.  **Configure API Keys**
    *   Open `app.py`
    *   Add your **Groq API Key**: `GROQ_API_KEY = "your_key_here"`

4.  **Run SARA**
    ```bash
    python -m uvicorn app:app --port 8000 --reload
    ```

5.  **Open Browser**
    *   Navigate to `http://localhost:8000`
    *   Click **"Enable Camera"** and **"Start Voice"**.

## 🏗️ Architecture

*   **Backend**: FastAPI (Python) handles WebSockets, AI orchestration, and static files.
*   **Vision**: OpenCV captures frames -> DeepFace analyzes emotion -> AdvancedFilter smooths output.
*   **Voice**: MediaRecorder (JS) -> WebSocket -> Whisper API -> Text.
*   **Frontend**: Vue.js (CDN) manages state, Glassmorphism UI, and WebSocket communication.

## 📂 Directory Structure

```
SARA2/
├── app.py              # Main Application Entry Point
├── core/               # AI Modules
│   └── emotion/        # Emotion Detection Logic
├── static/             # Frontend Assets
│   └── index.html      # Single Page Application
├── requirements.txt    # Dependencies
└── README.md           # Documentation
```

## 🛠️ Troubleshooting

*   **Camera not working?** Check Windows Privacy Settings or use DroidCam.
*   **Voice not working?** Ensure microphone permissions are allowed in the browser.

## 📜 License

MIT License. Built with ❤️ by [Your Name].
