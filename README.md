# Observable Notes API

A small notes web service that is packaged with Docker, built and tested automatically with GitHub Actions, and monitored with Prometheus, Grafana and Loki.

## What it does

The application is a simple notes API written with Python and Flask.

| Endpoint | Description |
|---|---|
| `GET /notes` | List all notes |
| `POST /notes` | Add a note (JSON body: `{"text": "hello"}`) |
| `GET /slow` | Slow request (2 seconds), used to see response time on the dashboard |
| `GET /boom` | Returns an error (HTTP 500) on purpose, used to see errors and alerts |
| `GET /health` | Health check, returns `{"status": "ok"}` |
| `GET /metrics` | Prometheus metrics |

The application writes logs as JSON with the levels INFO, WARNING and ERROR. Every log line also contains the student id from the `STUDENT_ID` environment variable.

## Tools

| Phase | Tool | Files |
|---|---|---|
| Packaging | Docker and Docker Compose | `Dockerfile`, `docker-compose.yml` |
| Deployment (CI/CD) | GitHub Actions | `.github/workflows/ci.yml` |
| Monitoring | Prometheus and Grafana | `prometheus/`, `grafana/` |
| Logging (bonus) | Grafana Loki and Grafana Alloy | `loki/`, `alloy/` |

## How the system works

1. The developer pushes code to GitHub.
2. GitHub Actions installs the dependencies, runs the tests, builds the Docker image and pushes it to GitHub Container Registry.
3. Docker Compose starts the application, Prometheus, Grafana, Loki and Alloy.
4. Prometheus reads `/metrics` from the application every 5 seconds.
5. Alloy reads the logs of the application container and sends them to Loki.
6. Grafana shows the metrics from Prometheus and the logs from Loki.

![architecture](docs/architecture.png)

## Requirements

- Docker Desktop (with Docker Compose)
- Git

## How to run

```bash
git clone https://github.com/SudeKr/observable-notes-api.git
cd observable-notes-api
docker compose up --build
```

To put a student id into every log line (PowerShell):

```powershell
$env:STUDENT_ID="YOUR_ID"
docker compose up --build
```

Stop everything with `Ctrl+C` and then `docker compose down`.

## Addresses

| Service | Address |
|---|---|
| Application | http://localhost:5000 |
| Prometheus | http://localhost:9090 |
| Grafana | http://localhost:3000 (default login: admin / admin) |
| Loki | http://localhost:3100/ready |

## Generate some traffic

Run this in PowerShell to create normal requests, errors and slow requests:

```powershell
1..30 | ForEach-Object { try { Invoke-WebRequest http://localhost:5000/boom -UseBasicParsing | Out-Null } catch {} ; Invoke-WebRequest http://localhost:5000/health -UseBasicParsing | Out-Null ; Invoke-WebRequest http://localhost:5000/notes -UseBasicParsing | Out-Null ; if ($_ % 5 -eq 0) { Invoke-WebRequest http://localhost:5000/slow -UseBasicParsing | Out-Null } ; Start-Sleep -Seconds 1 }
```

## Where to see the results

- **Metrics:** Grafana, Dashboards, "Observable Notes API - Monitoring" (set the time range to Last 15 minutes).
- **Targets:** http://localhost:9090/targets, the job `notes-app` must be UP.
- **Alerts:** http://localhost:9090/alerts (`HighErrorRate` and `AppDown`). `HighErrorRate` becomes Firing after about 30 seconds of continuous errors.
- **Logs:** Grafana, Explore, data source Loki, for example:
  - all logs: `{container="notes-app"}`
  - only errors: `{container="notes-app"} | json | level="ERROR"`
  - only warnings: `{container="notes-app"} | json | level="WARNING"`
  - text search: `{container="notes-app"} |= "Kasitli"`

## Run the tests

```bash
pip install -r requirements.txt
pytest
```

## Project structure

```
app.py                      the Flask application
test_app.py                 automated tests (pytest)
Dockerfile                  builds the application image
docker-compose.yml          starts all services together
.github/workflows/ci.yml    CI pipeline: build, test, package
prometheus/prometheus.yml   what and how often Prometheus scrapes
prometheus/alerts.yml       alert rules
grafana/provisioning/       data sources and dashboard loading
grafana/dashboards/         the dashboard definition (JSON)
loki/loki-config.yml        Loki settings
alloy/config.alloy          log collection settings
```