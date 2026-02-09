# Contract: Health Check Endpoint

**Feature**: 004-k8s-containerization
**Service**: Backend (FastAPI)

## Endpoint

```
GET /health
```

## Description

Lightweight health check endpoint for Kubernetes liveness and readiness probes.
Returns service status and optional database connectivity check.

## Request

No request body or parameters.

## Response

### 200 OK — Healthy

```json
{
  "status": "healthy",
  "service": "todo-backend",
  "database": "connected"
}
```

### 503 Service Unavailable — Unhealthy

```json
{
  "status": "unhealthy",
  "service": "todo-backend",
  "database": "disconnected",
  "error": "Connection refused"
}
```

## Probe Configuration

| Probe | Path | Period | Initial Delay | Timeout | Failure Threshold |
|-------|------|--------|---------------|---------|-------------------|
| Liveness | `/health` | 30s | 15s | 5s | 3 |
| Readiness | `/health` | 10s | 10s | 5s | 3 |

## Notes

- The endpoint MUST NOT require authentication (probes are cluster-internal).
- The database check should be a lightweight `SELECT 1` query, not a full table scan.
- Response time should be under 500ms under normal conditions.
