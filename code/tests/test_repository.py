
from app.repository import SqliteHabitRepository
from app.tracker import HabitTracker

def test_sqlite_roundtrip(tmp_path):
    db = tmp_path / "test.db"
    repo = SqliteHabitRepository(str(db))
    repo.init_schema()
    tracker = HabitTracker(store=repo)
    tracker.load()
    hid = tracker.add_habit("Test", "daily")
    tracker.check_off(hid)
    tracker.load()
    assert any(h.id == hid and len(h.completions) == 1 for h in tracker.list_habits())
