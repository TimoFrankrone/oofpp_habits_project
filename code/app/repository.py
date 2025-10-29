
from __future__ import annotations
import json, os, sqlite3
from datetime import datetime
from typing import Iterable, List, Protocol
from .models import Habit

class HabitRepository(Protocol):
    def load(self) -> List[Habit]: ...
    def save(self, habits: Iterable[Habit]) -> None: ...
    def init_schema(self) -> None: ...

class JsonHabitRepository:
    def __init__(self, path: str):
        self.path = path
    def load(self) -> List[Habit]:
        if not os.path.exists(self.path):
            return []
        with open(self.path, "r", encoding="utf-8") as f:
            raw = json.load(f)
        habits = []
        for h in raw:
            completions = [datetime.fromisoformat(ts) for ts in h.get("completions", [])]
            habits.append(Habit(
                id=h.get("id"),
                name=h["name"],
                periodicity=h["periodicity"],
                created_at=datetime.fromisoformat(h["created_at"]),
                completions=completions
            ))
        return habits
    def save(self, habits: Iterable[Habit]) -> None:
        data = []
        for h in habits:
            data.append({
                "id": h.id,
                "name": h.name,
                "periodicity": h.periodicity,
                "created_at": h.created_at.isoformat(),
                "completions": [c.isoformat() for c in h.completions],
            })
        os.makedirs(os.path.dirname(self.path) or ".", exist_ok=True)
        with open(self.path, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2)
    def init_schema(self) -> None:
        os.makedirs(os.path.dirname(self.path) or ".", exist_ok=True)

class SqliteHabitRepository:
    def __init__(self, db_path: str):
        self.db_path = db_path
    def _conn(self):
        return sqlite3.connect(self.db_path)
    def init_schema(self) -> None:
        with self._conn() as con:
            con.execute("""CREATE TABLE IF NOT EXISTS habits(
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                periodicity TEXT CHECK(periodicity IN ('daily','weekly')) NOT NULL,
                created_at TEXT NOT NULL
            )""")
            con.execute("""CREATE TABLE IF NOT EXISTS completions(
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                habit_id INTEGER NOT NULL,
                ts TEXT NOT NULL,
                FOREIGN KEY(habit_id) REFERENCES habits(id) ON DELETE CASCADE
            )""")
    def load(self) -> List[Habit]:
        with self._conn() as con:
            cur = con.execute("SELECT id, name, periodicity, created_at FROM habits ORDER BY id")
            habits = [Habit(id=r[0], name=r[1], periodicity=r[2], created_at=datetime.fromisoformat(r[3]), completions=[]) for r in cur.fetchall()]
            by_id = {h.id: h for h in habits}
            cur = con.execute("SELECT habit_id, ts FROM completions ORDER BY habit_id, ts")
            for hid, ts in cur.fetchall():
                if hid in by_id:
                    by_id[hid].completions.append(datetime.fromisoformat(ts))
            return habits
    def save(self, habits: Iterable[Habit]) -> None:
        habits = list(habits)
        with self._conn() as con:
            con.execute("PRAGMA foreign_keys=ON")

            # 1) Wenn keine Habits: DB leeren und fertig
            if not habits:
                con.execute("DELETE FROM completions")
                con.execute("DELETE FROM habits")
                return

            # 2) Existierende IDs ermitteln (aus Python-Objekten)
            current_ids = [h.id for h in habits if h.id is not None]

            # 3) Lösche DB-Einträge, die es in Python nicht mehr gibt (gelöschte Habits)
            #    -> vorsichtig mit leerer IN-Klausel
            if current_ids:
                placeholders = ",".join("?" for _ in current_ids)
                con.execute(f"DELETE FROM completions WHERE habit_id NOT IN ({placeholders})", current_ids)
                con.execute(f"DELETE FROM habits WHERE id NOT IN ({placeholders})", current_ids)
            else:
                # Es gibt nur neue Habits ohne IDs -> alles löschen
                con.execute("DELETE FROM completions")
                con.execute("DELETE FROM habits")

            # 4) Upsert für Habits (UPDATE falls id vorhanden, sonst INSERT)
            for h in habits:
                if h.id is None:
                    cur = con.execute(
                        "INSERT INTO habits(name, periodicity, created_at) VALUES (?,?,?)",
                        (h.name, h.periodicity, h.created_at.isoformat())
                    )
                    h.id = cur.lastrowid
                else:
                    con.execute(
                        "UPDATE habits SET name=?, periodicity=?, created_at=? WHERE id=?",
                        (h.name, h.periodicity, h.created_at.isoformat(), h.id)
                    )

            # 5) Completions für alle Habits neu schreiben (pro Habit vorher löschen)
            for h in habits:
                con.execute("DELETE FROM completions WHERE habit_id=?", (h.id,))
                for ts in h.completions:
                    con.execute(
                        "INSERT INTO completions(habit_id, ts) VALUES (?,?)",
                        (h.id, ts.isoformat())
                    )

