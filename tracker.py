import csv
from datetime import datetime

class UsageTracker:
    def __init__(self, filename="usage_log.csv"):
        self.filename = filename

    def log_usage(self, room_name, usage_kwh):
        with open(self.filename, mode='a', newline='') as file:
            writer = csv.writer(file)
            writer.writerow([datetime.now(), room_name, usage_kwh])
    def get_monthly_usage(self):
     try:
        with open(self.filename, "r") as f:
            lines = f.readlines()
        total = 0
        for line in lines:
            parts = line.strip().split(",")
            if len(parts) == 3:
                total += float(parts[2])  # Usage column
        return total
     except FileNotFoundError:
        return 0        