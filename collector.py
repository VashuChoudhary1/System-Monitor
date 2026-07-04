"""
collector.py — System Monitor Data Collector
Gathers CPU, memory, disk, and network stats using psutil.
This is the data layer of the system monitor project.
"""

import psutil
import datetime


def get_cpu():
    """Returns CPU usage stats as a dictionary."""
    return {
        "usage_percent": psutil.cpu_percent(interval=1),   # % usage over 1 second
        "core_count": psutil.cpu_count(logical=True),      # logical cores (with hyperthreading)
        "frequency_mhz": round(psutil.cpu_freq().current, 1) if psutil.cpu_freq() else "N/A",
    }


def get_memory():
    """Returns RAM usage stats."""
    mem = psutil.virtual_memory()
    return {
        "total_gb":     round(mem.total / (1024 ** 3), 2),
        "used_gb":      round(mem.used  / (1024 ** 3), 2),
        "available_gb": round(mem.available / (1024 ** 3), 2),
        "usage_percent": mem.percent,
    }


def get_disk(path="/"):
    """Returns disk usage for the given mount point."""
    disk = psutil.disk_usage(path)
    io = psutil.disk_io_counters()
    return {
        "total_gb":      round(disk.total / (1024 ** 3), 2),
        "used_gb":       round(disk.used  / (1024 ** 3), 2),
        "free_gb":       round(disk.free  / (1024 ** 3), 2),
        "usage_percent": disk.percent,
        "read_mb":       round(io.read_bytes  / (1024 ** 2), 2) if io else "N/A",
        "write_mb":      round(io.write_bytes / (1024 ** 2), 2) if io else "N/A",
    }


def get_network():
    """Returns bytes sent and received since boot."""
    net = psutil.net_io_counters()
    return {
        "sent_mb":     round(net.bytes_sent / (1024 ** 2), 2),
        "received_mb": round(net.bytes_recv / (1024 ** 2), 2),
        "packets_sent": net.packets_sent,
        "packets_recv": net.packets_recv,
    }


def get_alerts(cpu, memory, disk, thresholds=None):
    """
    Compares metrics against thresholds and returns a list of alert strings.
    Default thresholds: CPU > 85%, Memory > 80%, Disk > 90%
    """
    if thresholds is None:
        thresholds = {"cpu": 85, "memory": 80, "disk": 90}

    alerts = []
    if cpu["usage_percent"] > thresholds["cpu"]:
        alerts.append(f"⚠️  HIGH CPU: {cpu['usage_percent']}% (threshold: {thresholds['cpu']}%)")
    if memory["usage_percent"] > thresholds["memory"]:
        alerts.append(f"⚠️  HIGH MEMORY: {memory['usage_percent']}% (threshold: {thresholds['memory']}%)")
    if disk["usage_percent"] > thresholds["disk"]:
        alerts.append(f"⚠️  HIGH DISK: {disk['usage_percent']}% (threshold: {thresholds['disk']}%)")
    return alerts


def snapshot():
    """
    Returns a complete system snapshot as a single dictionary.
    This is the main function other modules will call.
    """
    cpu    = get_cpu()
    memory = get_memory()
    disk   = get_disk()
    net    = get_network()
    alerts = get_alerts(cpu, memory, disk)

    return {
        "timestamp": datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "cpu":     cpu,
        "memory":  memory,
        "disk":    disk,
        "network": net,
        "alerts":  alerts,
    }

def get_top_processes(n=10):
    """Returns the top N processes by memory usage."""
    processes = []
    for proc in psutil.process_iter(['pid', 'name', 'memory_info']):
        try:
            mem_mb = round(proc.info['memory_info'].rss / (1024 ** 2), 1)
            processes.append({
                "name": proc.info['name'],
                "pid":  proc.info['pid'],
                "mem_mb": mem_mb
            })
        except (psutil.NoSuchProcess, psutil.AccessDenied):
            pass  # some system processes block access — just skip them

    # Sort by memory, return top N
    return sorted(processes, key=lambda x: x['mem_mb'], reverse=True)[:n]

# Quick test — run this file directly to see a snapshot
if __name__ == "__main__":
    import json
    data = snapshot()
    print(json.dumps(data, indent=2))