#  Habit Tracking App  
**Object-Oriented and Functional Programming with Python (DLBDSOOFPP01)**  

---

##  Project Overview
The Habit Tracking App allows users to:
- Define and manage personal habits with **daily** or **weekly** periodicity  
- Mark completions (“check-offs”) and automatically track streaks  
- Analyse habits using functional, side-effect-free computations  
- Persist data locally using either **SQLite** (default) or **JSON**  

The project is organised into four main layers:
| Layer | Description |
|--------|--------------|
| **Domain (OO)** | Classes `Habit` and `HabitTracker` implement business logic such as due checks and streak calculation. |
| **Persistence** | Repository pattern with interchangeable backends (`SqliteHabitRepository`, `JsonHabitRepository`). |
| **Analytics (FP)** | Pure functions (e.g. `longest_streak_all`) compute statistics deterministically without mutating data. |
| **Interface (CLI)** | Interactive command-line interface for user interaction and feedback. |

---

##  Architecture Overview
```
CLI
 ├── uses ──> HabitTracker (Domain)
 │             ├── Habit (Entity)
 │             └── uses ──> HabitRepository (SQLite/JSON)
 └── uses ──> Analytics (Functional Module)
```

The code strictly separates concerns:  
- **OO logic** encapsulates rules within domain objects.  
- **FP analytics** performs pure data analysis.  
- **Persistence layer** handles all storage operations.  

---

##  Installation & Setup

### 1 Requirements
- Python 3.7 or newer  
- Optional: `pytest` for testing  

### 2 Create a virtual environment
```bash
python -m venv .venv
# Windows
.venv\Scripts\activate
# macOS/Linux
source .venv/bin/activate
```

### 3 (Optional) Install test dependencies
```bash
pip install -r requirements.txt
```

### 4 Run the application
in the code directory

```bash
python main.py
```
By default, the app uses **SQLite** and automatically creates a local `habits.db` file.

---

##  Command-Line Interface (CLI)

After launching, the following menu appears:

```
[1] Add Habit
[2] List Habits
[3] List by Periodicity
[4] Check Off
[5] Analyse Longest Streak (All / Single)
[6] Delete Habit
[7] Load fixtures (5 habits, 4 weeks)
[0] Exit
```

###  Typical Workflow
1. **Load demo data:** type `7` → loads 5 predefined habits with 4 weeks of data  
2. **List all habits:** type `2`  
3. **Analyse longest streak:** type `5` → choose `A` (all) or `S` (single habit)  
4. **Add your own habit:** type `1` → enter name + periodicity (`daily` or `weekly`)  
5. **Check off a habit:** type `4` → enter habit ID → optional ISO timestamp (`2025-10-29T20:00:00`)  

---

##  Persistence Configuration

### Default (SQLite)
No configuration required — data is stored in `habits.db`.

### Alternative (JSON)
If you prefer a file-based backend:
```bash
# PowerShell
$env:HABITS_BACKEND = "json"
$env:HABITS_JSON_PATH = ".\data\habits.json"
python main.py
```
```cmd
:: CMD version
set HABITS_BACKEND=json
set HABITS_JSON_PATH=.\data\habits.json
python main.py
```

---

##  Running Tests
All key components are covered by unit tests using `pytest`.

in the tests directory

```bash
python -m pytest -q
```

### Test coverage
| Module | Purpose |
|---------|----------|
| `test_habit.py` | Verifies daily & weekly streak logic |
| `test_analytics.py` | Validates functional analytics (pure functions) |
| `test_repository.py` | Tests SQLite persistence round-trip |

---

##  Predefined Fixtures
Select option `[7] Load fixtures` in the CLI to automatically insert demo data.  
The dataset includes:
| Name | Periodicity | Description |
|------|--------------|--------------|
| Drink 2 L Water | daily | 28 consecutive days completed |
| Study Python 30 min | daily | Includes gaps (tests streak breaks) |
| Brush Teeth (Evening) | daily | 1-week streak sample |
| Workout | weekly | Continuous weekly habit |
| Plan Groceries | weekly | Missed weeks for testing broken streaks |

---

##  Project Structure
```
app/
 ├── analytics.py       # Functional analytics (pure functions)
 ├── cli.py             # Command-line interface
 ├── fixtures.py        # Demo data loader (5 habits / 4 weeks)
 ├── models.py          # Domain model (Habit class)
 ├── repository.py      # SQLite & JSON repositories
 └── tracker.py         # HabitTracker (manages all habits)
tests/
 ├── test_habit.py
 ├── test_analytics.py
 └── test_repository.py
main.py                 # Program entry point
requirements.txt        # Test dependencies
README.md               # Project documentation
```

---

##  Future Enhancements
- Monthly and yearly periodicities  
- Extended analytics (success ratios, streak history, heatmaps)  
- CSV/JSON export of analytical reports  
- Optional GUI using Tkinter or a web interface (Flask)  
- Consistent UTC-based timestamp handling  

---

##  Lessons Learned
This project demonstrates how combining object-oriented and functional programming leads to clean, maintainable, and testable code.  
Encapsulating business logic in domain classes (`Habit`, `HabitTracker`) keeps rules close to the data, while pure functional analytics ensures predictable, reusable computations.  
The repository pattern cleanly isolates storage from application logic, allowing flexible data backends.  

---

##  Repository
**GitHub Repository:**  
[https://github.com/TimoFrankrone/oofpp_habits_project](https://github.com/TimoFrankrone/oofpp_habits_project)

