# Tasks: Phase 4 — Containerization and Local Kubernetes (Minikube) Orchestration

**Input**: Design documents from `specs/004-k8s-containerization/`
**Prerequisites**: plan.md (required), spec.md (required), research.md, data-model.md, contracts/

**Tests**: Not explicitly requested — test tasks omitted. Validation is via Docker build, helm lint, and pod status checks.

**Organization**: Tasks grouped by user story for independent implementation and testing.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (e.g., US1, US2, US3)
- Include exact file paths in descriptions

## Path Conventions

- **Web app**: `backend/`, `frontend/` at repository root
- **Infrastructure**: `helm/todo-app/`, `docker-compose.yml` at repository root

---

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Create foundational files required by all subsequent phases — health endpoint, .dockerignore files, and frontend config changes.

- [x] T001 Add `/health` endpoint to backend in `backend/src/main.py` — unauthenticated GET route that performs a lightweight DB check (`SELECT 1` via AsyncSessionLocal), returns `{"status":"healthy","service":"todo-backend","database":"connected"}` on 200 or `{"status":"unhealthy",...}` on 503. See `specs/004-k8s-containerization/contracts/health-endpoint.md`.
- [x] T002 [P] Create `backend/.dockerignore` — exclude `__pycache__`, `.git`, `.env`, `venv`, `.mypy_cache`, `.pytest_cache`, `*.pyc`, `tests/`, `.specify/`, `specs/`, `history/`, `node_modules`.
- [x] T003 [P] Create `frontend/.dockerignore` — exclude `node_modules`, `.next`, `.git`, `.env`, `.env.local`, `.specify/`, `specs/`, `history/`.
- [x] T004 Update `frontend/next.config.ts` — add `output: "standalone"` and make the rewrite destination configurable: `process.env.BACKEND_URL || "http://localhost:8000"` instead of hardcoded `http://localhost:8000`. Preserve existing rewrite structure.

**Checkpoint**: Health endpoint responds, .dockerignore files in place, Next.js configured for standalone output.

---

## Phase 2: Foundational — Dockerfiles (Blocking Prerequisites)

**Purpose**: Production-quality Dockerfiles for both services. MUST complete before any K8s or Compose work.

**CRITICAL**: No K8s manifest or Compose work can begin until both Dockerfiles are verified.

- [x] T005 Rewrite `backend/Dockerfile` as multi-stage build per plan.md — Stage 1 (`builder`): `python:3.13-slim` base, create venv, `pip install -r requirements.txt` into venv. Stage 2 (`runtime`): `python:3.13-slim` base, copy venv and `src/` directory from builder, create non-root user `appuser`, `EXPOSE 8000`, `HEALTHCHECK CMD curl -f http://localhost:8000/health || exit 1`, `CMD ["python", "-m", "uvicorn", "src.main:app", "--host", "0.0.0.0", "--port", "8000"]`. Pin base image to exact patch version. Copy `pyproject.toml` for package metadata. Ensure MCP server module (`src/mcp/`) is included in the source copy.
- [x] T006 Create `frontend/Dockerfile` as multi-stage build per plan.md — Stage 1 (`deps`): `node:22-slim` base, `npm ci` for dependencies. Stage 2 (`builder`): copy source, accept `ARG BACKEND_URL=http://localhost:8000`, set as `ENV`, run `npm run build`. Stage 3 (`runtime`): `node:22-slim` base, copy `.next/standalone/`, `.next/static/`, `public/` from builder, create non-root user `appuser`, `EXPOSE 3000`, `CMD ["node", "server.js"]`. Pin base image to exact patch version.
- [x] T007 Verify backend Docker image builds — run `docker build -t todo-backend:latest ./backend` and `docker run --rm -e DATABASE_URL=... -e BETTER_AUTH_SECRET=test -p 8000:8000 todo-backend:latest` then check `http://localhost:8000/health` returns 200.
- [x] T008 Verify frontend Docker image builds — run `docker build -t todo-frontend:latest --build-arg BACKEND_URL=http://localhost:8000 ./frontend` and `docker run --rm -p 3000:3000 todo-frontend:latest` then check `http://localhost:3000` loads.

**Checkpoint**: Both images build successfully, start as containers, and respond on expected ports.

---

## Phase 3: User Story 1 — Build and Run All Services as Containers (Priority: P1) MVP

**Goal**: Docker Compose file for local multi-service development. Developers can run the entire stack with `docker compose up --build`.

**Independent Test**: Run `docker compose up --build`, verify frontend at `http://localhost:3000`, backend health at `http://localhost:8000/health`, and full task CRUD via the web UI.

### Implementation for User Story 1

- [x] T009 [US1] Create `docker-compose.yml` at project root per `specs/004-k8s-containerization/contracts/docker-compose.md` — define `backend` service (build: `./backend`, ports: `8000:8000`, env_file: `./backend/.env`, healthcheck: curl `/health`), `frontend` service (build: `./frontend`, ports: `3000:3000`, build arg `BACKEND_URL=http://backend:8000`, env vars `NEXT_PUBLIC_API_URL=http://backend:8000/api` and `NEXT_PUBLIC_BETTER_AUTH_URL=http://backend:8000`, depends_on backend condition: service_healthy), shared network `todo-network`.
- [x] T010 [US1] Verify Docker Compose stack — run `docker compose up --build`, verify both services start, frontend can reach backend, and task CRUD operations work through the web UI. Verify `docker compose down` cleanly stops all services.

**Checkpoint**: `docker compose up --build` starts the full stack. Task CRUD works via web UI.

---

## Phase 4: User Story 2 — Deploy the Full Stack to Minikube with One Command (Priority: P1)

**Goal**: Helm chart that deploys the entire stack to Minikube via `helm install todo-app ./helm/todo-app`.

**Independent Test**: Start Minikube, load images, create secrets, run `helm install`, verify all pods Running with readiness probes passing. Port-forward to verify frontend and backend respond.

### Implementation for User Story 2

- [x] T011 [US2] Create Helm chart scaffold in `helm/todo-app/` — `Chart.yaml` (name: `todo-app`, version: `0.1.0`, appVersion: `1.0.0`), `values.yaml` per `specs/004-k8s-containerization/contracts/helm-values.md`, `templates/_helpers.tpl` with standard label and selector helpers.
- [x] T012 [P] [US2] Create `helm/todo-app/templates/configmap.yaml` — ConfigMap `todo-config` with non-sensitive configuration: `ACCESS_TOKEN_EXPIRE_MINUTES`, `BACKEND_URL` (`http://todo-backend:8000`). Use `.Values.config.data` from values.yaml. Include standard labels from `_helpers.tpl`.
- [x] T013 [P] [US2] Create `helm/todo-app/templates/secret.yaml` — Secret `todo-secrets` template. Include comment that actual values should be created via `kubectl create secret generic todo-secrets --from-literal=...` before deployment. The template should reference `.Values.secrets.name` and include standard labels. Use `stringData` with placeholder values to document expected keys: `DATABASE_URL`, `BETTER_AUTH_SECRET`, `OPENAI_API_KEY`.
- [x] T014 [P] [US2] Create `helm/todo-app/templates/backend-deployment.yaml` — Deployment for backend with: image from `.Values.backend.image`, 1 replica, resource requests/limits from `.Values.backend.resources`, env vars from ConfigMap (`todo-config`) and Secret (`todo-secrets`) refs, liveness probe (httpGet `/health`, initialDelay 15s, period 30s, timeout 5s, failureThreshold 3), readiness probe (httpGet `/health`, initialDelay 10s, period 10s, timeout 5s, failureThreshold 3), containerPort 8000, standard labels (`app: todo-app`, `component: backend`). Set `imagePullPolicy: Never` for Minikube local images.
- [x] T015 [P] [US2] Create `helm/todo-app/templates/backend-service.yaml` — ClusterIP Service `todo-backend`, port 8000 targeting container port 8000, selector matching backend pod labels.
- [x] T016 [P] [US2] Create `helm/todo-app/templates/frontend-deployment.yaml` — Deployment for frontend with: image from `.Values.frontend.image`, 1 replica, resource requests/limits from `.Values.frontend.resources`, liveness probe (httpGet `/`, initialDelay 10s, period 10s), readiness probe (httpGet `/`, initialDelay 10s, period 10s), containerPort 3000, standard labels (`app: todo-app`, `component: frontend`). Set `imagePullPolicy: Never`.
- [x] T017 [P] [US2] Create `helm/todo-app/templates/frontend-service.yaml` — ClusterIP Service `todo-frontend`, port 3000 targeting container port 3000, selector matching frontend pod labels.
- [x] T018 [US2] Create `helm/todo-app/templates/NOTES.txt` — post-install instructions: how to verify pods (`kubectl get pods`), how to access via port-forward (`kubectl port-forward svc/todo-frontend 3000:3000`), and how to configure Ingress (reference quickstart.md).
- [x] T019 [US2] Validate Helm chart — run `helm lint ./helm/todo-app` and `helm template todo-app ./helm/todo-app` to verify all templates render without errors. Fix any lint warnings.
- [ ] T020 [US2] Deploy to Minikube and verify — start Minikube, build images, `minikube image load todo-backend:latest && minikube image load todo-frontend:latest`, create secret `kubectl create secret generic todo-secrets --from-literal=DATABASE_URL=... --from-literal=BETTER_AUTH_SECRET=... --from-literal=OPENAI_API_KEY=...`, run `helm install todo-app ./helm/todo-app`, verify all pods reach Running with `kubectl get pods -w`, port-forward and verify `/health` and frontend load.

**Checkpoint**: `helm install todo-app ./helm/todo-app` deploys full stack. All pods Running. Port-forward confirms services respond.

---

## Phase 5: User Story 3 — Access the Application via a Local Domain (Priority: P2)

**Goal**: Ingress resource routes `todo.local` to services. Path-based routing: `/api/*` → backend, `/*` → frontend.

**Independent Test**: Enable Minikube Ingress addon, apply manifests, update hosts file, navigate to `http://todo.local` and verify frontend loads, `http://todo.local/api/` returns backend response.

### Implementation for User Story 3

- [x] T021 [US3] Create `helm/todo-app/templates/ingress.yaml` — Ingress resource with: host `todo.local` (from `.Values.ingress.host`), `ingressClassName: nginx`, conditional on `.Values.ingress.enabled`, rules: path `/api` with pathType `Prefix` routing to `todo-backend` service port 8000, path `/` with pathType `Prefix` routing to `todo-frontend` service port 3000. Add annotation `nginx.ingress.kubernetes.io/use-regex: "true"` for API path matching. Include standard labels.
- [ ] T022 [US3] Verify Ingress routing — enable `minikube addons enable ingress`, deploy with Helm, get Minikube IP (`minikube ip`), add `<minikube-ip> todo.local` to hosts file, verify `http://todo.local` loads frontend and `http://todo.local/api/` routes to backend.

**Checkpoint**: `http://todo.local` serves frontend, `http://todo.local/api/*` routes to backend.

---

## Phase 6: User Story 4 — Manage Secrets Securely in the Cluster (Priority: P2)

**Goal**: All sensitive configuration managed via K8s Secrets with no plaintext values in version control.

**Independent Test**: Inspect deployed pod env vars to confirm secrets injected; grep all YAML files for plaintext secrets and find zero matches.

### Implementation for User Story 4

- [x] T023 [US4] Audit all version-controlled files for plaintext secrets — run `grep -rn "DATABASE_URL\|BETTER_AUTH_SECRET\|OPENAI_API_KEY" helm/ docker-compose.yml backend/Dockerfile frontend/Dockerfile` and verify NO actual secret values appear. Only references (`secretKeyRef`, `env_file`, `--from-literal`) should exist. Fix any leaks found.
- [ ] T024 [US4] Verify secret injection in deployed pods — with the Helm deployment running, exec into the backend pod (`kubectl exec -it <pod> -- env`) and verify `DATABASE_URL`, `BETTER_AUTH_SECRET`, and `OPENAI_API_KEY` are set from the K8s Secret. Verify no secrets in ConfigMap (`kubectl get configmap todo-config -o yaml`).

**Checkpoint**: Zero plaintext secrets in VCS. Pods receive secrets from K8s Secret references only.

---

## Phase 7: User Story 5 — AI Chatbot Functions Within the Cluster (Priority: P1)

**Goal**: End-to-end chatbot functionality works identically on Minikube as it does locally.

**Independent Test**: Open chatbot via Minikube-deployed frontend, send "add a task called buy groceries", verify task created, send "list my tasks", verify task listed.

### Implementation for User Story 5

- [ ] T025 [US5] Verify MCP subprocess works in backend container — with the backend container running (either via Compose or Minikube), create a user account, log in, and send a chat message via the chatbot UI. Verify the agent spawns the MCP subprocess, invokes tools, and returns a correct response. Check backend logs (`kubectl logs <pod>` or `docker compose logs backend`) for MCP-related errors.
- [ ] T026 [US5] End-to-end chatbot validation on Minikube — with the full stack deployed to Minikube (via Helm), open the frontend, log in, navigate to the chatbot, and execute the full task lifecycle: "add a task called buy groceries" → "list my tasks" → "complete the task buy groceries" → "delete the task buy groceries". Verify each operation succeeds and the chatbot confirms actions with friendly responses.

**Checkpoint**: AI chatbot works on Minikube with full CRUD through natural language commands.

---

## Phase 8: Polish & Cross-Cutting Concerns

**Purpose**: Validation, documentation, and cleanup across all user stories.

- [ ] T027 [P] Run idempotency test — `helm uninstall todo-app && helm install todo-app ./helm/todo-app` and verify the stack recovers to a fully functional state with no errors or duplicate resources.
- [ ] T028 [P] Validate quickstart.md — follow the instructions in `specs/004-k8s-containerization/quickstart.md` from scratch (Docker Compose path AND Minikube path) and verify both workflows succeed. Fix any inaccuracies in the quickstart guide.
- [ ] T029 Verify pod stability — leave the Minikube deployment running for at least 30 minutes, then check all pods are still Running with passing health checks (`kubectl get pods` shows no restarts or errors). SC-005 validation.
- [x] T030 Security scan for secrets in codebase — run `grep -rn --include='*.yaml' --include='*.yml' --include='*.ts' --include='*.py' --include='Dockerfile' "password\|secret\|api_key\|apikey" . --exclude-dir=node_modules --exclude-dir=venv --exclude-dir=.git --exclude-dir=specs --exclude-dir=history` and verify no actual credentials are present in any implementation file.

**Checkpoint**: Full Phase 4 complete. All SC-001 through SC-006 success criteria validated.

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: No dependencies — can start immediately
- **Foundational (Phase 2)**: Depends on Phase 1 completion (needs health endpoint, .dockerignore, standalone config) — BLOCKS all user stories
- **US1 — Compose (Phase 3)**: Depends on Phase 2 (needs working Dockerfiles)
- **US2 — Helm/Minikube (Phase 4)**: Depends on Phase 2 (needs working Dockerfiles)
- **US3 — Ingress (Phase 5)**: Depends on Phase 4 (needs Helm chart deployed to Minikube)
- **US4 — Secrets Audit (Phase 6)**: Depends on Phase 4 (needs Helm chart with Secret references)
- **US5 — Chatbot E2E (Phase 7)**: Depends on Phase 4 (needs running Minikube deployment)
- **Polish (Phase 8)**: Depends on all previous phases

### User Story Dependencies

- **US1 (Compose)** and **US2 (Helm)**: Both depend on Phase 2 — can run in PARALLEL after Dockerfiles verified
- **US3 (Ingress)**: Depends on US2 (needs Helm chart and Minikube deployment)
- **US4 (Secrets)**: Depends on US2 (needs deployed manifests to audit)
- **US5 (Chatbot)**: Depends on US2 (needs running Minikube stack)

### Within Each User Story

- Infrastructure files before integration/validation tasks
- Helm templates (parallelizable) before lint/deploy tasks
- Deploy before verify tasks

### Parallel Opportunities

- T002 + T003: .dockerignore files (different directories)
- T005 + T006: Backend Dockerfile + Frontend Dockerfile (after Phase 1, different files) — but T007 depends on T005, T008 depends on T006
- T012 + T013 + T014 + T015 + T016 + T017: All Helm templates can be created in parallel (different files)
- T023 + T024: Secret audit tasks can run in parallel
- T027 + T028 + T030: Polish tasks can run in parallel
- US1 (Phase 3) can run in parallel with US2 (Phase 4) after Foundational phase

---

## Parallel Example: User Story 2 (Helm Chart)

```bash
# Launch all Helm templates in parallel (T012-T017):
Task: "Create configmap.yaml in helm/todo-app/templates/configmap.yaml"
Task: "Create secret.yaml in helm/todo-app/templates/secret.yaml"
Task: "Create backend-deployment.yaml in helm/todo-app/templates/backend-deployment.yaml"
Task: "Create backend-service.yaml in helm/todo-app/templates/backend-service.yaml"
Task: "Create frontend-deployment.yaml in helm/todo-app/templates/frontend-deployment.yaml"
Task: "Create frontend-service.yaml in helm/todo-app/templates/frontend-service.yaml"

# Then sequentially:
Task: "Create NOTES.txt" (T018)
Task: "Validate Helm chart with helm lint" (T019)
Task: "Deploy to Minikube and verify" (T020)
```

---

## Implementation Strategy

### MVP First (User Story 1 + 2 Together)

1. Complete Phase 1: Setup (T001–T004)
2. Complete Phase 2: Dockerfiles (T005–T008)
3. Complete Phase 3: Docker Compose (T009–T010) — **STOP and VALIDATE**: task CRUD works via Compose
4. Complete Phase 4: Helm/Minikube (T011–T020) — **STOP and VALIDATE**: pods Running on Minikube
5. Deploy/demo if ready — this is the core MVP

### Incremental Delivery

1. Setup + Dockerfiles → Containers build and run individually
2. Add Docker Compose → Full stack runs locally with `docker compose up`
3. Add Helm chart + Minikube → Full stack on Kubernetes
4. Add Ingress → Production-like routing via `todo.local`
5. Audit secrets → Security validation complete
6. E2E chatbot → AI functionality verified on K8s
7. Polish → All success criteria validated

### Suggested MVP Scope

**User Stories 1 + 2** (Phases 1-4, tasks T001-T020): Working Dockerfiles, Docker Compose, and Helm-based Minikube deployment. This covers 20 of 30 tasks and delivers the core Phase 4 value.

---

## Notes

- [P] tasks = different files, no dependencies
- [Story] label maps task to specific user story for traceability
- No test tasks generated — spec did not request TDD approach
- Validation tasks (T007, T008, T010, T020, T022, T024, T025, T026) serve as manual verification points
- MCP server is NOT a separate container — it runs inside the backend container as a subprocess (see research.md R1)
- Total tasks: 30
- Commit after each task or logical group
- Stop at any checkpoint to validate story independently
