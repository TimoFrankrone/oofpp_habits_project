
from __future__ import annotations
import os
from datetime import datetime
from .repository import JsonHabitRepository, SqliteHabitRepository
from .tracker import HabitTracker
from .analytics import longest_streak_all, longest_streak_of

def build_tracker() -> HabitTracker:
    backend = os.getenv("HABITS_BACKEND", "sqlite").lower()
    if backend == "json":
        path = os.getenv("HABITS_JSON_PATH", "habits.json")
        repo = JsonHabitRepository(path)
        repo.init_schema()
    else:
        db_path = os.getenv("HABITS_DB_PATH", "habits.db")
        repo = SqliteHabitRepository(db_path)
        repo.init_schema()
    tracker = HabitTracker(store=repo)
    tracker.load()
    return tracker

def prompt(msg: str) -> str:
    try:
        return input(msg).strip()
    except EOFError:
        return ""

def run_cli() -> None:
    tracker = build_tracker()
    MENU = """
[1] Add Habit
[2] List Habits
[3] List by Periodicity
[4] Check Off
[5] Analyse Longest Streak (All / Single)
[6] Delete Habit
[7] Load fixtures (5 habits, 4 weeks)
[0] Exit
> """
    while True:
        choice = prompt(MENU)
        if choice == "1":
            name = prompt("Name: ")
            per = prompt("Periodicity ('daily'/'weekly'): ").lower()
            if per not in ("daily","weekly"):
                print("Invalid periodicity."); continue
            new_id = tracker.add_habit(name, per)  # type: ignore
            print(f"Created habit id={new_id}")
        elif choice == "2":
            for h in tracker.list_habits():
                print(f"[{h.id}] {h.name} ({h.periodicity}) – created {h.created_at.date()} – completions={len(h.completions)}")
        elif choice == "3":
            per = prompt("Periodicity ('daily'/'weekly'): ").lower()
            for h in tracker.list_by_periodicity(per):  # type: ignore
                print(f"[{h.id}] {h.name} ({h.periodicity})")
        elif choice == "4":
            try:
                hid = int(prompt("Habit id: "))
            except ValueError:
                print("Invalid id."); continue
            ts_str = prompt("Timestamp ISO (empty=now): ")
            ts = None
            if ts_str:
                try:
                    ts = datetime.fromisoformat(ts_str)
                except ValueError:
                    print("Invalid timestamp, using now.")
                    ts = None
            try:
                tracker.check_off(hid, ts)
                print("Checked off.")
            except KeyError as e:
                print(str(e))
        elif choice == "5":
            mode = prompt("[A]ll or [S]ingle? ").lower()
            if mode == "a":
                best, streak = longest_streak_all(tracker.list_habits())
                if best is None:
                    print("No habits.")
                else:
                    print(f"Longest streak overall: {streak} by '{best.name}' ({best.periodicity}).")
            else:
                try:
                    hid = int(prompt("Habit id: "))
                except ValueError:
                    print("Invalid id."); continue
                h = next((x for x in tracker.list_habits() if x.id == hid), None)
                if not h:
                    print("Habit not found."); continue
                print(f"Longest streak of '{h.name}': {longest_streak_of(h)}")
        elif choice == "6":
            try:
                hid = int(prompt("Habit id to delete: "))
            except ValueError:
                print("Invalid id."); continue
            tracker.delete_habit(hid)
            print("Deleted (if existed).")
        elif choice == "7":
            from .fixtures import load_fixtures
            load_fixtures(tracker)
            print("Loaded fixtures.")
        elif choice == "0":
            print("Bye."); break
        else:
            print("Unknown choice.")
