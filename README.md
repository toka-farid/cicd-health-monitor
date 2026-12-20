# CI/CD Health Monitor

A small, dependency-free Python service that demonstrates a complete DevOps
workflow: unit tests, Docker packaging, GitHub Actions CI/CD, image publishing
to GitHub Container Registry (GHCR), and Kubernetes deployment manifests with
health probes and resource limits.

The service exposes pipeline-health endpoints and a transparent heuristic
risk score for code changes, based on code churn, author experience, and test
results. The heuristic is intentionally simple and explainable; it is inspired
by my Master's research on intelligent CI/CD failure prediction using machine
learning at Menoufia University.

## Architecture

```
Developer push / PR
        |
        v
GitHub Actions CI  -- unit tests --> Docker build --> push to GHCR (main only)
        |
        v
Kubernetes Deployment (2 replicas, liveness/readiness probes, resource limits)
        |
        v
Service (ClusterIP) --> /health  /ready  /metrics  /api/pipelines  /api/evaluate
```

## Run locally

```bash
python3 app/main.py          # http://localhost:8000/health
python3 -m unittest discover -s tests -v
```

Or with Docker:

```bash
docker build -t cicd-health-monitor .
docker run --rm -p 8000:8000 cicd-health-monitor
# or: docker compose up --build
```

## API

| Endpoint | Method | Description |
|---|---|---|
| `/health` | GET | Liveness probe with uptime |
| `/ready` | GET | Readiness probe |
| `/metrics` | GET | Prometheus-style plain-text metrics |
| `/api/pipelines` | GET | Sample pipeline runs |
| `/api/evaluate` | POST | Heuristic risk score for a change |

Example:

```bash
curl -X POST http://localhost:8000/api/evaluate \
  -H 'Content-Type: application/json' \
  -d '{"files_changed": 12, "lines_changed": 480,
       "author_experience_years": 2, "tests_passed": 45, "tests_total": 50}'
# {"risk_score": 14, "risk_level": "low"}
```

## Deploy to Kubernetes

```bash
kubectl apply -f k8s/
kubectl rollout status deployment/cicd-health-monitor
kubectl port-forward svc/cicd-health-monitor 8000:80
```

## Tech stack

Python 3.12 (standard library only), Docker, GitHub Actions, GHCR,
Kubernetes, Prometheus-style metrics.

## Author

Toka Farid — DevOps & Cloud Engineer and Teaching Assistant.
[LinkedIn](https://www.linkedin.com/in/toka-farid/) ·
[GitHub](https://github.com/toka-farid)
