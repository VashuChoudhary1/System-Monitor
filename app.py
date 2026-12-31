"""
app.py — Web Dashboard
A Flask server that serves a live system monitor dashboard at http://localhost:5000
The page auto-refreshes every 3 seconds using JavaScript fetch().
Run: python app.py
"""

from flask import Flask, jsonify, render_template_string
from collector import snapshot, get_top_processes

app = Flask(__name__)




# Inline HTML template — no separate file needed for a simple project
DASHBOARD_HTML = """
<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>System Monitor</title>
  <style>
    * { box-sizing: border-box; margin: 0; padding: 0; }
    body { font-family: system-ui, sans-serif; background: #0f0f0f; color: #e0e0e0; padding: 24px; }
    h1 { font-size: 1.2rem; color: #7dd3fc; margin-bottom: 20px; letter-spacing: 0.05em; }
    .grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(280px, 1fr)); gap: 16px; }
    .card { background: #1a1a1a; border: 1px solid #2a2a2a; border-radius: 10px; padding: 20px; }
    .card h2 { font-size: 0.75rem; text-transform: uppercase; letter-spacing: 0.1em; color: #888; margin-bottom: 14px; }
    .metric { font-size: 2rem; font-weight: 600; margin-bottom: 6px; }
    .sub { font-size: 0.8rem; color: #666; }
    .bar-wrap { background: #2a2a2a; border-radius: 4px; height: 8px; margin: 10px 0 6px; overflow: hidden; }
    .bar { height: 8px; border-radius: 4px; transition: width 0.5s ease; }
    .green  { color: #4ade80; } .bar.green  { background: #4ade80; }
    .yellow { color: #facc15; } .bar.yellow { background: #facc15; }
    .red    { color: #f87171; } .bar.red    { background: #f87171; }
    .alerts { background: #1a1a1a; border: 1px solid #2a2a2a; border-radius: 10px; padding: 20px; margin-top: 16px; }
    .alerts h2 { font-size: 0.75rem; text-transform: uppercase; letter-spacing: 0.1em; color: #888; margin-bottom: 10px; }
    .alert-item { color: #fbbf24; font-size: 0.9rem; padding: 4px 0; }
    .ok { color: #4ade80; font-size: 0.9rem; }
    #timestamp { font-size: 0.75rem; color: #555; margin-bottom: 18px; }
  </style>
</head>
<body>
  <h1>⚡ SYSTEM MONITOR</h1>
  <div id="timestamp">Loading...</div>

  <div class="grid">
    <div class="card">
      <h2>CPU</h2>
      <div class="metric" id="cpu-pct">—</div>
      <div class="bar-wrap"><div class="bar" id="cpu-bar"></div></div>
      <div class="sub" id="cpu-sub">—</div>
    </div>
    <div class="card">
      <h2>Memory</h2>
      <div class="metric" id="mem-pct">—</div>
      <div class="bar-wrap"><div class="bar" id="mem-bar"></div></div>
      <div class="sub" id="mem-sub">—</div>
    </div>
    <div class="card">
      <h2>Disk</h2>
      <div class="metric" id="disk-pct">—</div>
      <div class="bar-wrap"><div class="bar" id="disk-bar"></div></div>
      <div class="sub" id="disk-sub">—</div>
    </div>
    <div class="card">
      <h2>Network</h2>
      <div class="metric" id="net-sent">—</div>
      <div class="sub">MB sent since boot</div>
      <div class="metric" id="net-recv" style="margin-top:10px">—</div>
      <div class="sub">MB received since boot</div>
    </div>
  </div>
  
  <div class="alerts">
    <h2>Top 10 Processes by Memory Usage</h2>

    <table style="width:100%; text-align:left; border-collapse:collapse;">
      <thead>
        <tr>
          <th style="padding:12px;">Process Name</th>
          <th style="padding:12px;">PID</th>
          <th style="padding:12px;">Memory (MB)</th>
        </tr>
      </thead>

      <tbody id="process-table">
        <tr>
          <td colspan="3" style="padding:12px;">Loading...</td>
        </tr>
      </tbody>
    </table>
  </div>

  <div class="alerts">
    <h2>Alerts</h2>
    <div id="alerts-body"><span class="ok">✓ All systems normal</span></div>
  </div>

  <script>
    function colourClass(pct) {
      if (pct < 60) return "green";
      if (pct < 80) return "yellow";
      return "red";
    }

    function updateBar(barId, metricId, pct) {
      const c = colourClass(pct);
      const bar = document.getElementById(barId);
      const metric = document.getElementById(metricId);
      bar.style.width = pct + "%";
      bar.className = "bar " + c;
      metric.className = "metric " + c;
      metric.textContent = pct.toFixed(1) + "%";
    }

    async function refresh() {
      try {
        const res = await fetch("/api/snapshot");
        const d = await res.json();

        document.getElementById("timestamp").textContent = "Last updated: " + d.timestamp;

        updateBar("cpu-bar",  "cpu-pct",  d.cpu.usage_percent);
        document.getElementById("cpu-sub").textContent =
          `${d.cpu.core_count} cores @ ${d.cpu.frequency_mhz} MHz`;

        updateBar("mem-bar", "mem-pct", d.memory.usage_percent);
        document.getElementById("mem-sub").textContent =
          `${d.memory.used_gb} GB used of ${d.memory.total_gb} GB`;

        updateBar("disk-bar", "disk-pct", d.disk.usage_percent);
        document.getElementById("disk-sub").textContent =
          `${d.disk.used_gb} GB used of ${d.disk.total_gb} GB`;

        document.getElementById("net-sent").textContent = d.network.sent_mb;
        document.getElementById("net-recv").textContent = d.network.received_mb;

        const alertsEl = document.getElementById("alerts-body");
        if (d.alerts.length === 0) {
          alertsEl.innerHTML = '<span class="ok">✓ All systems normal</span>';
        } else {
          alertsEl.innerHTML = d.alerts
            .map(a => `<div class="alert-item">${a}</div>`)
            .join("");
        }
      } catch (e) {
        console.error("Failed to fetch snapshot:", e);
      }
    }

async function refreshProcesses() {
  try {
    const response = await fetch("/api/processes");
    const processes = await response.json();

    const table = document.getElementById("process-table");
    table.replaceChildren();

    processes.forEach(process => {
      const row = document.createElement("tr");

      [process.name, process.pid, process.mem_mb].forEach(value => {
        const cell = document.createElement("td");
        cell.style.padding = "12px";
        cell.textContent = value;
        row.appendChild(cell);
      });

      table.appendChild(row);
    });

  } catch (error) {
    console.error("Process monitoring error:", error);
  }
}

refreshProcesses();
setInterval(refreshProcesses, 5000);


    // Fetch immediately, then every 3 seconds
    refresh();
    setInterval(refresh, 3000);
  </script>
</body>
</html>
"""


@app.route("/")
def index():
    return render_template_string(DASHBOARD_HTML)


@app.route("/api/snapshot")
def api_snapshot():
    """JSON endpoint — the frontend polls this every 3 seconds."""
    return jsonify(snapshot())

@app.route("/api/processes")
def api_processes():
    """Returns top 10 processes by memory usage."""
    return jsonify(get_top_processes(10))

if __name__ == "__main__":
    print("Starting web dashboard at http://localhost:5000")
    app.run(host="0.0.0.0", port=5000, debug=False)