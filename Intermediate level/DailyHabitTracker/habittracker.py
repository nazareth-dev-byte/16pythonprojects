# Habit tracker: add daily habits, mark them done, and see streaks.
# Each habit is a dictionary with two keys:
#   "name" (text), "done_dates" (list of dates as text, e.g. "2026-10-21")
# A streak is the number of days in a row the habit was done, counting back from today.
# If today isn't done yet, counting starts from yesterday.
# All habits are kept in one list and saved to habits.json.

import json
from datetime import date, timedelta
HABITS_FILE = "habits.json"
DAYS_IN_WEEK = 7

def habit_exists(habits, name):
    for habit in habits:
        if habit["name"].lower() == name.lower():
            return True
    return False
def add_habit(habits, name):
    habit = {"name":name,
             "done_dates":[]}
    habits.append(habit)
def delete_habit(habits, index):
    habits.pop(index)
def is_done_on(habit, day_text):
    if day_text in habit["done_dates"]:
        return True
    else:
        return False
def mark_done(habit, day_text):
    if day_text in habit["done_dates"]:
        return False
    else:
        habit["done_dates"].append(day_text)
        return True

def current_streak(habit, today):
    done = set(habit["done_dates"])
    if today.isoformat() in done:
        day = today
    else:
        day = today - timedelta(days=1)
    streak = 0
    while day.isoformat() in done:
        streak += 1
        day = day - timedelta(days=1)
    return streak
def last_seven_days(today):
    days = []
    for n in range(DAYS_IN_WEEK - 1, -1, -1):
        days.append(today - timedelta(days=n))
    return days
def week_count(habit, days):
    count = 0
    for day in days:
        if day.isoformat() in habit["done_dates"]:
            count += 1
    return count

def save_habits(habits):
    file_path = HABITS_FILE
    with open(file=file_path, mode="w") as file:
        json.dump(habits, file)
def load_habits():
    try:
        file_path = HABITS_FILE
        with open(file=file_path, mode="r") as file:
            lhabits = json.load(file)
        if not isinstance(lhabits, list):
            return []
        return lhabits
    except FileNotFoundError:
        return []
    except json.JSONDecodeError:
        return []

def ask_text(prompt):
    while True:
        description = input(prompt).strip()
        if not description:
            print("Input cannot be empty, please input a valid description!")
            continue
        return description
def ask_yes_no(prompt):
    while True:
        decision = input(prompt).lower().strip()
        if decision == "y":
            return True
        elif decision == "n":
            return False
        else:
            print("Enter y or n.")
def ask_index(habits, action):
    if not habits:
        print("No habits yet.")
        return None
    try:
        index = input(f"Please enter the habit number to {action}: ")
        index = int(index)
        if index > len(habits):
            print("Value cannot exceed number of available habits.")
            return None
        if index < 1:
            print("Number must be 1 or more.")
            return None
    except ValueError:
        print("Error: Invalid input! Please enter a valid whole number.")
        return None
    return index - 1

def show_habit_list(habits):
    if not habits:
        print("No habits yet.")
        return None
    for number, habit in enumerate(habits, start=1):
        print(f"{number}. {habit["name"]}")
def show_today(habits, today):
    if not habits:
        print("No habits yet.")
        return None
    today_text = today.isoformat()
    done_count = 0
    for number, habit in enumerate(habits, start =1):
        if is_done_on(habit, today_text):
            mark = "X"
            done_count += 1
        else:
            mark = " "
        print(f"{number}. [{mark}] {habit['name']}")
    print(f"Done today: {done_count} of {len(habits)}")

def show_streaks(habits, today):
    if not habits:
        print("No habits yet.")
        return None
    for habit in habits:
        streak = current_streak(habit, today)
        if streak == 1:
            word = "day"
        else:
            word = "days"
        print(f"{habit['name']}: {streak} {word}")

def show_week(habits, today):
    if not habits:
        print("No habits yet.")
        return None
    days = last_seven_days(today)
    print(" " * 15, end="")
    for day in days:
        print(f"{day.strftime('%a'):>4}", end="")
    print()
    for habit in habits:
        print(f"{habit['name'][:15]:<15}", end="")
        for day in days:
            if is_done_on(habit, day.isoformat()):
                mark = "X"
            else:
                mark = "."
            print(f"{mark:>4}", end="")
        print()
    for habit in habits:
        count = week_count(habit, days)
        percent = count / DAYS_IN_WEEK * 100
        print(f"{habit['name']}: {count} of {DAYS_IN_WEEK} days ({percent:.0f}%)")

def undo_done(habit, day_text):
    if day_text in habit["done_dates"]:
        habit["done_dates"].remove(day_text)
        return True
    else:
        return False

def main():
    habits = load_habits()
    while True:
        print("**********HABIT TRACKER**********")
        menu = {1: "Add a habit.",
                2: "Mark a habit done today.",
                3: "View today.",
                4: "View streaks.",
                5: "View this week.",
                6: "Delete a habit.",
                7:"Undo today.",
                0: "Quit", }
        for key, value in menu.items():
            print(f"{key}. {value}")
        print("*********************************")
        today = date.today()

        option = input("Select one: ")

        if option == "1":
            name = ask_text("Habit name: ")
            if name is not None:
                duplicate = habit_exists(habits, name)
                if duplicate:
                    print("Habit already exists.")
                    continue
                else:
                    add_habit(habits, name)
                    save_habits(habits)
                    print("Habit added!")
        elif option == "2":
            if not habits:
                print("No habits yet.")
                continue
            show_habit_list(habits)
            index = ask_index(habits, "mark done")
            if index is None:
                continue
            habit = habits[index]
            if mark_done(habit, today.isoformat()):
                save_habits(habits)
                if current_streak(habit, today) == 1:
                    word = "day"
                else:
                    word = "days"
                print(f"{habit['name']} marked done for today. Streak: {current_streak(habit, today)} {word}.")
            else:
                print(f"{habit['name']} already marked done for today.")
        elif option == "3":
            print(f"**********TODAY ({today.isoformat()})**********")
            show_today(habits, today)
            print("***************************************")
        elif option == "4":
            print("**********STREAKS**********")
            show_streaks(habits, today)
            print("***************************")
        elif option == "5":
            print("**********THIS WEEK**********")
            show_week(habits, today)
            print("*****************************")
        elif option == "6":
            if not habits:
                print("No habits yet.")
                continue
            show_habit_list(habits)
            index = ask_index(habits, "delete")
            if index is None:
                continue
            confirmation = ask_yes_no("Are you sure?(y/n): ")
            if confirmation:
                delete_habit(habits, index)
                save_habits(habits)
                print("Habit deleted.")
            else:
                print("Habit not deleted.")
        elif option == "7":
            if not habits:
                print("No habits yet.")
                continue
            show_habit_list(habits)
            index = ask_index(habits, "undo")
            if index is None:
                continue
            if undo_done(habits[index], today.isoformat()):
                save_habits(habits)
                print(f"{habits[index]['name']}: today's mark removed.")
            else:
                print(f"{habits[index]['name']} wasn't marked today.")
        elif option == "0":
            print("Goodbye!")
            break
        else:
            print("Invalid choice.")

if __name__ == "__main__":
    main()