"""
logger.py — CSV History Logger
Records system snapshots to a CSV file every N seconds.
Useful for spotting patterns over time (e.g. memory leak, scheduled job spikes).
Run: python logger.py
"""

import csv
import time
import os
from collector import snapshot

LOG_FILE = "system_log.csv"
INTERVAL = 5  # seconds between each log entry


def write_header(writer):
    writer.writerow([
        "timestamp",
        "cpu_percent", "cpu_freq_mhz",
        "mem_percent", "mem_used_gb", "mem_total_gb",
        "disk_percent", "disk_used_gb",
        "net_sent_mb", "net_recv_mb",
        "alerts"
    ])


def write_row(writer, data):
    writer.writerow([
        data["timestamp"],
        data["cpu"]["usage_percent"],
        data["cpu"]["frequency_mhz"],
        data["memory"]["usage_percent"],
        data["memory"]["used_gb"],
        data["memory"]["total_gb"],
        data["disk"]["usage_percent"],
        data["disk"]["used_gb"],
        data["network"]["sent_mb"],
        data["network"]["received_mb"],
        "; ".join(data["alerts"]) if data["alerts"] else "none"
    ])


def run(interval=INTERVAL, log_file=LOG_FILE):
    file_exists = os.path.isfile(log_file)

    print(f"Logging to {log_file} every {interval}s — Ctrl+C to stop")

    with open(log_file, "a", newline="") as f:
        writer = csv.writer(f)

        # Only write header if file is new
        if not file_exists:
            write_header(writer)

        try:
            while True:
                data = snapshot()
                write_row(writer, data)
                f.flush()  # Write to disk immediately, don't buffer
                print(f"  [{data['timestamp']}] CPU {data['cpu']['usage_percent']}%  "
                      f"MEM {data['memory']['usage_percent']}%  "
                      f"DISK {data['disk']['usage_percent']}%")
                time.sleep(interval)
        except KeyboardInterrupt:
            print(f"\nLogging stopped. Data saved to {log_file}")


if __name__ == "__main__":
    run()