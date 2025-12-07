from datetime import datetime, timedelta
import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(__file__))))
from core.database.crud import DatabaseManager

class EmotionalTrendAnalyzer:
    def __init__(self):
        self.db = DatabaseManager()

    def get_weekly_trends(self):
        trends = self.db.get_emotional_trends(days=7)
        # Returns a list of EmotionalTrend objects
        return trends

    def get_most_frequent_emotion(self):
        return self.db.get_most_frequent_emotion(days=7)
