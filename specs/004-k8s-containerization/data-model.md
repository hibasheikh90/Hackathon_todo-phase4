# Data Model: Phase 4 — Containerization and Local Kubernetes

**Feature**: 004-k8s-containerization
**Date**: 2026-02-09

> Phase 4 is an infrastructure feature — it does not introduce new database entities.
> This document describes the **infrastructure entities** (Kubernetes resources) that
> are created as part of the deployment.

## Infrastructure Entities

### Container Image

| Attribute | Description |
|-----------|-------------|
| Name | Service identifier (e.g., `todo-frontend`, `todo-backend`) |
| Tag | Version tag matching the git SHA or semantic version |
| Base Image | Pinned base image (e.g., `python:3.13-slim`, `node:22-slim`) |
| Ports | Exposed ports (frontend: 3000, backend: 8000) |
| User | Non-root runtime user (e.g., `appuser`) |

**Relationships**: One Container Image per service. Referenced by Deployment `spec.containers[].image`.

---

### Deployment

| Attribute | Description |
|-----------|-------------|
| Name | Service name (e.g., `todo-frontend`, `todo-backend`) |
| Replicas | Number of pod replicas (default: 1 for Minikube) |
| Image | Container image reference |
| Resource Requests | Minimum CPU/memory for scheduling |
| Resource Limits | Maximum CPU/memory ceiling |
| Liveness Probe | HTTP GET against service health endpoint |
| Readiness Probe | HTTP GET against service health endpoint |
| Environment | ConfigMap and Secret references for configuration |

**Relationships**: References Container Image, Service, ConfigMap, Secret.

---

### Service

| Attribute | Description |
|-----------|-------------|
| Name | DNS name for pod discovery (e.g., `todo-backend`) |
| Type | ClusterIP (internal) or NodePort (external fallback) |
| Port | External port exposed by the service |
| Target Port | Container port the service routes to |
| Selector | Labels to match target pods |

**Relationships**: Targets pods from Deployment. Referenced by Ingress.

---

### Secret

| Attribute | Description |
|-----------|-------------|
| Name | Secret resource name (e.g., `todo-secrets`) |
| Keys | `DATABASE_URL`, `BETTER_AUTH_SECRET`, `OPENAI_API_KEY` |
| Type | `Opaque` (base64-encoded key-value pairs) |

**Relationships**: Referenced by Deployment via `envFrom` or individual `env[].valueFrom.secretKeyRef`.

---

### ConfigMap

| Attribute | Description |
|-----------|-------------|
| Name | ConfigMap resource name (e.g., `todo-config`) |
| Keys | `BACKEND_PORT`, `FRONTEND_PORT`, `API_URL`, `ACCESS_TOKEN_EXPIRE_MINUTES` |
| Type | Key-value pairs for non-sensitive configuration |

**Relationships**: Referenced by Deployment via `envFrom` or individual `env[].valueFrom.configMapKeyRef`.

---

### Ingress

| Attribute | Description |
|-----------|-------------|
| Name | Ingress resource name (e.g., `todo-ingress`) |
| Host | `todo.local` |
| Rules | Path `/api/*` → `todo-backend:8000`, Path `/` → `todo-frontend:3000` |
| Annotations | NGINX Ingress controller annotations |

**Relationships**: References Services for routing.

---

## Existing Application Entities (Unchanged)

These are the existing database entities from Phase 2 and Phase 3. Phase 4 does NOT modify them — they are listed here for completeness to confirm no data model changes are required.

- **User**: id, email, password_hash, created_at, updated_at
- **Task**: id, user_id (FK→User), title, description, is_completed, created_at, updated_at
- **Conversation**: id, user_id, created_at, updated_at
- **Message**: id, conversation_id (FK→Conversation), user_id, role, content, created_at

No database migrations are needed for Phase 4.
