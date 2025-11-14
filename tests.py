import os
import unittest
from datetime import datetime
from tempfile import NamedTemporaryFile

# Import from your project file
# Make sure workout.py is in the same folder as this tests.py
from workout import (
    WorkoutEntry,
    WorkoutLog,
    ProgressAnalyzer,
    DATE_FORMAT,
)

class WorkoutLogTests(unittest.TestCase):
    def setUp(self):
        # Fresh log for every test
        self.log = WorkoutLog()
        self.analyzer = ProgressAnalyzer(self.log)

        # Helper dates
        self.d1 = datetime.strptime("2025-11-10", DATE_FORMAT)
        self.d2 = datetime.strptime("2025-11-11", DATE_FORMAT)
        self.d3 = datetime.strptime("2025-11-12", DATE_FORMAT)

        # Sample entries
        self.e1 = WorkoutEntry(self.d1, "Squat", 100.0, 8, 3)
        self.e2 = WorkoutEntry(self.d2, "Squat", 120.0, 6, 3)
        self.e3 = WorkoutEntry(self.d3, "Bench Press", 80.0, 10, 3)

    def test_add_and_history_order(self):
        # Add out of order to check sort-by-date behavior
        self.log.add_entry(self.e2)
        self.log.add_entry(self.e1)
        self.log.add_entry(self.e3)

        # Global entries sorted
        dates = [e.date for e in self.log.entries]
        self.assertEqual(dates, sorted(dates), "Entries should be sorted by date globally")

        # Per-exercise history sorted
        squat_hist = self.log.get_history("Squat")
        self.assertEqual([e.date for e in squat_hist], sorted([self.e1.date, self.e2.date]))

        # Distinct exercises
        self.assertCountEqual(self.log.get_exercises(), ["Bench Press", "Squat"])

    def test_get_max_weight(self):
        self.log.add_entry(self.e1)  # 100
        self.log.add_entry(self.e2)  # 120
        self.assertEqual(self.analyzer.get_max_weight("Squat"), 120.0)
        self.assertIsNone(self.analyzer.get_max_weight("Deadlift"))

    def test_suggest_next_weight_progress(self):
        # Last session has reps >= target => increase by step (default 5.0)
        self.log.add_entry(self.e3)  # Bench 80 x 10 reps
        suggestion = self.analyzer.suggest_next_weight("Bench Press")
        self.assertEqual(suggestion, 85.0)

    def test_suggest_next_weight_struggle(self):
        # Last session has reps < target => keep same weight
        self.log.add_entry(self.e1)  # Squat 100 x 8 reps (meets target)
        self.log.add_entry(self.e2)  # Squat 120 x 6 reps (below target)
        suggestion = self.analyzer.suggest_next_weight("Squat", target_reps=8, step=5.0)
        self.assertEqual(suggestion, 120.0)

    def test_recent_sessions(self):
        # Build 3 sessions for Squat
        eA = WorkoutEntry(self.d1, "Squat", 90.0, 10, 3)
        eB = WorkoutEntry(self.d2, "Squat", 95.0, 9, 3)
        eC = WorkoutEntry(self.d3, "Squat", 100.0, 8, 3)
        for e in [eA, eB, eC]:
            self.log.add_entry(e)

        last_two = self.analyzer.get_recent_sessions("Squat", k=2)
        self.assertEqual(len(last_two), 2)
        self.assertEqual([e.weight for e in last_two], [95.0, 100.0])

        none_hist = self.analyzer.get_recent_sessions("Deadlift", k=2)
        self.assertEqual(none_hist, [])

    def test_save_and_load_csv(self):
        # Add entries and save
        self.log.add_entry(self.e1)
        self.log.add_entry(self.e2)
        self.log.add_entry(self.e3)

        with NamedTemporaryFile(delete=False, suffix=".csv") as tmp:
            temp_name = tmp.name

        try:
            # Save current log
            self.log.save_to_file(temp_name)

            # Load into a fresh log
            new_log = WorkoutLog()
            new_log.load_from_file(temp_name)

            # Check counts and content
            self.assertEqual(len(new_log.entries), 3)
            self.assertCountEqual(new_log.get_exercises(), ["Bench Press", "Squat"])

            squat_hist = new_log.get_history("Squat")
            self.assertEqual(len(squat_hist), 2)
            self.assertAlmostEqual(squat_hist[0].weight, 100.0)
            self.assertAlmostEqual(squat_hist[1].weight, 120.0)

        finally:
            if os.path.exists(temp_name):
                os.remove(temp_name)

    def test_edge_no_history(self):
        # No entries for this exercise
        self.assertIsNone(self.analyzer.suggest_next_weight("Overhead Press"))
        self.assertIsNone(self.analyzer.get_max_weight("Overhead Press"))
        self.assertEqual(self.log.get_history("Overhead Press"), [])

if __name__ == "__main__":
    unittest.main()
