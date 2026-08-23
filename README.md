# K8s Demo App 🐳

A minimal 3-tier app for teaching Docker & Kubernetes.

```
Frontend (nginx+HTML) ──▶ Backend (FastAPI) ──▶ PostgreSQL
                                 ▲
                           Migrator (Job)
```

## Project Structure

```
k8s-demo/
├── backend/
│   ├── main.py          # FastAPI: /health  /login  /users
│   ├── requirements.txt
│   └── Dockerfile
├── frontend/
│   ├── index.html       # Vanilla HTML/JS — login, users table, status dot
│   ├── nginx.conf
│   ├── entrypoint.sh    # injects BACKEND_URL at runtime (ConfigMap lesson)
│   └── Dockerfile
├── migrator/
│   ├── migrate.py       # Creates users table + seed data, waits for DB
│   └── Dockerfile
├── k8s/
│   ├── configmap.yaml   # All non-secret config
│   ├── secret.yaml      # Passwords
│   ├── postgres.yaml    # StatefulSet + headless Service
│   ├── migrator.yaml    # Job (runs once)
│   ├── backend.yaml     # Deployment + ClusterIP Service
│   └── frontend.yaml    # Deployment + NodePort Service (30080)
└── docker-compose.yml   # For local testing before K8s
```

## Environment Variables (the ConfigMap lesson)

| Variable     | Who uses it              | Source in K8s  |
|------------- |--------------------------|----------------|
| DB_HOST      | backend, migrator        | ConfigMap      |
| DB_PORT      | backend, migrator        | ConfigMap      |
| DB_NAME      | backend, migrator        | ConfigMap      |
| DB_USER      | backend, migrator        | ConfigMap      |
| DB_PASSWORD  | backend, migrator        | **Secret**     |
| ADMIN_USER   | backend                  | ConfigMap      |
| ADMIN_PASS   | backend                  | **Secret**     |
| BACKEND_URL  | frontend (entrypoint.sh) | ConfigMap      |

---

## Option 1 — Docker Compose (local dev)

```bash
docker compose up --build
```

- Frontend: http://localhost:3000
- Backend docs: http://localhost:8000/docs

Login: `admin` / `admin123`

---

## Option 2 — Kubernetes

### 1. Build & load images

```bash
# Build
docker build -t k8s-demo/backend:latest  ./backend
docker build -t k8s-demo/frontend:latest ./frontend
docker build -t k8s-demo/migrator:latest ./migrator

# Load into MicroK8s / kind / minikube
microk8s ctr images import <(docker save k8s-demo/backend:latest)
microk8s ctr images import <(docker save k8s-demo/frontend:latest)
microk8s ctr images import <(docker save k8s-demo/migrator:latest)

# OR for kind:
# kind load docker-image k8s-demo/backend:latest
# kind load docker-image k8s-demo/frontend:latest
# kind load docker-image k8s-demo/migrator:latest
```

### 2. Apply manifests (order matters)

```bash
kubectl apply -f k8s/configmap.yaml
kubectl apply -f k8s/secret.yaml
kubectl apply -f k8s/postgres.yaml

# Wait for postgres to be ready
kubectl wait --for=condition=ready pod -l app=postgres --timeout=60s

kubectl apply -f k8s/migrator.yaml

# Wait for migration job to complete
kubectl wait --for=condition=complete job/migrator --timeout=60s

kubectl apply -f k8s/backend.yaml
kubectl apply -f k8s/frontend.yaml
```

### 3. Access the app

```bash
# NodePort
http://<node-ip>:30080

# Or port-forward
kubectl port-forward svc/frontend-svc 3000:80
kubectl port-forward svc/backend-svc  8000:8000
```

---

## Teaching Checkpoints ✅

| Topic | Where to show it |
|-------|-----------------|
| Multi-stage / simple Dockerfiles | backend/, frontend/, migrator/ |
| Environment variables in containers | All three Dockerfiles |
| ConfigMap vs Secret | k8s/configmap.yaml vs k8s/secret.yaml |
| Init pattern (Job before Deployment) | migrator.yaml + deploy order |
| StatefulSet vs Deployment | postgres (StatefulSet) vs backend (Deployment) |
| PersistentVolumeClaim | postgres.yaml volumeClaimTemplates |
| Services: ClusterIP vs NodePort | backend-svc vs frontend-svc |
| Readiness probes | backend.yaml & postgres.yaml |
| Runtime config injection | frontend/entrypoint.sh |
