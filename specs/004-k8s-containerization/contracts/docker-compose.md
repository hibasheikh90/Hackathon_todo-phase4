# Contract: Docker Compose Service Definitions

**Feature**: 004-k8s-containerization

## Overview

Docker Compose file at project root (`docker-compose.yml`) defines services
for local development without Kubernetes.

## Service Definitions

### Backend

| Setting | Value |
|---------|-------|
| Build context | `./backend` |
| Dockerfile | `./backend/Dockerfile` |
| Port mapping | `8000:8000` |
| Environment | From `./backend/.env` via `env_file` |
| Health check | `GET http://localhost:8000/health` |
| Depends on | None (database is external Neon) |

### Frontend

| Setting | Value |
|---------|-------|
| Build context | `./frontend` |
| Dockerfile | `./frontend/Dockerfile` |
| Port mapping | `3000:3000` |
| Environment | `NEXT_PUBLIC_API_URL=http://backend:8000/api`, `NEXT_PUBLIC_BETTER_AUTH_URL=http://backend:8000` |
| Depends on | Backend (service healthy) |

## Network

- Both services on a shared Docker network (`todo-network`).
- Frontend references backend by Docker Compose service name: `backend`.

## Usage

```bash
# Build and start all services
docker compose up --build

# Stop all services
docker compose down

# Rebuild a specific service
docker compose build backend
```
