import csv
import os

FILE = "accuracy.csv"

def update_accuracy(signal, actual_move):
    win = 1 if signal == actual_move else 0

    exists = os.path.exists(FILE)

    with open(FILE, "a", newline="") as f:
        writer = csv.writer(f)
        if not exists:
            writer.writerow(["Signal", "Actual", "Win"])
        writer.writerow([signal, actual_move, win])

def accuracy_percentage():
    if not os.path.exists(FILE):
        return 0.0

    wins = total = 0
    with open(FILE, "r") as f:
        reader = csv.DictReader(f)
        for row in reader:
            wins += int(row["Win"])
            total += 1

    return round((wins / total) * 100, 2) if total > 0 else 0.0
