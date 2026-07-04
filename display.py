"""
display.py — Live Terminal Dashboard
Renders a colour-coded, auto-refreshing system monitor in the terminal.
Run: python display.py
"""

import time
import os
from collector import snapshot


# ANSI colour codes — no external library needed
RESET  = "\033[0m"
BOLD   = "\033[1m"
GREEN  = "\033[92m"
YELLOW = "\033[93m"
RED    = "\033[91m"
CYAN   = "\033[96m"
GRAY   = "\033[90m"
WHITE  = "\033[97m"


def colour_for(percent):
    """Returns a colour based on how high the percentage is."""
    if percent < 60:
        return GREEN
    elif percent < 80:
        return YELLOW
    else:
        return RED


def progress_bar(percent, width=30):
    """
    Renders a text-based progress bar.
    e.g. [████████████░░░░░░░░░░░░░░░░░░]  42.0%
    """
    filled = int(width * percent / 100)
    bar = "█" * filled + "░" * (width - filled)
    colour = colour_for(percent)
    return f"{colour}[{bar}]{RESET} {colour}{percent:5.1f}%{RESET}"


def clear():
    """Clears the terminal screen (works on Mac, Linux, Windows)."""
    os.system("cls" if os.name == "nt" else "clear")


def render(data):
    """Prints a full dashboard frame from a snapshot dictionary."""
    cpu    = data["cpu"]
    mem    = data["memory"]
    disk   = data["disk"]
    net    = data["network"]
    alerts = data["alerts"]

    print(f"{BOLD}{CYAN}╔══════════════════════════════════════════════╗{RESET}")
    print(f"{BOLD}{CYAN}║       SYSTEM MONITOR — {data['timestamp']}  ║{RESET}")
    print(f"{BOLD}{CYAN}╚══════════════════════════════════════════════╝{RESET}\n")

    # CPU
    print(f"{BOLD}  CPU{RESET}")
    print(f"  Usage   {progress_bar(cpu['usage_percent'])}")
    print(f"  {GRAY}Cores: {cpu['core_count']}   Frequency: {cpu['frequency_mhz']} MHz{RESET}\n")

    # Memory
    print(f"{BOLD}  MEMORY (RAM){RESET}")
    print(f"  Usage   {progress_bar(mem['usage_percent'])}")
    print(f"  {GRAY}Used: {mem['used_gb']} GB / {mem['total_gb']} GB   "
          f"Available: {mem['available_gb']} GB{RESET}\n")

    # Disk
    print(f"{BOLD}  DISK{RESET}")
    print(f"  Usage   {progress_bar(disk['usage_percent'])}")
    print(f"  {GRAY}Used: {disk['used_gb']} GB / {disk['total_gb']} GB   "
          f"Free: {disk['free_gb']} GB{RESET}")
    print(f"  {GRAY}Total read: {disk['read_mb']} MB   Total write: {disk['write_mb']} MB{RESET}\n")

    # Network
    print(f"{BOLD}  NETWORK{RESET}")
    print(f"  {GRAY}Sent: {net['sent_mb']} MB   "
          f"Received: {net['received_mb']} MB{RESET}")
    print(f"  {GRAY}Packets sent: {net['packets_sent']:,}   "
          f"Packets received: {net['packets_recv']:,}{RESET}\n")

    # Alerts
    if alerts:
        print(f"{BOLD}  ALERTS{RESET}")
        for alert in alerts:
            print(f"  {RED}{alert}{RESET}")
    else:
        print(f"  {GREEN}✓  All systems normal{RESET}")

    print(f"\n{GRAY}  Refreshing every 2 seconds — press Ctrl+C to exit{RESET}")


def run(refresh_seconds=2):
    """Main loop — clears screen and re-renders every refresh_seconds."""
    print("Starting system monitor... (Ctrl+C to stop)")
    time.sleep(1)
    try:
        while True:
            data = snapshot()
            clear()
            render(data)
            time.sleep(refresh_seconds)
    except KeyboardInterrupt:
        print(f"\n{YELLOW}Monitor stopped.{RESET}")


if __name__ == "__main__":
    run()