# Quickstart: Phase 4 — Containerization and Minikube Deployment

**Feature**: 004-k8s-containerization
**Date**: 2026-02-09

## Prerequisites

- Docker Desktop (or Docker Engine) installed
- Minikube installed (`minikube version` >= 1.30)
- kubectl installed (`kubectl version --client`)
- Helm installed (`helm version` >= 3.12)
- Access to the Neon PostgreSQL database (connection string)
- OpenAI API key

## Option A: Docker Compose (without Kubernetes)

```bash
# 1. Copy environment files
cp backend/.env.example backend/.env   # Edit with your credentials
# (Or use your existing backend/.env)

# 2. Build and start
docker compose up --build

# 3. Access
# Frontend: http://localhost:3000
# Backend:  http://localhost:8000
# Health:   http://localhost:8000/health
```

## Option B: Minikube Deployment (full Kubernetes)

```bash
# 1. Start Minikube
minikube start --cpus=4 --memory=4096

# 2. Enable Ingress addon
minikube addons enable ingress

# 3. Build Docker images
docker build -t todo-backend:latest ./backend
docker build -t todo-frontend:latest ./frontend

# 4. Load images into Minikube
minikube image load todo-backend:latest
minikube image load todo-frontend:latest

# 5. Create Kubernetes Secret (from your .env values)
kubectl create secret generic todo-secrets \
  --from-literal=DATABASE_URL='your-neon-connection-string' \
  --from-literal=BETTER_AUTH_SECRET='your-jwt-secret' \
  --from-literal=OPENAI_API_KEY='your-openai-key'

# 6. Deploy with Helm
helm install todo-app ./helm/todo-app

# 7. Verify pods are running
kubectl get pods -w
# Wait for all pods to show Running with READY 1/1

# 8. Configure local DNS
# Add to hosts file (run as Administrator on Windows):
#   <minikube-ip> todo.local
# Get Minikube IP:
minikube ip

# 9. Access the application
# Frontend: http://todo.local
# Backend API: http://todo.local/api/

# Alternative (without Ingress): use port-forward
kubectl port-forward svc/todo-frontend 3000:3000
kubectl port-forward svc/todo-backend 8000:8000
```

## Teardown

```bash
# Remove Helm release
helm uninstall todo-app

# Delete secrets
kubectl delete secret todo-secrets

# Stop Minikube
minikube stop
```

## Troubleshooting

| Symptom | Cause | Fix |
|---------|-------|-----|
| Pod stuck in `ImagePullBackOff` | Image not loaded into Minikube | Run `minikube image load <image>` |
| Pod `CrashLoopBackOff` | Missing env vars or bad DB connection | Check `kubectl logs <pod>` and verify secrets |
| Ingress not routing | Addon not enabled or hosts file missing | `minikube addons enable ingress` + update hosts |
| Frontend can't reach backend | Wrong `BACKEND_URL` in ConfigMap | Verify ConfigMap has `http://todo-backend:8000` |
