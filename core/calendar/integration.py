from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build
from datetime import datetime, timedelta
import os
from config import settings

class CalendarManager:
    def __init__(self):
        self.service = self._authenticate()

    def _authenticate(self):
        creds = Credentials.from_authorized_user_file(
            str(settings.GOOGLE_CREDENTIALS_PATH),
            ['https://www.googleapis.com/auth/calendar']
        )
        return build('calendar', 'v3', credentials=creds)

    def create_event(self, summary, start_time, duration=30):
        event = {
            'summary': summary,
            'start': {'dateTime': start_time.isoformat()},
            'end': {'dateTime': (start_time + timedelta(minutes=duration)).isoformat()}
        }
        return self.service.events().insert(calendarId='primary', body=event).execute()

    def get_upcoming_events(self, max_results=10):
        now = datetime.utcnow().isoformat() + 'Z'
        events_result = self.service.events().list(
            calendarId='primary',
            timeMin=now,
            maxResults=max_results,
            singleEvents=True,
            orderBy='startTime'
        ).execute()
        return events_result.get('items', [])
