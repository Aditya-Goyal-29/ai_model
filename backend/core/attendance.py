import csv
import os
from datetime import datetime

def mark_attendance(name, subject):
    file = "attendance.csv"

    now = datetime.now()
    date = now.strftime("%Y-%m-%d")
    time = now.strftime("%H:%M:%S")

    if not os.path.exists(file):
        with open(file, "w", newline="") as f:
            writer = csv.writer(f)
            writer.writerow(["Name", "Subject", "Date", "Time"])

    already_marked = False

    with open(file, "r") as f:
        reader = csv.reader(f)
        for row in reader:
            if len(row) > 2:
                if row[0] == name and row[1] == subject and row[2] == date:
                    already_marked = True
                    break

    if not already_marked:
        with open(file, "a", newline="") as f:
            writer = csv.writer(f)
            writer.writerow([name, subject, date, time])