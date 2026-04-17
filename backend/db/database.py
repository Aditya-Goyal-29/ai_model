from datetime import datetime
import os

FILE="data/attendance.csv"

def mark(name):
    now=datetime.now()

    if not os.path.exists("data"):
        os.makedirs("data")

    with open(FILE,"a") as f:
        f.write(f"{name},{now},{now.hour},{now.weekday()}\n")