
from app.analytics import longest_streak_all, longest_streak_of
from app.models import Habit
from datetime import datetime, timedelta

def test_longest_streak_all():
    h1 = Habit(id=1, name="A", periodicity="daily")
    h2 = Habit(id=2, name="B", periodicity="daily")
    base = datetime(2025,1,1)
    for i in range(3):
        h1.check_off(base + timedelta(days=i))
    for i in range(5):
        h2.check_off(base + timedelta(days=i))
    best, streak = longest_streak_all([h1,h2])
    assert best.name == "B" and streak == 5
