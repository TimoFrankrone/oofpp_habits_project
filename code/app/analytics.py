
from __future__ import annotations
from typing import Iterable, List, Tuple
from .models import Habit

def all_habits(tracker) -> List[Habit]:
    return list(tracker.habits.values())

def by_periodicity(habits: Iterable[Habit], p: str) -> List[Habit]:
    return [h for h in habits if h.periodicity == p]

def longest_streak_of(habit: Habit) -> int:
    return habit.longest_streak()

def longest_streak_all(habits: Iterable[Habit]) -> Tuple[Habit | None, int]:
    habits = list(habits)
    if not habits:
        return None, 0
    best = max(habits, key=lambda h: h.longest_streak())
    return best, best.longest_streak()
