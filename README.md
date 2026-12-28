# ⚡ Pawan – DevOps Monitoring Dashboard

**A Real-Time Linux Infrastructure Monitoring Dashboard built with Python, Flask and Podman.**

PulseOps is a lightweight DevOps monitoring application designed to monitor Linux server infrastructure through a centralized web dashboard.

## 🚀 Features

- **CPU Monitoring:** Real-time CPU utilization and logical core information.
- **Memory Monitoring:** Total, used and available RAM.
- **Disk Monitoring:** Filesystem capacity and disk utilization.
- **Podman Monitoring:** Running and stopped container information.
- **System Information:** Hostname, operating system and architecture.
- **Application Health:** Health-check API endpoint.
- **Auto Refresh:** Dashboard metrics refresh automatically every 5 seconds.
- **CI Pipeline:** Automated testing using GitHub Actions.

## 🛠️ Technology Stack

| Technology | Purpose |
|---|---|
| Python 3.11+ | Programming Language |
| Flask | Web Framework |
| psutil | CPU, RAM and Disk Monitoring |
| Podman | Container Management |
| Gunicorn | Application Server |
| GitHub Actions | CI Automation |
| Ubuntu Linux | Operating System |

## 📁 Project Structure

```text
Devops-testing/
├── app.py
├── requirements.txt
├── Dockerfile
├── .dockerignore
├── .gitignore
├── README.md
└── .github/
    └── workflows/
        └── ci.yml
```

## ⚙️ Installation

### 1. Clone Repository

```bash
git clone https://github.com/pawanaku/Devops-testing.git
cd Devops-testing
```

### 2. Create Virtual Environment

```bash
python3 -m venv venv
source venv/bin/activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Install Podman

```bash
sudo apt update
sudo apt install -y podman
```

### 5. Run Application

```bash
python app.py
```

### 6. Access Dashboard

```text
http://localhost:5000
```

## 🔍 API Endpoints

| Endpoint | Description |
|---|---|
| `/` | Monitoring Dashboard |
| `/health` | Application Health |
| `/api/metrics` | CPU, RAM, Disk and Podman Metrics |
| `/api/system` | Server Information |

## 🐳 Podman Commands

Check containers:

```bash
podman ps -a
```

Check images:

```bash
podman images
```

Build application image:

```bash
podman build -t pulseops-dashboard .
```

Run application container:

```bash
podman run -d -p 5000:5000 --name pulseops pulseops-dashboard
```

## 🔄 CI Pipeline

GitHub Actions automatically performs:

1. Source code checkout.
2. Python environment setup.
3. Dependency installation.
4. Python syntax validation.
5. Application health testing.
6. Monitoring API testing.
7. Podman image build.
8. Container health validation.

## 🎯 Project Objective

The objective of PulseOps is to simplify Linux infrastructure monitoring by providing real-time visibility into server resources and container workloads through a centralized dashboard.

**Developed using Python, Flask, Linux and Podman.**
