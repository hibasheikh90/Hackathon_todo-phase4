# Research: Phase 4 — Containerization and Local Kubernetes

**Feature**: 004-k8s-containerization
**Date**: 2026-02-09

## R1: MCP Server Deployment Topology

**Decision**: MCP server runs as a subprocess inside the backend container — NOT as a separate pod.

**Rationale**: The MCP server uses stdio transport (JSON-RPC over stdin/stdout). The backend's chat agent spawns it as a subprocess via `MCPServerStdio` using `sys.executable` (the same Python interpreter). It shares the backend's database connection, environment variables, and Python packages. There is no network interface to expose. Making it a separate pod would require rewriting the transport layer from stdio to SSE or HTTP, which is out of scope.

**Alternatives considered**:
- Separate MCP pod with SSE transport: Rejected — requires code changes to transport layer, adds latency, violates the smallest-viable-diff principle.
- Sidecar container in the same pod: Rejected — MCP still uses stdio, not a network socket. A sidecar would add complexity with no benefit.

## R2: Backend Dockerfile Strategy

**Decision**: Multi-stage build with Python 3.13-slim. Stage 1 installs dependencies, Stage 2 copies only runtime artifacts.

**Rationale**: The existing Dockerfile targets Python 3.10 and HuggingFace Spaces (port 7860). The backend now requires Python >= 3.13 and runs on port 8000. Multi-stage builds reduce final image size by excluding pip cache and build tools. The `src.main:app` entry point via uvicorn is the correct startup command.

**Alternatives considered**:
- Single-stage build: Rejected — larger image, includes pip cache and build artifacts.
- Python 3.13-alpine: Rejected — asyncpg and other compiled dependencies require glibc; alpine uses musl and needs manual compilation, increasing build time and complexity.

## R3: Frontend Dockerfile Strategy

**Decision**: Multi-stage build with Node 22-slim. Stage 1 installs deps and builds; Stage 2 copies only the standalone Next.js output.

**Rationale**: Next.js 16 supports `output: "standalone"` which produces a self-contained server without needing the full `node_modules`. This dramatically reduces image size. The frontend needs `NEXT_PUBLIC_API_URL` at build time for the rewrites configuration; at runtime, the Next.js server proxies `/api/*` requests to the backend service URL.

**Alternatives considered**:
- Nginx serving static export: Rejected — the frontend uses server-side API rewrites and is not a static site. SSR requires the Next.js server.
- Full `node_modules` copy: Rejected — much larger image (500MB+ vs ~100MB with standalone).

## R4: Kubernetes Packaging — Helm vs Kustomize

**Decision**: Use Helm charts as the primary packaging method.

**Rationale**: The constitution (Principle XI) explicitly mandates Helm charts. Helm provides values-based overrides for environment-specific configuration (Minikube vs cloud), chart versioning, and `helm lint` for validation. A single `helm install` command deploys the entire stack.

**Alternatives considered**:
- Plain YAML with `kubectl apply`: Rejected — no parameterization, no validation tooling, doesn't meet constitution requirement.
- Kustomize: Viable but not the primary method. Constitution explicitly requires Helm. Kustomize could complement Helm for environment overlays if needed.

## R5: Service Communication in Kubernetes

**Decision**: Frontend → Backend communication uses Kubernetes Service DNS (`http://todo-backend:8000`). Backend accesses external Neon database directly.

**Rationale**: In Kubernetes, Services provide stable DNS names. The frontend's `next.config.ts` uses rewrites to proxy API calls — at build time, the destination URL will be set to the backend's Kubernetes Service name. The database is external (Neon SaaS), so no database pod is needed.

**Alternatives considered**:
- Frontend calling backend via Ingress: Rejected — adds unnecessary hop through Ingress controller for internal traffic. Frontend pod should call backend directly.
- Containerized PostgreSQL: Rejected — Neon is the mandated database. Adding a local PostgreSQL pod would diverge from the production architecture.

## R6: Health Check Endpoints

**Decision**: Add a dedicated `/health` endpoint to the backend. The frontend will use the Next.js default route (`/`) for health checks.

**Rationale**: The backend currently has a root `/` endpoint returning `{"message": "Todo API is running!"}` but no dedicated health endpoint. A `/health` endpoint should verify database connectivity (not just that the process is alive). This is needed for Kubernetes readiness probes. The frontend's Next.js server serves pages at `/`, which suffices for liveness/readiness checks.

**Alternatives considered**:
- Using root `/` as-is: Acceptable for liveness but insufficient for readiness — it doesn't verify database connectivity.
- Deep health checks on every probe: Rejected — could cause cascading failures if probes hit the database too frequently. The health endpoint should be lightweight with optional depth.

## R7: Secret Management

**Decision**: Use Kubernetes Secret manifests with base64-encoded values. Secret template files in version control will contain placeholders only — actual values injected at deployment time.

**Rationale**: For local Minikube, Kubernetes Secrets (stored as base64 in etcd) are sufficient. The deployment script/docs will instruct developers to create secrets from their local `.env` file. No plaintext secrets in version control.

**Alternatives considered**:
- External Secrets Operator (ESO): Rejected — overkill for local Minikube. Appropriate for Phase V cloud deployment.
- Sealed Secrets: Rejected — same reasoning; adds complexity for local development.
- ConfigMaps for secrets: Rejected — violates Kubernetes security best practices and constitution principle V.

## R8: Ingress Configuration

**Decision**: Use Minikube's built-in NGINX Ingress controller addon. Route `todo.local` to frontend, `todo.local/api/*` to backend.

**Rationale**: Minikube includes an NGINX Ingress controller as an addon (`minikube addons enable ingress`). This is the simplest path for local development. Path-based routing matches the existing frontend rewrite pattern.

**Alternatives considered**:
- Traefik: Rejected — not built into Minikube, requires additional setup.
- NodePort only: Viable as fallback but doesn't meet FR-012 (Ingress requirement).

## R9: Docker Compose for Local Development

**Decision**: Provide `docker-compose.yml` at project root for local multi-service development without Kubernetes.

**Rationale**: FR-005 requires Docker Compose. It enables developers to test containerized services without Minikube. The compose file will define frontend and backend services with proper networking and environment variables.

**Alternatives considered**:
- Skip Compose, Kubernetes-only: Rejected — constitution (Principle X) requires Docker Compose for local development.

## R10: Image Registry for Minikube

**Decision**: Use `minikube image load` to load locally-built images directly into Minikube's container runtime. Set `imagePullPolicy: Never` in Helm values.

**Rationale**: This avoids needing a local registry. Images are built with Docker locally and loaded into Minikube. This is the simplest approach for local development and avoids the overhead of running a registry container.

**Alternatives considered**:
- `eval $(minikube docker-env)`: Build directly inside Minikube's Docker daemon. Viable but couples the build environment to Minikube.
- Local Docker registry (localhost:5000): Rejected — adds infrastructure complexity for no benefit in local-only deployment.
