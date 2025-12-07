from sqlalchemy import Column, Integer, String, DateTime, Text, Float, create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from datetime import datetime
import sys
import os

# Add project root to path
sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(__file__))))
from config import settings

Base = declarative_base()

class Interaction(Base):
    __tablename__ = 'interactions'
    
    id = Column(Integer, primary_key=True)
    timestamp = Column(DateTime, default=datetime.now)
    emotion = Column(String(50))
    user_input = Column(Text)
    response = Column(Text)
    confidence = Column(Float)
    
class EmotionalTrend(Base):
    __tablename__ = 'emotional_trends'
    
    id = Column(Integer, primary_key=True)
    date = Column(DateTime, default=datetime.now)
    angry_count = Column(Integer, default=0)
    disgust_count = Column(Integer, default=0)
    fear_count = Column(Integer, default=0)
    happy_count = Column(Integer, default=0)
    sad_count = Column(Integer, default=0)
    surprise_count = Column(Integer, default=0)
    neutral_count = Column(Integer, default=0)
    dominant_emotion = Column(String(50))

class Reminder(Base):
    __tablename__ = 'reminders'
    
    id = Column(Integer, primary_key=True)
    title = Column(String(100))
    description = Column(Text, nullable=True)
    due_datetime = Column(DateTime)
    reminder_type = Column(String(50), default="CUSTOM")
    created_at = Column(DateTime, default=datetime.now)
    completed = Column(Integer, default=0)  # 0=pending, 1=completed
    
# Initialize database connection
engine = create_engine(settings.DATABASE_URL)
Base.metadata.create_all(engine)
Session = sessionmaker(bind=engine)
