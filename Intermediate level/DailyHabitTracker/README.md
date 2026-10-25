# Habit Tracker

A command-line program for tracking daily habits. Add habits, mark them done each day, and see your streaks and a weekly overview. Everything is saved between runs.

## Requirements

- Python 3.12 or newer
- No extra packages (it uses only the standard library: `json` and `datetime`)

## How to run

Open a terminal in the `habit_tracker` folder and run:

```
python habits.py
```

## Menu

```
**********HABIT TRACKER**********
1. Add a habit.
2. Mark a habit done today.
3. View today.
4. View streaks.
5. View this week.
6. Delete a habit.
7. Undo today.
0. Quit
*********************************
```

| Option | What it does |
|--------|--------------|
| 1 | Adds a new habit. Names must be unique (upper and lower case count as the same). |
| 2 | Marks a habit done for today and shows its new streak. A habit can only be marked once per day. |
| 3 | Shows which habits are done today and how many. |
| 4 | Shows the current streak of every habit. |
| 5 | Shows a grid of the last 7 days, with `X` for done and `.` for not done, plus a percentage for each habit. |
| 6 | Deletes a habit after asking for confirmation. |
| 7 | Removes today's mark from a habit, in case you marked it by mistake. |
| 0 | Quits. |

## Example

```
**********THIS WEEK**********
               Mon Tue Wed Thu Fri Sat Sun
Exercise         X   X   .   X   X   X   X
Read 10 pages    .   X   X   .   .   .   .
Exercise: 6 of 7 days (86%)
Read 10 pages: 2 of 7 days (29%)
*****************************
```

## How streaks work

A streak is the number of days in a row that a habit was done, counting back from today.

- If today is already marked, counting starts from today.
- If today is not marked yet, counting starts from yesterday, so an unfinished day does not reset your streak.
- Counting stops at the first day that was missed.

## How the data is stored

Each habit is a dictionary with two keys:

```python
{"name": "Exercise", "done_dates": ["2026-10-19", "2026-10-20", "2026-10-21"]}
```

The program stores the dates you did the habit and works out streaks from them, so no counter can get out of step. All habits are kept in one list and saved to `habits.json` in the folder where you run the program. The file is created the first time you save, and it is listed in `.gitignore` so personal data is not uploaded.

## Project structure

- Data functions (add, delete, mark done, streaks, weekly counts) take their inputs as parameters and do no printing or typing.
- Input helpers (`ask_text`, `ask_yes_no`, `ask_index`) check what the user types and ask again until it is valid.
- Display functions print the screens.
- `main()` connects them in a menu loop and is the only place that reads the current date, so the other functions can be tested with any date.