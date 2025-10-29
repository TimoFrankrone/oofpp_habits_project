from __future__ import annotations
from datetime import datetime, timedelta, timezone
from .tracker import HabitTracker

def load_fixtures(tracker: HabitTracker) -> None:
    """
    Create 5 habits and populate 4 weeks of data with intentional gaps for functionality test.
    """
    # Reset database/JSON
    tracker.habits.clear()
    tracker.save()
    tracker.load()

    # Create habits (IDs will be assigned by repository on save)
    tracker.add_habit("Drink 2L Water", "daily")
    tracker.add_habit("Study Python 30m", "daily")
    tracker.add_habit("Brush Teeth (Evening)", "daily")
    tracker.add_habit("Workout", "weekly")
    tracker.add_habit("Plan Groceries", "weekly")

    # Reload to get the fresh, stable IDs after save()
    tracker.load()
    name_to_id = {h.name: h.id for h in tracker.list_habits()}

    base = datetime.now(tz=timezone.utc) - timedelta(days=27)

    def add_completions(name: str, days: list[int], hour: int = 20):
        hid = name_to_id[name]
        for d in days:
            ts = base + timedelta(days=d, hours=hour)
            # IMPORTANT: change the Habit object directly (no save/load here)
            tracker.habits[hid].check_off(ts)

    # Daily habits
    add_completions("Drink 2L Water", list(range(0, 28)))  # 28 consecutive days
    add_completions("Study Python 30m", [0,1,2,3,4,6,7,8,10,11,12,13,15,16,17,20,21,22,23,24,27])
    add_completions("Brush Teeth (Evening)", [5,6,7,8,9,10,11,12,13,14])

    # Weekly habits (use hour=18 just to vary timestamps)
    add_completions("Workout", [2, 9, 16, 23], hour=18)
    add_completions("Plan Groceries", [2, 16], hour=18)  # intentionally miss some weeks

    # Persist everything once, then reload
    tracker.save()
    tracker.load()
