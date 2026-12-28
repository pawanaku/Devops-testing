
from flask import Flask, jsonify, render_template_string
import psutil
import docker
import platform
import socket
import time
import os
from datetime import datetime, timezone
from docker.errors import DockerException

app = Flask(__name__)

START_TIME = time.time()


# --------------------------------
# DOCKER CONNECTION
# --------------------------------

def get_docker_client():
    try:
        client = docker.from_env()
        client.ping()
        return client
    except DockerException:
        return None


# --------------------------------
# SYSTEM METRICS
# --------------------------------

def get_system_metrics():

    cpu = psutil.cpu_percent(interval=0.2)

    memory = psutil.virtual_memory()

    disk = psutil.disk_usage("/")

    return {
        "cpu": {
            "percent": cpu,
            "cores": psutil.cpu_count(logical=True)
        },

        "memory": {
            "total": round(memory.total / (1024 ** 3), 2),
            "used": round(memory.used / (1024 ** 3), 2),
            "available": round(memory.available / (1024 ** 3), 2),
            "percent": memory.percent
        },

        "disk": {
            "total": round(disk.total / (1024 ** 3), 2),
            "used": round(disk.used / (1024 ** 3), 2),
            "free": round(disk.free / (1024 ** 3), 2),
            "percent": disk.percent
        }
    }


# --------------------------------
# DOCKER CONTAINER INFORMATION
# --------------------------------

def get_docker_metrics():

    client = get_docker_client()

    if client is None:
        return {
            "available": False,
            "error": "Docker daemon unavailable or access denied",
            "total": 0,
            "running": 0,
            "stopped": 0,
            "containers": []
        }

    try:
        containers = client.containers.list(all=True)

        container_data = []

        running = 0
        stopped = 0

        for container in containers:

            status = container.status

            if status == "running":
                running += 1
            else:
                stopped += 1

            container_data.append({
                "name": container.name,
                "image": container.image.tags[0]
                    if container.image.tags else "untagged",
                "status": status,
                "id": container.short_id
            })

        return {
            "available": True,
            "total": len(containers),
            "running": running,
            "stopped": stopped,
            "containers": container_data
        }

    except DockerException:
        return {
            "available": False,
            "error": "Unable to retrieve Docker information",
            "total": 0,
            "running": 0,
            "stopped": 0,
            "containers": []
        }


# --------------------------------
# DASHBOARD UI
# --------------------------------

HTML = """
<!DOCTYPE html>
<html>
<head>

<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">

<title>Pawan | DevOps Monitoring</title>

<style>

* {
    margin: 0;
    padding: 0;
    box-sizing: border-box;
    font-family: Arial, sans-serif;
}

body {
    background: #0b1120;
    color: #e2e8f0;
    padding: 30px;
}

header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    flex-wrap: wrap;
    gap: 15px;
    margin-bottom: 35px;
}

h1 {
    color: #38bdf8;
    font-size: 32px;
}

.subtitle {
    color: #94a3b8;
    margin-top: 8px;
}

.status {
    background: #064e3b;
    color: #6ee7b7;
    padding: 12px 20px;
    border-radius: 25px;
    font-weight: bold;
}

.grid {
    display: grid;
    grid-template-columns:
    repeat(auto-fit, minmax(220px, 1fr));
    gap: 20px;
    margin-bottom: 30px;
}

.card {
    background: #172033;
    border: 1px solid #263449;
    border-radius: 14px;
    padding: 25px;
    transition: 0.3s;
}

.card:hover {
    transform: translateY(-4px);
    border-color: #38bdf8;
}

.card h3 {
    color: #94a3b8;
    font-size: 14px;
    margin-bottom: 15px;
}

.value {
    font-size: 29px;
    font-weight: bold;
    color: #38bdf8;
    overflow-wrap: anywhere;
}

.detail {
    color: #94a3b8;
    font-size: 13px;
    margin-top: 12px;
}

.section {
    background: #172033;
    border: 1px solid #263449;
    border-radius: 14px;
    padding: 25px;
    margin-bottom: 25px;
}

.section h2 {
    color: #38bdf8;
    margin-bottom: 22px;
}

.progress {
    background: #334155;
    height: 10px;
    border-radius: 20px;
    margin-top: 15px;
    overflow: hidden;
}

.bar {
    height: 100%;
    width: 0%;
    border-radius: 20px;
    transition: width 0.5s;
    background: #38bdf8;
}

.memory-bar {
    background: #a78bfa;
}

.disk-bar {
    background: #f59e0b;
}

.info {
    display: grid;
    grid-template-columns:
    repeat(auto-fit, minmax(220px, 1fr));
    gap: 20px;
}

.info p {
    color: #94a3b8;
    margin-bottom: 8px;
}

.info strong {
    overflow-wrap: anywhere;
}

.pipeline {
    display: flex;
    flex-wrap: wrap;
    gap: 12px;
}

.stage {
    background: #064e3b;
    color: #6ee7b7;
    padding: 18px;
    border-radius: 10px;
    flex: 1;
    min-width: 120px;
    text-align: center;
}

.stage span {
    display: block;
    margin-top: 8px;
    font-size: 13px;
}

table {
    width: 100%;
    border-collapse: collapse;
}

th, td {
    text-align: left;
    padding: 15px;
    border-bottom: 1px solid #334155;
}

th {
    color: #38bdf8;
}

td {
    color: #cbd5e1;
    overflow-wrap: anywhere;
}

.running {
    color: #6ee7b7;
}

.stopped {
    color: #fca5a5;
}

.error {
    color: #fca5a5;
}

footer {
    text-align: center;
    color: #64748b;
    margin-top: 35px;
}

@media(max-width: 600px) {
    body {
        padding: 15px;
    }

    h1 {
        font-size: 24px;
    }

    .section {
        overflow-x: auto;
    }
}

</style>
</head>

<body>

<header>

    <div>
        <h1>⚡ Pawan</h1>
        <p class="subtitle">DevOps Monitoring Control Center</p>
    </div>

    <div class="status" id="app-status">
        ● APPLICATION ONLINE
    </div>

</header>


<!-- SYSTEM METRICS -->

<div class="grid">

    <div class="card">
        <h3>CPU UTILIZATION</h3>
        <div class="value" id="cpu">--%</div>
        <div class="detail" id="cores">Loading...</div>
        <div class="progress">
            <div class="bar" id="cpu-bar"></div>
        </div>
    </div>

    <div class="card">
        <h3>RAM UTILIZATION</h3>
        <div class="value" id="ram">--%</div>
        <div class="detail" id="ram-detail">Loading...</div>
        <div class="progress">
            <div class="bar memory-bar" id="ram-bar"></div>
        </div>
    </div>

    <div class="card">
        <h3>DISK UTILIZATION (/)</h3>
        <div class="value" id="disk">--%</div>
        <div class="detail" id="disk-detail">Loading...</div>
        <div class="progress">
            <div class="bar disk-bar" id="disk-bar"></div>
        </div>
    </div>

    <div class="card">
        <h3>SERVER UPTIME</h3>
        <div class="value" id="uptime">Loading...</div>
        <div class="detail">Application uptime</div>
    </div>

</div>


<!-- DOCKER METRICS -->

<div class="section">

    <h2>🐳 Docker Monitoring</h2>

    <div class="grid">

        <div class="card">
            <h3>TOTAL CONTAINERS</h3>
            <div class="value" id="docker-total">--</div>
        </div>

        <div class="card">
            <h3>RUNNING CONTAINERS</h3>
            <div class="value" id="docker-running">--</div>
        </div>

        <div class="card">
            <h3>STOPPED CONTAINERS</h3>
            <div class="value" id="docker-stopped">--</div>
        </div>

    </div>

    <div id="docker-message" class="detail"></div>

    <table>
        <thead>
            <tr>
                <th>Container</th>
                <th>Image</th>
                <th>Status</th>
            </tr>
        </thead>

        <tbody id="container-list">
            <tr>
                <td colspan="3">Loading containers...</td>
            </tr>
        </tbody>
    </table>

</div>


<!-- SYSTEM INFORMATION -->

<div class="section">

    <h2>🖥️ Server Information</h2>

    <div class="info">

        <div>
            <p>Hostname</p>
            <strong>{{ hostname }}</strong>
        </div>

        <div>
            <p>Operating System</p>
            <strong>{{ system }}</strong>
        </div>

        <div>
            <p>Architecture</p>
            <strong>{{ architecture }}</strong>
        </div>

        <div>
            <p>Python Version</p>
            <strong>{{ python_version }}</strong>
        </div>

        <div>
            <p>CPU Cores</p>
            <strong>{{ cores }}</strong>
        </div>

        <div>
            <p>Refresh Interval</p>
            <strong>5 Seconds</strong>
        </div>

    </div>

</div>


<!-- PIPELINE -->

<div class="section">

    <h2>🚀 CI/CD Pipeline Overview</h2>

    <div class="pipeline">

        <div class="stage">
            ✓ Checkout
            <span>Source Code</span>
        </div>

        <div class="stage">
            ✓ Build
            <span>Docker Image</span>
        </div>

        <div class="stage">
            ✓ Test
            <span>Health Check</span>
        </div>

        <div class="stage">
            ✓ Deploy
            <span>Application</span>
        </div>

    </div>

    <p class="detail">
        Illustrative pipeline stages. Actual execution status
        is available in GitHub Actions.
    </p>

</div>


<footer>
    Pawan | Real-Time DevOps Server Monitoring
    <br><br>
    Last Updated: <span id="last-update">--</span>
</footer>


<script>

function setBar(id, value) {

    let bar = document.getElementById(id);

    let percentage = Math.max(0, Math.min(100, value));

    bar.style.width = percentage + "%";
}


function formatUptime(seconds) {

    let days = Math.floor(seconds / 86400);

    let hours = Math.floor((seconds % 86400) / 3600);

    let minutes = Math.floor((seconds % 3600) / 60);

    let secs = seconds % 60;

    return days + "d " + hours + "h " +
           minutes + "m " + secs + "s";
}


async function updateMetrics() {

    try {

        const response = await fetch("/api/metrics", {
            cache: "no-store"
        });

        if (!response.ok) {
            throw new Error("Metrics API returned " + response.status);
        }

        const data = await response.json();

        // CPU

        document.getElementById("cpu").innerText =
            data.system.cpu.percent + "%";

        document.getElementById("cores").innerText =
            data.system.cpu.cores + " Logical CPU Cores";

        setBar("cpu-bar", data.system.cpu.percent);


        // RAM

        document.getElementById("ram").innerText =
            data.system.memory.percent + "%";

        document.getElementById("ram-detail").innerText =
            data.system.memory.used + " GB used / " +
            data.system.memory.total + " GB total";

        setBar("ram-bar", data.system.memory.percent);


        // DISK

        document.getElementById("disk").innerText =
            data.system.disk.percent + "%";

        document.getElementById("disk-detail").innerText =
            data.system.disk.used + " GB used / " +
            data.system.disk.total + " GB total";

        setBar("disk-bar", data.system.disk.percent);


        // UPTIME

        document.getElementById("uptime").innerText =
            formatUptime(data.uptime_seconds);


        // DOCKER

        document.getElementById("docker-total").innerText =
            data.docker.total;

        document.getElementById("docker-running").innerText =
            data.docker.running;

        document.getElementById("docker-stopped").innerText =
            data.docker.stopped;

        document.getElementById("docker-message").innerText =
            data.docker.available
            ? "Docker daemon connected successfully"
            : data.docker.error;


        // CONTAINER TABLE

        let table = document.getElementById("container-list");

        table.replaceChildren();

        if (data.docker.containers.length === 0) {

            let row = document.createElement("tr");

            let cell = document.createElement("td");

            cell.colSpan = 3;

            cell.textContent = data.docker.available
                ? "No containers found"
                : "Docker information unavailable";

            row.appendChild(cell);

            table.appendChild(row);

        } else {

            data.docker.containers.forEach(container => {

                let row = document.createElement("tr");

                let name = document.createElement("td");
                name.textContent = container.name;

                let image = document.createElement("td");
                image.textContent = container.image;

                let status = document.createElement("td");
                status.textContent = container.status;

                status.className =
                    container.status === "running"
                    ? "running"
                    : "stopped";

                row.append(name, image, status);

                table.appendChild(row);

            });

        }

        document.getElementById("last-update").innerText =
            new Date().toLocaleTimeString();

        document.getElementById("app-status").innerText =
            "● APPLICATION ONLINE";

    } catch (error) {

        document.getElementById("app-status").innerText =
            "● METRICS ERROR";

        console.error(error);

    }

}


// Initial load and automatic refresh

updateMetrics();

setInterval(updateMetrics, 5000);

</script>

</body>
</html>
"""


# --------------------------------
# MAIN DASHBOARD ROUTE
# --------------------------------

@app.route("/")
def dashboard():

    return render_template_string(
        HTML,
        hostname=socket.gethostname(),
        system=platform.platform(),
        architecture=platform.machine(),
        python_version=platform.python_version(),
        cores=psutil.cpu_count(logical=True)
    )


# --------------------------------
# HEALTH CHECK API
# --------------------------------

@app.route("/health")
def health():

    return jsonify({
        "application": "Pawan",
        "status": "healthy",
        "timestamp": datetime.now(timezone.utc).isoformat()
    }), 200


# --------------------------------
# LIVE METRICS API
# --------------------------------

@app.route("/api/metrics")
def metrics():

    return jsonify({
        "system": get_system_metrics(),
        "docker": get_docker_metrics(),
        "uptime_seconds": int(time.time() - START_TIME),
        "timestamp": datetime.now(timezone.utc).isoformat()
    })


# --------------------------------
# SYSTEM API
# --------------------------------

@app.route("/api/system")
def system_info():

    return jsonify({
        "hostname": socket.gethostname(),
        "operating_system": platform.system(),
        "platform": platform.platform(),
        "architecture": platform.machine(),
        "python_version": platform.python_version(),
        "cpu_cores": psutil.cpu_count(logical=True)
    })


# --------------------------------
# APPLICATION START
# --------------------------------

if __name__ == "__main__":

    app.run(
        host="0.0.0.0",
        port=int(os.environ.get("PORT", 5000)),
        debug=False
    )

