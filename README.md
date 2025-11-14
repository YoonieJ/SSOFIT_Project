# SSO-FIT Workout Log & Progress Analyzer

## ️Overview
I was inspired by my mom, who is a professional trainer. I wanted to build something simple yet useful that could help her and others keep track of workouts and progress in a smarter way.
This Python project is a **command-line workout tracker** that lets users record workouts,
view progress, and get simple recommendations for the next session.  
It was built as a **CS 313E final project** to demonstrate Python programming, algorithms, and data structures.

### Main Features
- Add, view, and analyze workouts.
- Automatic CSV save/load.
- Shows max weight per exercise.
- Suggests next weight using a **greedy algorithm**.
- Includes **unit tests** verifying core features.

---

## Data Structures & Algorithms used
| Concept | Usage |
|----------|--------|
| **List** | Stores all `WorkoutEntry` objects and per-exercise histories. |
| **Dictionary** | Maps exercise names → lists of workouts. |
| **Heap (priority queue)** | Finds the max weight quickly per exercise. |
| **Greedy algorithm** | Chooses next workout weight based on last performance. |

---
