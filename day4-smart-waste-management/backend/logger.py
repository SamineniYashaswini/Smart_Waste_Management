import csv
import os
from datetime import datetime

LOG_PATH = os.path.join(os.path.dirname(__file__), "..", "waste_reports.csv")

FIELDNAMES = [
    "timestamp",
    "username",
    "raw_label",
    "inferred_label",
    "confidence",
    "city",
    "area",
    "latitude",
    "longitude",
    "image_filename"
]

def log_report(username, raw_label, inferred_label, confidence, city, area, latitude, longitude, image_filename):
    first_time = not os.path.exists(LOG_PATH)
    with open(LOG_PATH, "a", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=FIELDNAMES)
        if first_time:
            writer.writeheader()
        writer.writerow({
            "timestamp": datetime.utcnow().isoformat(),
            "username": username,
            "raw_label": raw_label,
            "inferred_label": inferred_label or "",
            "confidence": f"{confidence:.2f}",
            "city": city,
            "area": area,
            "latitude": latitude,
            "longitude": longitude,
            "image_filename": image_filename
        })
