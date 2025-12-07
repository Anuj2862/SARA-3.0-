from datetime import datetime, timedelta
from sqlalchemy import func
import sys
import os

# Add project root to path
sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(__file__))))
from .models import Session, Interaction, EmotionalTrend, Reminder

class DatabaseManager:
    def __init__(self):
        self.session = Session()
    
    def log_interaction(self, emotion, user_input, response, confidence=1.0):
        """Log a user interaction with emotion data"""
        interaction = Interaction(
            timestamp=datetime.now(),
            emotion=emotion,
            user_input=user_input,
            response=response,
            confidence=confidence
        )
        self.session.add(interaction)
        self._update_emotional_trend(emotion)
        self.session.commit()
        return interaction.id
    
    def _update_emotional_trend(self, emotion):
        """Update the emotional trend statistics"""
        today = datetime.now().date()
        trend = self.session.query(EmotionalTrend).filter(
            func.date(EmotionalTrend.date) == today
        ).first()
        
        if not trend:
            trend = EmotionalTrend(date=today)
            self.session.add(trend)
        
        # Increment the appropriate emotion counter
        if emotion == "angry":
            trend.angry_count += 1
        elif emotion == "disgust":
            trend.disgust_count += 1
        elif emotion == "fear":
            trend.fear_count += 1
        elif emotion == "happy":
            trend.happy_count += 1
        elif emotion == "sad":
            trend.sad_count += 1
        elif emotion == "surprise":
            trend.surprise_count += 1
        elif emotion == "neutral":
            trend.neutral_count += 1
            
        # Update dominant emotion
        counts = {
            "angry": trend.angry_count,
            "disgust": trend.disgust_count,
            "fear": trend.fear_count,
            "happy": trend.happy_count,
            "sad": trend.sad_count,
            "surprise": trend.surprise_count,
            "neutral": trend.neutral_count
        }
        trend.dominant_emotion = max(counts, key=counts.get)
    
    def get_emotional_trends(self, days=7):
        """Get emotional trends for the past x days"""
        start_date = datetime.now() - timedelta(days=days)
        trends = self.session.query(EmotionalTrend).filter(
            EmotionalTrend.date >= start_date
        ).all()
        return trends
    
    def add_reminder(self, title, due_datetime, description=None, reminder_type="CUSTOM"):
        """Add a new reminder"""
        reminder = Reminder(
            title=title,
            description=description,
            due_datetime=due_datetime,
            reminder_type=reminder_type
        )
        self.session.add(reminder)
        self.session.commit()
        return reminder.id
    
    def get_upcoming_reminders(self, limit=5):
        """Get upcoming reminders sorted by due date"""
        now = datetime.now()
        reminders = self.session.query(Reminder).filter(
            Reminder.due_datetime >= now,
            Reminder.completed == 0
        ).order_by(Reminder.due_datetime).limit(limit).all()
        return reminders
    
    def mark_reminder_completed(self, reminder_id):
        """Mark a reminder as completed"""
        reminder = self.session.query(Reminder).get(reminder_id)
        if reminder:
            reminder.completed = 1
            self.session.commit()
            return True
        return False
    
    def get_most_frequent_emotion(self, days=7):
        """Get the most frequent emotion in the past x days"""
        emotions = {}
        start_date = datetime.now() - timedelta(days=days)
        
        result = self.session.query(
            Interaction.emotion, func.count(Interaction.id)
        ).filter(
            Interaction.timestamp >= start_date
        ).group_by(
            Interaction.emotion
        ).all()
        
        if not result:
            return "neutral"
            
        for emotion, count in result:
            emotions[emotion] = count
            
        return max(emotions, key=emotions.get)
    
    def close(self):
        """Close the database session"""
        self.session.close()
