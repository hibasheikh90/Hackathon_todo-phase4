# Implementation Plan: Phase 4 — Containerization and Local Kubernetes (Minikube) Orchestration

**Branch**: `004-k8s-containerization` | **Date**: 2026-02-09 | **Spec**: [spec.md](./spec.md)
**Input**: Feature specification from `specs/004-k8s-containerization/spec.md`

## Summary

Transform the multi-tier Todo application (Next.js frontend, FastAPI backend with embedded MCP server) into a containerized, cloud-native system deployed on a local Minikube cluster. This involves creating production-quality Dockerfiles with multi-stage builds, a Docker Compose file for local development, and a Helm chart for Kubernetes deployment with proper Secrets, ConfigMaps, health probes, and Ingress routing via `todo.local`.

## Technical Context

**Language/Version**: Python 3.13+ (backend), TypeScript/Node 22+ (frontend)
**Primary Dependencies**: FastAPI 0.115+, uvicorn, SQLModel, asyncpg, mcp[cli] 1.26+, openai-agents 0.8+, Next.js 16.1, React 19.2, @openai/chatkit-react 1.4
**Storage**: Neon Serverless PostgreSQL (external SaaS — not containerized)
**Testing**: Docker build verification, `helm lint`, `kubectl apply --dry-run`, pod health check validation
**Target Platform**: Local Minikube cluster (Linux containers on Windows/macOS host)
**Project Type**: Web application — monorepo with `backend/` and `frontend/` directories
**Performance Goals**: All pods Running within 120s of deployment, images build in under 5 min each
**Constraints**: No secrets in version control, non-root container users, pinned base images, idempotent deployment
**Scale/Scope**: Single-replica deployments for local Minikube; Helm values support future multi-replica override

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

| # | Principle | Status | Notes |
|---|-----------|--------|-------|
| I | Spec-Driven Development | PASS | Spec exists at `specs/004-k8s-containerization/spec.md` |
| II | AI-Native Development | PASS | All artifacts generated through Claude Code |
| III | Reusable Intelligence | PASS | Helm chart is parameterized and reusable; Dockerfiles follow templated patterns |
| IV | Full-Stack Integration | PASS | Using mandated stack: Next.js, FastAPI, Docker, Helm, Minikube |
| V | Security-First | PASS | K8s Secrets for credentials, non-root containers, no embedded secrets |
| VI | Cloud-Native Architecture | PASS | Health check endpoints, containerized services, Helm-based deployment |
| VII | MCP-First Tool Architecture | PASS | MCP server preserved as stdio subprocess inside backend container (no changes to MCP layer) |
| VIII | Stateless Conversational AI | PASS | No changes to chat architecture — database-backed persistence maintained |
| IX | AI Agent Behavior | PASS | No changes to agent behavior — works identically in containers |
| X | Container-First Packaging | PASS | Multi-stage Dockerfiles, .dockerignore, non-root user, Docker Compose provided |
| XI | K8s-Native with Helm | PASS | Helm chart with Deployments, Services, ConfigMaps, Secrets, Ingress, probes |
| XII | AIOps | ADVISORY | kubectl-ai/Kagent SHOULD be leveraged; not required for initial implementation |

**Gate result**: PASS — all mandatory principles satisfied.

## Project Structure

### Documentation (this feature)

```text
specs/004-k8s-containerization/
├── plan.md              # This file
├── spec.md              # Feature specification
├── research.md          # Phase 0 research output
├── data-model.md        # Infrastructure entity model
├── quickstart.md        # Developer quickstart guide
├── contracts/           # Interface contracts
│   ├── health-endpoint.md
│   ├── helm-values.md
│   └── docker-compose.md
└── checklists/
    └── requirements.md  # Spec quality checklist
```

### Source Code (repository root)

```text
backend/
├── Dockerfile              # NEW: Multi-stage Python 3.13-slim build
├── .dockerignore           # NEW: Exclude __pycache__, .git, .env, venv, etc.
├── src/
│   ├── main.py             # MODIFIED: Add /health endpoint
│   ├── api/                # Existing — unchanged
│   ├── agent/              # Existing — unchanged (MCP subprocess runs inside container)
│   ├── mcp/                # Existing — unchanged (stdio transport, same process)
│   ├── database.py         # Existing — unchanged
│   ├── models/             # Existing — unchanged
│   └── services/           # Existing — unchanged
├── requirements.txt        # Existing — unchanged
└── tests/                  # Existing — unchanged

frontend/
├── Dockerfile              # NEW: Multi-stage Node 22-slim build with standalone output
├── .dockerignore           # NEW: Exclude node_modules, .next, .git, etc.
├── next.config.ts          # MODIFIED: Backend URL via env var for containerized mode
├── src/                    # Existing — unchanged
├── package.json            # Existing — unchanged
└── public/                 # Existing — unchanged

helm/
└── todo-app/               # NEW: Helm chart
    ├── Chart.yaml
    ├── values.yaml
    └── templates/
        ├── _helpers.tpl
        ├── backend-deployment.yaml
        ├── backend-service.yaml
        ├── frontend-deployment.yaml
        ├── frontend-service.yaml
        ├── configmap.yaml
        ├── secret.yaml         # Template only — no actual values
        ├── ingress.yaml
        └── NOTES.txt

docker-compose.yml          # NEW: Local multi-service development
```

**Structure Decision**: Extends existing web application structure (backend/ + frontend/) with infrastructure artifacts at the root level (docker-compose.yml) and in a new `helm/` directory. No changes to existing source directories except adding health endpoints and making backend URL configurable.

## Architecture Decisions

### AD-1: MCP Server as Embedded Subprocess (Not Separate Pod)

The MCP server uses stdio transport and is spawned by the backend's chat agent as a Python subprocess. It shares the backend's Python interpreter, packages, database connection, and environment variables. Containerizing it separately would require rewriting the transport layer. **Decision**: MCP server stays inside the backend container.

**Impact on manifests**: Only 2 Deployments needed (frontend, backend) instead of 3. The backend container must have the full Python environment including MCP dependencies.

### AD-2: Next.js Standalone Output Mode

Enable `output: "standalone"` in `next.config.ts` to produce a self-contained Node.js server. This reduces the Docker image from ~500MB (full node_modules) to ~100MB. The standalone output includes only the files needed to run the server.

### AD-3: Backend URL Configuration

The frontend's `next.config.ts` currently hardcodes `http://localhost:8000` for API rewrites. This must be configurable via environment variable so that in Kubernetes, it resolves to the backend Service DNS name (`http://todo-backend:8000`). At build time in Docker, this URL is baked into the Next.js server config.

### AD-4: Two-Service Kubernetes Architecture

```
                    ┌─────────────────────┐
                    │     Ingress          │
                    │  (todo.local)        │
                    └───────┬─────────────┘
                           │
              ┌────────────┼────────────┐
              │ /api/*     │ /*         │
              ▼            ▼            │
     ┌────────────┐  ┌────────────┐    │
     │  Backend   │  │  Frontend  │    │
     │  Service   │  │  Service   │    │
     │ ClusterIP  │  │ ClusterIP  │    │
     └─────┬──────┘  └─────┬──────┘    │
           │               │            │
     ┌─────┴──────┐  ┌─────┴──────┐    │
     │  Backend   │  │  Frontend  │    │
     │    Pod     │  │    Pod     │    │
     │ ┌────────┐ │  │            │    │
     │ │FastAPI │ │  │  Next.js   │    │
     │ │ +MCP   │ │  │  Server    │    │
     │ └────────┘ │  │            │    │
     └─────┬──────┘  └────────────┘    │
           │                            │
     ┌─────┴──────┐                    │
     │  Neon DB   │                    │
     │ (external) │                    │
     └────────────┘                    │
```

### AD-5: Helm Chart Organization

Single Helm chart (`todo-app`) containing all resources. This keeps the deployment atomic — `helm install` creates everything, `helm uninstall` removes everything. Values override points for image tags, replicas, resource limits, and environment-specific URLs.

## Component Implementation Details

### Backend Dockerfile

- **Base**: `python:3.13-slim` (pinned to specific patch version)
- **Stage 1** (builder): Install pip dependencies into a virtual env
- **Stage 2** (runtime): Copy venv + source code, create non-root user, expose port 8000
- **Entry point**: `uvicorn src.main:app --host 0.0.0.0 --port 8000`
- **Health check**: `HEALTHCHECK CMD curl -f http://localhost:8000/health || exit 1`
- **MCP server**: Included automatically — same Python environment, same source tree

### Frontend Dockerfile

- **Base**: `node:22-slim` (pinned to specific patch version)
- **Stage 1** (deps): `npm ci` to install dependencies
- **Stage 2** (builder): `npm run build` with `output: "standalone"` in next.config.ts
- **Stage 3** (runtime): Copy standalone output + static + public, create non-root user, expose port 3000
- **Entry point**: `node server.js` (Next.js standalone server)
- **Build arg**: `NEXT_PUBLIC_API_URL` to configure backend URL at build time

### Backend /health Endpoint

- Added to `backend/src/main.py` as a new route
- No authentication required (cluster-internal probes)
- Performs lightweight DB check (`SELECT 1` via async session)
- Returns `{"status": "healthy", "service": "todo-backend", "database": "connected"}` on success
- Returns 503 with `{"status": "unhealthy", ...}` on failure

### Frontend next.config.ts Changes

- Add `output: "standalone"` for Docker optimization
- Make rewrite destination configurable: `process.env.BACKEND_URL || "http://localhost:8000"`

### Helm Chart Templates

| Template | Resource | Purpose |
|----------|----------|---------|
| `backend-deployment.yaml` | Deployment | Backend pods with health probes, resource limits, env from Secret/ConfigMap |
| `backend-service.yaml` | Service (ClusterIP) | Stable endpoint for backend (port 8000) |
| `frontend-deployment.yaml` | Deployment | Frontend pods with health probes, resource limits |
| `frontend-service.yaml` | Service (ClusterIP) | Stable endpoint for frontend (port 3000) |
| `configmap.yaml` | ConfigMap | Non-sensitive config: backend URL, token expiry |
| `secret.yaml` | Secret | Template with placeholders (actual values via `kubectl create secret`) |
| `ingress.yaml` | Ingress | Route `todo.local` → frontend, `todo.local/api/*` → backend |
| `NOTES.txt` | — | Post-install instructions shown after `helm install` |

### Docker Compose

```yaml
services:
  backend:
    build: ./backend
    ports: ["8000:8000"]
    env_file: ./backend/.env
    healthcheck:
      test: ["CMD", "curl", "-f", "http://localhost:8000/health"]
      interval: 30s
      timeout: 5s
      retries: 3

  frontend:
    build:
      context: ./frontend
      args:
        BACKEND_URL: http://backend:8000
    ports: ["3000:3000"]
    environment:
      - NEXT_PUBLIC_API_URL=http://backend:8000/api
      - NEXT_PUBLIC_BETTER_AUTH_URL=http://backend:8000
    depends_on:
      backend:
        condition: service_healthy
```

## Complexity Tracking

No constitution violations to justify. All decisions follow the mandated patterns:

- 2 services (not 3) — simpler than spec anticipated due to MCP subprocess discovery
- Helm charts as required by Principle XI
- Multi-stage builds as required by Principle X
- No secrets in version control as required by Principle V

## Post-Design Constitution Re-Check

| # | Principle | Status | Notes |
|---|-----------|--------|-------|
| X | Container-First | PASS | Multi-stage Dockerfiles, .dockerignore, non-root, Compose provided |
| XI | K8s-Native Helm | PASS | Full Helm chart with all required templates |
| XII | AIOps | ADVISORY | kubectl-ai/Kagent can be used post-implementation for manifest generation/validation |

**Final gate result**: PASS

## Risks and Follow-ups

1. **Risk**: Next.js `output: "standalone"` may not correctly proxy API requests at runtime if the backend URL is baked at build time. **Mitigation**: Test with `next.config.ts` rewrite using environment variable; if needed, use runtime rewrites or Next.js middleware instead.

2. **Risk**: MCP subprocess startup adds latency to first chat request inside the container. **Mitigation**: This is existing behavior (same in local development). Monitor startup time; if unacceptable, consider a long-lived MCP process in a future phase.

3. **Risk**: Neon database connection from Minikube may have network issues (Minikube networking vs host networking). **Mitigation**: Verify Minikube can reach external HTTPS endpoints; use `minikube ssh` to test connectivity if issues arise.
