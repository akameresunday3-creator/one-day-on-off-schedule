# Project: ONE DAY ON AND OFF SCHEDULE
# Interface type: CLI (command line interface)
# Interface design: ANSI
# Developer: Fredrick
# version 1.4.0

import calendar
import datetime
import json 
import os
import time

FILE = "my_schedule.json"

def file_size_kb():
    try:
        return os.path.getsize(FILE) / 1024
    except FileNotFoundError:
        return 0.0

class MyScheduleEngine:
    def __init__(self):
        self.forward = False
        self.loading_speed = 0.5
        self.height = 5
        self.width = 6
        self.colours = self.colour_type()
        self.data = self.load_data()
        self.today = datetime.date.today()

    def load_data(self):
        if os.path.exists(FILE):
            with open(FILE, "r") as f:
                try:
                    return json.load(f)
                except json.JSONDecodeError:
                    return {}
        return {}

    def save_data(self, record):
        with open(FILE, "w") as f:
            json.dump(record, f, indent=4)

    def clear_screen(self):
        os.system("cls" if os.name == "nt" else "clear")

    def clear(self):
        time.sleep(self.loading_speed)
        self.clear_screen()

    def colour_type(self):
        return {
            "white": "\033[47m",
            "blue": "\033[44m",
            "cyan": "\033[46m",
            "ash": "\033[100m",
            "red": "\033[41m",
            "pink": "\033[45m",
            "green": "\033[42m",
            "yellow": "\033[43m",
            "reset": "\033[0m",
        }

    def days_in_month(self, year, month):
        return calendar.monthrange(year, month)[1]

    def is_on_day(self, day):
        """Start date is an ON day. Then it alternates every day."""
        start = datetime.date.fromisoformat(self.data["start_date"])
        difference = (day - start).days
        return difference % 2 == 0

    def colour_for_day(self, day):
        if day == self.today:
            return self.colours["yellow"]
        if day == datetime.date.fromisoformat(self.data["start_date"]):
            return self.colours["ash"]
        if self.is_on_day(day):
            return self.colours[self.data["colour"]["on"]]
        return self.colours[self.data["colour"]["off"]]

    def tag_for_today(self):
        if self.is_on_day(self.today):
            return self.data["tab"]["tab_on"] or "Oh no, work again. I will try to study on my break."
        return self.data["tab"]["tab_off"] or "Rest for this hard work and study. What a great day."

    def output(self):
        space = " " * self.width
        year, month = self.today.year, self.today.month
        total_days = self.days_in_month(year, month)
        last_day = total_days if self.forward else self.today.day

        print("\n" * self.height)
        print(f"{space}{self.today.strftime('%Y / %B / %A / %d')}\n")

        cells = []
        for day_number in range(1, last_day + 1):
            day = datetime.date(year, month, day_number)
            colour = self.colour_for_day(day)
            cells.append(f"{colour} {day_number:>2} {self.colours['reset']}")

        for i in range(0, len(cells), 7):
            print(space + "   " + "".join(cells[i:i + 7]))

        today_colour = self.colours[self.data["colour"]["on" if self.is_on_day(self.today) else "off"]]
        print(f"\n{space}  {today_colour}  {self.colours['reset']} {self.tag_for_today()}")

    def choose_colour(self, colour_names, message):
        print(f"\n{message}")
        blocks = "".join(f"{self.colours[name]}   {self.colours['reset']}" for name in colour_names)
        numbers = "".join(f" {i + 1}  " for i in range(len(colour_names)))
        print(blocks)
        print(numbers)

        while True:
            choice = input("Enter colour number: ").strip()
            if choice.isdigit() and 1 <= int(choice) <= len(colour_names):
                return colour_names.pop(int(choice) - 1)
            print(f"Pick from 1 to {len(colour_names)}")

    def setup(self):
        space = " " * self.width
        total_days = self.days_in_month(self.today.year, self.today.month)

        while True:
            day = input(f"\n{space}Set your first working (ON) date this month (1-{total_days}): ").strip()
            if day.isdigit() and 1 <= int(day) <= total_days:
                start_date = datetime.date(self.today.year, self.today.month, int(day))
                break
            print(f"Date has to be from 1 to {total_days}")

        colour_names = [name for name in self.colours if name not in ("reset", "yellow", "ash")]
        off_colour = self.choose_colour(colour_names, "Choose colour for OFF days")
        tab_off = input("Add a tab for OFF days: ").strip()
        on_colour = self.choose_colour(colour_names, "Choose colour for ON days")
        tab_on = input("Add a tab for ON days: ").strip()

        self.data = {
            "start_date": start_date.isoformat(),
            "colour": {"on": on_colour, "off": off_colour},
            "tab": {"tab_on": tab_on, "tab_off": tab_off},
        }
        self.save_data(self.data)
        print(f"{space}Processing.......")
        self.clear()

    def details(self):
        print(f"""
Developed by Fredrick

This terminal helps one-day-on, one-day-off staff track their schedule.
It is lightweight and saves data in a JSON file.

File name: {FILE}
File size: {file_size_kb():.2f} KB
CLI: my_schedule
Design: ANSI
Developer: FREDRICK
Thank you for trying my script outside the sandbox environment.
""")
        input("Press Enter: ")

    def view_control(self):
        space = " " * self.width

        while True:
            self.clear()
            if self.data:
                self.output()

            print(f"\n{space}WELCOME TO YOUR SETUP")
            if not self.data:
                print(f"{space}{self.colours['blue']} Select: [S]setup | [D]details | [E]exit {self.colours['reset']}")
            else:
                view = "backward" if self.forward else "forward"
                print(f"{space}{self.colours['blue']} Select: [S]setup again | [D]details | [F]{view} view | [E]exit {self.colours['reset']}")

            option = input(f"{space}Enter: ").strip().lower()

            if not option:
                print(f"{space}Error: no input")
                time.sleep(1)
            elif option == "e":
                print(f"\n{space}Loading.....")
                self.clear()
                break
            elif option == "d":
                self.details()
            elif option == "s":
                self.setup()
            elif option == "f" and self.data:
                self.forward = not self.forward
            else:
                print(f"{space}Please pick a valid option")
                time.sleep(1)

if __name__ == "__main__":
    app = MyScheduleEngine()
    try:
        app.view_control()
    except Exception as error:
        print(f"""
--- Oops! Error: {error} ---
Hi guys, it seems there is an error, it meant due to the enivroment interface or match file in the systerm, try to delete |{FILE}| file type |DELETE| to remove file
Before then, let's play a game:

>>> MYSTERY QUESTION <<<
I work one day, I rest the next day, but I am never tired.
I have 31 faces in a month, but only one is yellow today.
You set my colour, but I decide your fate: ON or OFF.
What am I?

Hint: Check your my_schedule.json. The answer is inside you!

(delete) to remove {FILE}
A) Your Shift Calendar
B) Your Boss
C) Your Future
""")
        answer = input("Your mystery answer: ").strip().lower()
        if answer.lower()== "delete":
                os.remove(FILE)
            
        elif answer in ["a", "shift", "calendar"]:
            print("Correct! You cracked the mystery of the ONE DAY ON AND OFF SCHEDULE! - Fredrick")
        else:
            print(f"You said {answer}... interesting. The calendar still thinks it is a work day!")
        input("Press Enter to exit...")