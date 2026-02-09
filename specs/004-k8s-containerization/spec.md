# Feature Specification: Phase 4 — Containerization and Local Kubernetes (Minikube) Orchestration

**Feature Branch**: `004-k8s-containerization`
**Created**: 2026-02-09
**Status**: Draft
**Input**: User description: "Phase 4: Containerization and Local Kubernetes (Minikube) Orchestration — Transform the multi-tier Todo application (Frontend, Backend, MCP Server) into a containerized, cloud-native system running on a local Kubernetes cluster."

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Build and Run All Services as Containers (Priority: P1)

As a developer, I want to build Docker images for every service (Next.js frontend, FastAPI backend, and MCP server) using a single set of commands, so that the entire application is portable and environment-independent.

**Why this priority**: Without working container images, nothing else in Phase 4 can proceed. This is the foundational building block for all Kubernetes deployment.

**Independent Test**: Can be fully tested by running `docker build` for each service and then `docker run` to verify the container starts, responds on its expected port, and passes its health check.

**Acceptance Scenarios**:

1. **Given** the project repository is cloned and Docker is installed, **When** a developer runs `docker build` against each Dockerfile, **Then** all three images build successfully without errors.
2. **Given** a built backend image, **When** the container is started with valid environment variables (database URL, JWT secret), **Then** the `/health` endpoint returns a successful response.
3. **Given** a built frontend image, **When** the container is started and configured to reach the backend, **Then** the frontend loads in a browser and can communicate with the backend API.
4. **Given** a built MCP server image, **When** the container is started, **Then** it registers its five core tools (add_task, list_tasks, complete_task, delete_task, update_task) and responds to tool invocations.

---

### User Story 2 - Deploy the Full Stack to Minikube with One Command (Priority: P1)

As a developer, I want to deploy the entire Todo application stack to a local Minikube cluster using a single `kubectl apply` (or Helm install) command, so that I can validate the cloud-native deployment without needing a remote cluster.

**Why this priority**: This is the core deliverable of Phase 4 — proving the system runs on Kubernetes. It validates service discovery, secrets management, and inter-service communication in an orchestrated environment.

**Independent Test**: Can be tested by starting Minikube, applying all manifests, and verifying all pods reach the Running state with passing health checks.

**Acceptance Scenarios**:

1. **Given** Minikube is running and images are available, **When** a developer runs the deployment command, **Then** all Deployments, Services, ConfigMaps, and Secrets are created.
2. **Given** all manifests are applied, **When** the developer checks pod status, **Then** all pods reach `Running` state and readiness probes pass within 120 seconds.
3. **Given** all services are running in the cluster, **When** the frontend pod makes a request to the backend service, **Then** it receives a valid response through Kubernetes service discovery.
4. **Given** the stack is deployed, **When** a developer runs `kubectl delete` on all resources and re-applies, **Then** the stack recovers to a fully functional state (idempotent deployment).

---

### User Story 3 - Access the Application via a Local Domain (Priority: P2)

As a developer, I want to access the deployed application through a local domain name (e.g., `todo.local`) routed by an Ingress controller in Minikube, so that I can test realistic routing behavior.

**Why this priority**: Ingress routing simulates production-like access patterns, but the application is fully functional without it (direct NodePort/port-forward access works from Story 2).

**Independent Test**: Can be tested by enabling the Minikube Ingress addon, applying the Ingress resource, updating `/etc/hosts`, and loading `http://todo.local` in a browser.

**Acceptance Scenarios**:

1. **Given** the Minikube Ingress controller is enabled and the Ingress resource is applied, **When** a developer navigates to `http://todo.local`, **Then** the frontend application loads.
2. **Given** the Ingress routes are configured, **When** a request is made to `http://todo.local/api/*`, **Then** it is routed to the backend service and returns valid API responses.
3. **Given** the AI chatbot page is loaded via the Ingress, **When** a user sends a message, **Then** the chatbot responds correctly using MCP tools to manage tasks.

---

### User Story 4 - Manage Secrets Securely in the Cluster (Priority: P2)

As a developer, I want database credentials, JWT secrets, and API keys to be managed as Kubernetes Secrets and injected into pods as environment variables, so that no sensitive data is hardcoded in images or manifests.

**Why this priority**: Secret management is a security requirement that must be solved before any real deployment, but for local development the application still works with manually passed environment variables.

**Independent Test**: Can be tested by inspecting pod environment variables to confirm secrets are injected, and by verifying that no sensitive values appear in Dockerfiles, ConfigMaps, or version-controlled YAML.

**Acceptance Scenarios**:

1. **Given** Kubernetes Secrets are created for database URL, JWT secret, and API keys, **When** the backend pod starts, **Then** it reads these values from environment variables injected by the Secret reference.
2. **Given** the deployed manifests, **When** a developer inspects the Deployment YAML in version control, **Then** no plaintext secret values are present — only Secret references.
3. **Given** a Secret is rotated (value updated), **When** the affected pods are restarted, **Then** they pick up the new secret values without image rebuilds.

---

### User Story 5 - AI Chatbot Functions Within the Cluster (Priority: P1)

As a user of the Todo application, I want the AI chatbot to work identically when running on Kubernetes as it does when running locally, so that containerization does not break the conversational task management experience.

**Why this priority**: End-to-end chatbot functionality is the primary acceptance criterion from the user's description and validates that all inter-service communication (frontend → backend → MCP server → database) works within the Kubernetes network.

**Independent Test**: Can be tested by opening the chatbot UI via the deployed frontend, sending natural language commands (e.g., "add a task called buy groceries"), and verifying tasks are created and listed correctly.

**Acceptance Scenarios**:

1. **Given** all services are deployed to Minikube, **When** a user opens the chatbot and sends "add a task called buy groceries", **Then** the chatbot confirms the task was created and the task appears in the task list.
2. **Given** a task exists, **When** the user asks "list my tasks" via the chatbot, **Then** the chatbot returns the correct list of tasks from the database.
3. **Given** the MCP server is running as a pod, **When** the backend agent invokes MCP tools, **Then** the tools execute correctly and return structured responses.

---

### Edge Cases

- What happens when a pod crashes and Kubernetes restarts it? The application should resume serving requests once the new pod passes readiness checks.
- What happens when the database (Neon) is unreachable from within the cluster? The backend health check should fail, causing the readiness probe to mark the pod as not ready, and Kubernetes should stop routing traffic to it.
- What happens when Docker images are built without required build arguments? The build should fail with a clear error message rather than producing a broken image.
- What happens if Minikube runs out of allocated resources (CPU/memory)? Pods should enter Pending state with descriptive events rather than crash-looping.
- What happens when the Ingress controller is not enabled? The application should still be accessible via NodePort or port-forwarding as a fallback.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: Each service (Next.js frontend, FastAPI backend, MCP server) MUST have its own Dockerfile that produces a working container image.
- **FR-002**: All Dockerfiles MUST use multi-stage builds to separate build-time dependencies from the runtime image.
- **FR-003**: All container images MUST run as a non-root user.
- **FR-004**: All container images MUST have a `.dockerignore` file that excludes `node_modules`, `__pycache__`, `.git`, `.env`, `venv`, and other non-essential files.
- **FR-005**: A Docker Compose file MUST be provided for local multi-service development and testing outside of Kubernetes.
- **FR-006**: Kubernetes Deployment manifests MUST be provided for each service with resource requests and limits defined.
- **FR-007**: Kubernetes Service manifests MUST be provided for inter-service communication using ClusterIP type.
- **FR-008**: Kubernetes Secret manifests MUST be used for all sensitive configuration (database URL, JWT secret, OpenAI API key).
- **FR-009**: Kubernetes ConfigMap manifests MUST be used for non-sensitive configuration (API URLs, feature flags, service endpoints).
- **FR-010**: All Deployments MUST include liveness probes that verify the application process is running.
- **FR-011**: All Deployments MUST include readiness probes that verify the application can serve traffic (health endpoint returns 200).
- **FR-012**: An Ingress resource MUST be configured to route `todo.local` traffic to the frontend and `todo.local/api/*` traffic to the backend.
- **FR-013**: All services MUST expose a `/health` endpoint (or equivalent) for Kubernetes probe consumption.
- **FR-014**: Container images MUST NOT embed any secrets or credentials — all sensitive values MUST be injected at runtime via environment variables.
- **FR-015**: Base images MUST be pinned to specific versions (no `:latest` tags).
- **FR-016**: A single deployment command (either `kubectl apply -k` with Kustomize or `helm install`) MUST deploy the entire stack.
- **FR-017**: The deployment MUST be idempotent — re-applying the same manifests MUST not cause errors or duplicate resources.
- **FR-018**: All Kubernetes manifests MUST include proper labels (`app`, `component`, `version`) for service discovery and management.

### Key Entities

- **Container Image**: A packaged service artifact built from a Dockerfile, containing the runtime and application code. One per service (frontend, backend, MCP server).
- **Deployment**: A Kubernetes resource that manages pod replicas, rolling updates, and self-healing for each service.
- **Service**: A Kubernetes resource that provides stable network endpoints for pod-to-pod communication within the cluster.
- **Secret**: A Kubernetes resource for storing and injecting sensitive configuration (credentials, keys) into pods.
- **ConfigMap**: A Kubernetes resource for storing and injecting non-sensitive configuration into pods.
- **Ingress**: A Kubernetes resource that routes external HTTP traffic to internal services based on hostname and path rules.

## Assumptions

- Minikube is installed and available on the developer's machine.
- Docker (or a compatible container runtime) is installed and configured.
- The Neon PostgreSQL database is accessible from within the Minikube cluster (external SaaS — no need to containerize the database).
- The existing backend already has (or will have) a `/health` endpoint. If not, one will be added as part of this feature.
- Developers will manually configure `/etc/hosts` (or equivalent on Windows: `C:\Windows\System32\drivers\etc\hosts`) to point `todo.local` to the Minikube IP.
- The MCP server runs as a sidecar or separate pod alongside the backend, communicating over the cluster network.
- Single-replica deployments are sufficient for local Minikube (no horizontal scaling required for Phase 4).
- Helm charts are the preferred packaging method, but plain Kubernetes YAML with Kustomize is acceptable if Helm adds unnecessary complexity for the local-only scope.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: All three service images (frontend, backend, MCP server) build successfully in under 5 minutes each on a standard development machine.
- **SC-002**: The entire application stack reaches a fully operational state in Minikube within 3 minutes of deploying manifests.
- **SC-003**: A user can complete the full todo workflow (create, list, update, complete, delete tasks) through both the web UI and the AI chatbot when running on Minikube, with identical behavior to the non-containerized version.
- **SC-004**: Zero secrets are present in plaintext within any version-controlled file (Dockerfiles, manifests, compose files).
- **SC-005**: All pods maintain Running status with passing health checks for at least 30 minutes of continuous operation without manual intervention.
- **SC-006**: A new developer can go from a fresh clone to a fully running Minikube deployment by following documentation, in under 15 minutes (excluding tool installation time).
