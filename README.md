# 🖥️ System Monitor

A live system monitoring tool built in Python. Tracks CPU, memory, disk, 
and network stats in real time — displayed as a colour-coded terminal 
dashboard and a Flask web interface.

Built as a portfolio project to learn systems programming, Python, 
and how software interacts with hardware.

---

## Demo

> Terminal dashboard refreshes every 2 seconds  
> Web dashboard auto-updates at http://localhost:5000
![System Monitor](screenshot.png)
---

## Tech Stack

- Python 3
- psutil — reads system metrics from the OS
- Flask — serves the web dashboard
- ANSI escape codes — colours the terminal display

---

## How to Run

```bash
git clone https://github.com/thelastpotatoalive/system-monitor.git
cd system-monitor
python -m venv venv
venv\Scripts\activate
pip install psutil flask
```

**Terminal dashboard:**
```bash
python display.py
```

**Web dashboard:**
```bash
python app.py
```
Then open http://localhost:5000 in your browser.

**CSV logger:**
```bash
python logger.py
```

---

## What I Learned

- How operating systems expose hardware metrics through system calls
- How to build a REST API with Flask and poll it from a frontend
- Why processes like `dwm.exe` sit at the top of memory usage
- Virtual environments, Git, and structuring a Python project properly

---

## Project Structure

```
system-monitor/
├── collector.py   # reads CPU, memory, disk, network via psutil
├── display.py     # live colour-coded terminal dashboard
├── app.py         # Flask web server + auto-updating dashboard
└── logger.py      # records snapshots to CSV every 5 seconds
```
