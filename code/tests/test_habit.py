
from datetime import datetime, timedelta
from app.models import Habit

def test_daily_streaks():
    h = Habit(id=1, name="daily", periodicity="daily")
    base = datetime(2025,1,1,12,0,0)
    for i in range(5):
        h.check_off(base + timedelta(days=i))
    assert h.longest_streak() == 5
