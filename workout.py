from __future__ import annotations

import csv
import os
from dataclasses import dataclass
from datetime import datetime
from typing import List, Dict, Optional
import heapq


DATA_FILE = "workouts.csv"
DATE_FORMAT = "%Y-%m-%d"


@dataclass
class WorkoutEntry:
    date: datetime
    exercise: str
    weight: float
    reps: int
    sets: int

    @classmethod
    def from_csv_row(cls, row: Dict[str, str]) -> "WorkoutEntry":
        """Create a WorkoutEntry from a CSV row dictionary."""
        date = datetime.strptime(row["date"], DATE_FORMAT)
        exercise = row["exercise"]
        weight = float(row["weight"])
        reps = int(row["reps"])
        sets = int(row["sets"])
        return cls(date=date, exercise=exercise, weight=weight, reps=reps, sets=sets)

    def to_csv_row(self) -> Dict[str, str]:
        """Convert entry to a dictionary suitable for csv.DictWriter."""
        return {
            "date": self.date.strftime(DATE_FORMAT),
            "exercise": self.exercise,
            "weight": str(self.weight),
            "reps": str(self.reps),
            "sets": str(self.sets),
        }

    def __str__(self) -> str:
        date_str = self.date.strftime(DATE_FORMAT)
        return f"{date_str} | {self.exercise:15} | {self.weight:6.1f} | reps: {self.reps:2} | sets: {self.sets:2}"


class WorkoutLog:
    def __init__(self) -> None:
        self.entries: List[WorkoutEntry] = []
        # Map exercise name -> list of entries for that exercise
        self.by_exercise: Dict[str, List[WorkoutEntry]] = {}

    def add_entry(self, entry: WorkoutEntry) -> None:
        """Add a new workout entry and update indices."""
        self.entries.append(entry)
        if entry.exercise not in self.by_exercise:
            self.by_exercise[entry.exercise] = []
        self.by_exercise[entry.exercise].append(entry)
        # Keep each exercise history sorted by date
        self.by_exercise[entry.exercise].sort(key=lambda e: e.date)
        # Also keep global entries sorted by date
        self.entries.sort(key=lambda e: e.date)

    def load_from_file(self, filename: str = DATA_FILE) -> None:
        """Load workout entries from a CSV file."""
        self.entries.clear()
        self.by_exercise.clear()
        if not os.path.exists(filename):
            # No file yet; start with empty log
            return
        with open(filename, mode="r", newline="", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            for row in reader:
                try:
                    entry = WorkoutEntry.from_csv_row(row)
                    self.entries.append(entry)
                except Exception:
                    # Skip malformed rows
                    continue
        # Build by_exercise index
        for entry in self.entries:
            if entry.exercise not in self.by_exercise:
                self.by_exercise[entry.exercise] = []
            self.by_exercise[entry.exercise].append(entry)
        # Sort lists
        self.entries.sort(key=lambda e: e.date)
        for ex in self.by_exercise:
            self.by_exercise[ex].sort(key=lambda e: e.date)

    def save_to_file(self, filename: str = DATA_FILE) -> None:
        """Save workout entries to a CSV file."""
        fieldnames = ["date", "exercise", "weight", "reps", "sets"]
        with open(filename, mode="w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            writer.writeheader()
            for entry in self.entries:
                writer.writerow(entry.to_csv_row())

    def get_exercises(self) -> List[str]:
        """Return a sorted list of all exercise names."""
        return sorted(self.by_exercise.keys())

    def get_history(self, exercise: str) -> List[WorkoutEntry]:
        """Return workout history for a given exercise, sorted by date."""
        return list(self.by_exercise.get(exercise, []))

    def is_empty(self) -> bool:
        return len(self.entries) == 0


class ProgressAnalyzer:
    def __init__(self, log: WorkoutLog) -> None:
        self.log = log

    def get_max_weight(self, exercise: str) -> Optional[float]:
        """Return the maximum weight ever used for the given exercise.
        
        Uses a heap (priority queue) to demonstrate an additional data structure.
        """
        history = self.log.get_history(exercise)
        if not history:
            return None

        # Build a max-heap using negative weights
        heap: List[float] = []
        for entry in history:
            heapq.heappush(heap, -entry.weight)

        max_weight = -heap[0] if heap else None
        return max_weight

    def get_recent_sessions(self, exercise: str, k: int = 3) -> List[WorkoutEntry]:
        """Return the last k sessions for an exercise."""
        history = self.log.get_history(exercise)
        if not history:
            return []
        return history[-k:]

    def suggest_next_weight(self, exercise: str, target_reps: int = 8, step: float = 5.0) -> Optional[float]:
        """Suggest the next weight for an exercise using a simple greedy rule.
        
        Greedy rule:
        - Look at the most recent session.
        - If reps >= target_reps, suggest increasing weight by 'step'.
        - Otherwise, suggest staying at the same weight.
        """
        history = self.log.get_history(exercise)
        if not history:
            # No history: no suggestion
            return None

        last = history[-1]
        if last.reps >= target_reps:
            return last.weight + step
        else:
            return last.weight  # maintain current weight


def parse_date(date_str: str) -> datetime:
    """Parse a date string in YYYY-MM-DD format. If empty, use today's date."""
    if not date_str.strip():
        return datetime.today()
    return datetime.strptime(date_str.strip(), DATE_FORMAT)


def prompt_float(prompt: str) -> float:
    while True:
        value_str = input(prompt).strip()
        try:
            value = float(value_str)
            if value <= 0:
                print("Please enter a positive number.")
                continue
            return value
        except ValueError:
            print("Invalid number. Please try again.")


def prompt_int(prompt: str) -> int:
    while True:
        value_str = input(prompt).strip()
        try:
            value = int(value_str)
            if value <= 0:
                print("Please enter a positive integer.")
                continue
            return value
        except ValueError:
            print("Invalid integer. Please try again.")


def add_new_entry(log: WorkoutLog) -> None:
    print("\nAdd a new workout entry")
    print("-----------------------")
    date_input = input("Date (YYYY-MM-DD, leave blank for today): ")
    try:
        date = parse_date(date_input)
    except ValueError:
        print("Invalid date format. Please use YYYY-MM-DD.")
        return

    exercise = input("Exercise name: ").strip()
    if not exercise:
        print("Exercise name cannot be empty.")
        return

    weight = prompt_float("Weight (e.g., 100): ")
    reps = prompt_int("Reps per set: ")
    sets = prompt_int("Number of sets: ")

    entry = WorkoutEntry(date=date, exercise=exercise, weight=weight, reps=reps, sets=sets)
    log.add_entry(entry)
    print("Entry added successfully!\n")


def view_exercise_history(log: WorkoutLog) -> None:
    if log.is_empty():
        print("\nNo workout data yet.\n")
        return

    exercises = log.get_exercises()
    if not exercises:
        print("\nNo exercises found.\n")
        return

    print("\nAvailable exercises:")
    for idx, ex in enumerate(exercises, start=1):
        print(f"{idx}. {ex}")
    choice = input("Select an exercise by number (or press Enter to cancel): ").strip()
    if not choice:
        return
    try:
        idx = int(choice)
        if idx < 1 or idx > len(exercises):
            print("Invalid selection.\n")
            return
    except ValueError:
        print("Invalid selection.\n")
        return

    exercise = exercises[idx - 1]
    history = log.get_history(exercise)
    print(f"\nHistory for '{exercise}':")
    print("DATE       | EXERCISE        | WEIGHT | REPS | SETS")
    print("-----------+-----------------+--------+------+-----")
    for entry in history:
        date_str = entry.date.strftime(DATE_FORMAT)
        print(f"{date_str} | {entry.exercise:15} | {entry.weight:6.1f} | {entry.reps:4d} | {entry.sets:3d}")
    print()


def show_max_weight(log: WorkoutLog, analyzer: ProgressAnalyzer) -> None:
    if log.is_empty():
        print("\nNo workout data yet.\n")
        return

    exercise = input("Enter exercise name to check max weight: ").strip()
    if not exercise:
        print("Exercise name cannot be empty.\n")
        return

    max_w = analyzer.get_max_weight(exercise)
    if max_w is None:
        print(f"No history found for exercise '{exercise}'.\n")
    else:
        print(f"Maximum weight for '{exercise}' so far: {max_w:.1f}\n")


def show_suggested_weight(log: WorkoutLog, analyzer: ProgressAnalyzer) -> None:
    if log.is_empty():
        print("\nNo workout data yet.\n")
        return

    exercise = input("Enter exercise name for suggestion: ").strip()
    if not exercise:
        print("Exercise name cannot be empty.\n")
        return

    suggestion = analyzer.suggest_next_weight(exercise)
    if suggestion is None:
        print(f"No history found for exercise '{exercise}'.\n")
    else:
        print(f"Suggested next weight for '{exercise}': {suggestion:.1f}\n")


def main() -> None:
    log = WorkoutLog()
    log.load_from_file(DATA_FILE)
    analyzer = ProgressAnalyzer(log)

    while True:
        print("==== Workout Log & Progress Analyzer ====")
        print("1. Add new workout entry")
        print("2. View exercise history")
        print("3. Show max weight for an exercise")
        print("4. Suggest next weight for an exercise")
        print("5. List all exercises")
        print("6. Save and exit")
        choice = input("Choose an option (1-6): ").strip()

        if choice == "1":
            add_new_entry(log)
        elif choice == "2":
            view_exercise_history(log)
        elif choice == "3":
            show_max_weight(log, analyzer)
        elif choice == "4":
            show_suggested_weight(log, analyzer)
        elif choice == "5":
            exs = log.get_exercises()
            if not exs:
                print("\nNo exercises recorded yet.\n")
            else:
                print("\nExercises:")
                for ex in exs:
                    print(f"- {ex}")
                print()
        elif choice == "6":
            log.save_to_file(DATA_FILE)
            print("Data saved. Goodbye!")
            break
        else:
            print("Invalid choice. Please try again.\n")


if __name__ == "__main__":
    main()
