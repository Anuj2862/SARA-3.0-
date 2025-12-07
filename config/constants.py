# Emotion mapping constants
EMOTION_LABELS = {
    0: "angry",
    1: "disgust",
    2: "fear",
    3: "happy",
    4: "sad", 
    5: "surprise",
    6: "neutral"
}

# Response templates based on emotions
EMOTION_RESPONSES = {
    "angry": [
        "I notice you seem frustrated. Would you like to talk about what's bothering you?",
        "Taking a few deep breaths might help with the anger. Would you like me to guide you?",
        "I'm here to listen if you want to express what's making you angry."
    ],
    "disgust": [
        "Something seems to be bothering you. Would you like to discuss it?",
        "Let's shift focus to something more pleasant. What would you like to talk about?",
        "I'm here to help if something is disturbing you."
    ],
    "fear": [
        "I sense you might be anxious. Remember you're safe here.",
        "Would it help to talk through what's causing your concern?",
        "Sometimes naming our fears can reduce their power. What's on your mind?"
    ],
    "happy": [
        "Your happiness is contagious! What's bringing you joy today?",
        "I love seeing you happy! Would you like to share the good news?",
        "That's a wonderful smile! What made your day?"
    ],
    "sad": [
        "I'm here for you during difficult times. Would you like to talk?",
        "It's okay to feel sad sometimes. Would sharing help you feel better?",
        "Is there something specific that's bringing you down today?"
    ],
    "surprise": [
        "You look surprised! Did something unexpected happen?",
        "I notice your expression changed suddenly. What's going on?",
        "Something caught you off guard? I'm curious to hear about it."
    ],
    "neutral": [
        "How can I assist you today?",
        "I'm here and ready to help. What's on your mind?",
        "What would you like to talk about or accomplish today?"
    ]
}

# Wake word configuration
WAKE_PHRASES = ["hey sara", "hello sara", "hi sara", "sara"]

# Calendar reminder types
REMINDER_TYPES = {
    "MEETING": "Don't forget your meeting",
    "APPOINTMENT": "You have an upcoming appointment",
    "TASK": "Reminder for your scheduled task",
    "MEDICATION": "Time to take your medication",
    "EXERCISE": "Time for your exercise routine",
    "CUSTOM": ""
}
