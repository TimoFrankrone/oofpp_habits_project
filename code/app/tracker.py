
from __future__ import annotations
from dataclasses import dataclass, field
from datetime import datetime
from typing import Dict, List
from .models import Habit, Periodicity
from .repository import HabitRepository

@dataclass
class HabitTracker:
    store: HabitRepository
    habits: Dict[int, Habit] = field(default_factory=dict)

    def load(self) -> None:
        self.habits.clear()
        for h in self.store.load():
            assert h.id is not None
            self.habits[h.id] = h

    def save(self) -> None:
        self.store.save(self.habits.values())

    def add_habit(self, name: str, periodicity: Periodicity) -> int:
        h = Habit(id=None, name=name, periodicity=periodicity)
        tmp_id = -(len(self.habits)+1)
        self.habits[tmp_id] = h
        self.save()
        self.load()
        for hid, habit in self.habits.items():
            if habit.name == name and habit.periodicity == periodicity:
                return hid
        raise RuntimeError("Failed to create habit")

    def delete_habit(self, habit_id: int) -> None:
        if habit_id in self.habits:
            del self.habits[habit_id]
            self.save(); self.load()

    def list_habits(self) -> List[Habit]:
        return list(self.habits.values())

    def list_by_periodicity(self, p: Periodicity) -> List[Habit]:
        return [h for h in self.habits.values() if h.periodicity == p]

    def check_off(self, habit_id: int, ts: datetime | None = None) -> None:
        if habit_id not in self.habits:
            raise KeyError(f"No habit with id {habit_id}")
        self.habits[habit_id].check_off(ts)
        self.save(); self.load()
