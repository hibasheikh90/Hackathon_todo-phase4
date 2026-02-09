# Contract: Helm Values Interface

**Feature**: 004-k8s-containerization

## Overview

The Helm chart exposes configuration via `values.yaml`. This contract defines
the expected structure and override points.

## values.yaml Structure

```yaml
# -- Global settings
global:
  namespace: todo-app

# -- Backend service
backend:
  image:
    repository: todo-backend
    tag: latest
    pullPolicy: Never           # For Minikube local images
  replicas: 1
  port: 8000
  resources:
    requests:
      cpu: 100m
      memory: 256Mi
    limits:
      cpu: 500m
      memory: 512Mi
  healthCheck:
    path: /health
    initialDelaySeconds: 15
    periodSeconds: 10

# -- Frontend service
frontend:
  image:
    repository: todo-frontend
    tag: latest
    pullPolicy: Never
  replicas: 1
  port: 3000
  resources:
    requests:
      cpu: 100m
      memory: 256Mi
    limits:
      cpu: 500m
      memory: 512Mi
  healthCheck:
    path: /
    initialDelaySeconds: 10
    periodSeconds: 10

# -- Ingress configuration
ingress:
  enabled: true
  host: todo.local
  annotations:
    nginx.ingress.kubernetes.io/rewrite-target: /

# -- Secrets (references only — actual values NOT in values.yaml)
secrets:
  name: todo-secrets
  # Keys expected in the Secret:
  # - DATABASE_URL
  # - BETTER_AUTH_SECRET
  # - OPENAI_API_KEY

# -- ConfigMap
config:
  name: todo-config
  data:
    ACCESS_TOKEN_EXPIRE_MINUTES: "30"
    BACKEND_URL: "http://todo-backend:8000"
```

## Override Examples

### Minikube (default)

```bash
helm install todo-app ./helm/todo-app
```

### Custom image tag

```bash
helm install todo-app ./helm/todo-app --set backend.image.tag=v1.2.3 --set frontend.image.tag=v1.2.3
```

### Increased replicas (future cloud deployment)

```bash
helm install todo-app ./helm/todo-app --set backend.replicas=3 --set frontend.replicas=2
```
