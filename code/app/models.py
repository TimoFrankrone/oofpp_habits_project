
from __future__ import annotations
from dataclasses import dataclass, field
from datetime import datetime, date
from typing import List, Literal

Periodicity = Literal["daily", "weekly"]

@dataclass
class Habit:
    id: int | None
    name: str
    periodicity: Periodicity
    created_at: datetime = field(default_factory=datetime.utcnow)
    completions: List[datetime] = field(default_factory=list)

    def check_off(self, timestamp: datetime | None = None) -> None:
        ts = timestamp or datetime.utcnow()
        self.completions.append(ts)

    def is_due(self, today: date | None = None) -> bool:
        today = today or date.today()
        if self.periodicity == "daily":
            return not any(c.date() == today for c in self.completions)
        elif self.periodicity == "weekly":
            iso_year, iso_week, _ = today.isocalendar()
            return not any(c.isocalendar()[:2] == (iso_year, iso_week) for c in self.completions)
        else:
            raise ValueError(f"Unsupported periodicity: {self.periodicity}")

    def current_streak(self, today: date | None = None) -> int:
        today = today or date.today()
        if self.periodicity == "daily":
            completed_days = {c.date() for c in self.completions}
            streak = 0
            d = today
            while d in completed_days:
                streak += 1
                d = d.fromordinal(d.toordinal() - 1)
            return streak
        elif self.periodicity == "weekly":
            completed_weeks = {(c.isocalendar().year, c.isocalendar().week) for c in self.completions}
            y, w, _ = today.isocalendar()
            streak = 0
            cy, cw = y, w
            from datetime import timedelta, date as ddate
            def iso_to_date(year:int, week:int, weekday:int=1):
                fourth_jan = ddate(year, 1, 4)
                delta = timedelta(days=fourth_jan.isoweekday()-1)
                year_start = fourth_jan - delta
                return year_start + timedelta(weeks=week-1, days=weekday-1)
            while (cy, cw) in completed_weeks:
                streak += 1
                monday = iso_to_date(cy, cw, 1)
                prev_monday = monday - timedelta(weeks=1)
                cy, cw, _ = prev_monday.isocalendar()
            return streak
        else:
            raise ValueError(f"Unsupported periodicity: {self.periodicity}")

    def longest_streak(self) -> int:
        if self.periodicity == "daily":
            periods = sorted({c.date() for c in self.completions})
            if not periods:
                return 0
            max_streak = cur = 1
            from datetime import timedelta
            for prev, nxt in zip(periods, periods[1:]):
                if nxt == prev + timedelta(days=1):
                    cur += 1
                else:
                    max_streak = max(max_streak, cur); cur = 1
            return max(max_streak, cur)
        elif self.periodicity == "weekly":
            weeks = sorted({(c.isocalendar().year, c.isocalendar().week) for c in self.completions})
            if not weeks:
                return 0
            max_streak = cur = 1
            from datetime import timedelta, date as ddate
            def iso_to_date(year:int, week:int, weekday:int=1):
                fourth_jan = ddate(year, 1, 4)
                delta = timedelta(days=fourth_jan.isoweekday()-1)
                year_start = fourth_jan - delta
                return year_start + timedelta(weeks=week-1, days=weekday-1)
            def next_week(y:int, w:int):
                d = iso_to_date(y, w, 1) + timedelta(weeks=1)
                iy, iw, _ = d.isocalendar()
                return iy, iw
            for (py, pw), (ny, nw) in zip(weeks, weeks[1:]):
                if (ny, nw) == next_week(py, pw):
                    cur += 1
                else:
                    max_streak = max(max_streak, cur); cur = 1
            return max(max_streak, cur)
        else:
            raise ValueError(f"Unsupported periodicity: {self.periodicity}")
