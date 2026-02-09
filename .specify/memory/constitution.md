<!--
Sync Impact Report:
Version change: 1.1.0 → 1.2.0
Modified principles:
  - Principle VI "Cloud-Native and Scalable Architecture" → expanded
    to include Docker containerization, Minikube, Helm, and AIOps
  - Technology Stack Compliance → expanded with Phase IV components
Added sections:
  - Principle X "Container-First Application Packaging"
  - Principle XI "Kubernetes-Native Deployment with Helm"
  - Principle XII "AIOps-Driven Infrastructure Management"
  - New "Containerization Standards" section under Additional Constraints
  - New "Kubernetes and Helm Standards" section under Additional Constraints
  - New "AIOps Standards" section under Additional Constraints
  - Phase IV added to Phase-Based Delivery
Removed sections: None
Templates requiring updates:
  - `.specify/templates/plan-template.md` ⚠ pending
    (may need container/K8s component planning section)
  - `.specify/templates/spec-template.md` ⚠ pending
    (may need infrastructure specification section)
  - `.specify/templates/tasks-template.md` ⚠ pending
    (may need container/K8s task categories)
Follow-up TODOs: None
-->

# Hackathon Todo Constitution

## Core Principles

### I. Spec-Driven Development (SDD) - NON-NEGOTIABLE
All development MUST follow the Spec-Driven Development methodology
using Claude Code and Spec-Kit Plus. No code shall be written without
a corresponding specification in the specs/ directory. The
Specify → Plan → Tasks → Implement workflow MUST be strictly followed.
This ensures that every implementation step maps back to an explicit
requirement. MCP server tools, AI agent behavior, chat endpoints,
Dockerfiles, Helm charts, and Kubernetes manifests MUST each have
their own specification before implementation begins.

### II. AI-Native Development with Claude Code
The primary development approach MUST leverage Claude Code as the
agentic environment. All code generation, refactoring, and
implementation tasks MUST utilize Claude Code's capabilities.
Manual coding is prohibited — all changes MUST be made through
Claude Code with proper specification references. This applies
equally to backend API code, MCP server tools, frontend ChatKit
integration, Dockerfiles, Helm charts, and Kubernetes manifests.

### III. Reusable Intelligence and Agent Skills
Emphasis on creating reusable intelligence via Claude Code Subagents
and Agent Skills. All common functionality MUST be encapsulated as
reusable components that can be leveraged across different phases
and features. MCP tools MUST be designed as self-contained, reusable
operations that any AI agent can invoke. Infrastructure definitions
(Dockerfiles, Helm values, K8s manifests) MUST be parameterized and
reusable across environments (local Minikube, cloud providers).

### IV. Full-Stack Integration with Modern Technologies
Implementation MUST follow the specified technology stack: Next.js
for frontend, FastAPI for backend, SQLModel for ORM, Neon Serverless
PostgreSQL for database, OpenAI ChatKit for conversational UI,
OpenAI Agents SDK for AI logic, Official MCP SDK for tool exposition,
Docker for containerization, Helm for Kubernetes package management,
and Minikube for local orchestration. All components MUST work
cohesively in a monorepo structure with proper API contracts and
data flow between layers. The MCP server MUST integrate with the
existing FastAPI backend, not duplicate its logic.

### V. Security-First with Proper Authentication
Authentication and authorization MUST be implemented using Better
Auth with JWT tokens. Every API endpoint — including the chat
endpoint — MUST require proper authentication and enforce user
isolation. MCP tools MUST receive and validate user_id to ensure
users can only access their own tasks. Security considerations MUST
be prioritized in all architectural decisions, including AI agent
interactions with the database. Container images MUST NOT embed
secrets; all sensitive values MUST be injected via environment
variables or Kubernetes Secrets. Docker images MUST use non-root
users and minimal base images to reduce attack surface.

### VI. Cloud-Native and Scalable Architecture
Design and implementation MUST consider cloud deployment from the
beginning. Architecture MUST support horizontal scaling, stateless
services, and cloud-native patterns. The chat endpoint MUST be
stateless — all conversation state MUST be persisted to the database,
enabling any server instance to handle any request. Applications
MUST be containerized with Docker and deployable to Kubernetes via
Helm charts. Local development and testing MUST use Minikube to
validate Kubernetes manifests before cloud deployment. All services
MUST expose health check endpoints for Kubernetes liveness and
readiness probes.

### VII. MCP-First Tool Architecture
All task operations exposed to AI agents MUST be implemented as MCP
tools using the Official MCP SDK. The MCP server MUST expose exactly
five core tools: add_task, list_tasks, complete_task, delete_task,
and update_task. Each tool MUST have clearly defined parameter
schemas, structured return types, and descriptive metadata for AI
agent introspection. MCP tools MUST be the single interface through
which AI agents interact with the todo system — agents MUST NOT call
REST endpoints directly.

### VIII. Stateless Conversational AI with Database-Backed Persistence
The chat system MUST follow a stateless request cycle: receive
message → fetch conversation history from database → build agent
context → run agent with MCP tools → store response → return to
client. The server MUST hold NO in-memory conversation state between
requests. Conversation and Message models MUST be persisted to Neon
PostgreSQL alongside existing Task data. This architecture ensures
resilience (server restarts do not lose state), horizontal
scalability (any instance handles any request), and testability
(each request is independent and reproducible).

### IX. AI Agent Behavior and Natural Language Interface
The AI agent powered by OpenAI Agents SDK MUST understand natural
language commands for all five core task operations (create, list,
complete, delete, update). The agent MUST always confirm actions
with friendly responses and handle errors gracefully. The agent
MUST use MCP tools as its sole mechanism for task manipulation —
it MUST NOT generate raw SQL or bypass the MCP layer. When a user's
intent is ambiguous, the agent MUST ask for clarification rather
than guess.

### X. Container-First Application Packaging
All application components (frontend, backend) MUST be packaged as
Docker container images. Each Dockerfile MUST follow best practices:
multi-stage builds to minimize image size, .dockerignore to exclude
unnecessary files, non-root user execution, health check
instructions, and explicit version pinning for base images. A
docker-compose.yml MUST be provided for local multi-service
development. Container images MUST be buildable without access to
external secrets — all runtime configuration MUST be injected via
environment variables. Docker AI Agent (Gordon) SHOULD be used for
AI-assisted Docker operations where available.

### XI. Kubernetes-Native Deployment with Helm
All services MUST be deployable to Kubernetes using Helm charts.
Each Helm chart MUST include: Deployment manifests with resource
limits and requests, Service definitions for inter-service
communication, ConfigMaps for non-sensitive configuration,
Secrets references for sensitive data, Ingress rules for external
access, and liveness/readiness probes for health monitoring.
Helm values.yaml MUST support environment-specific overrides
(local Minikube vs cloud). All Kubernetes manifests MUST be
validated against the target cluster version before deployment.
Minikube MUST be the primary local deployment target for Phase IV.

### XII. AIOps-Driven Infrastructure Management
AI-assisted operations tools (kubectl-ai, Kagent) SHOULD be
leveraged for Kubernetes cluster management, troubleshooting, and
optimization. kubectl-ai MUST be used for generating and applying
Kubernetes manifests via natural language commands where practical.
Kagent SHOULD be used for advanced cluster analysis and resource
optimization. All AI-generated infrastructure artifacts MUST be
reviewed and stored in version control before application.
AI-generated manifests MUST NOT be applied directly to production
without human review.

## Additional Constraints and Requirements

### Technology Stack Compliance
- Frontend: Next.js 16+ with TypeScript, Tailwind CSS, and
  OpenAI ChatKit
- Backend: Python FastAPI with proper Pydantic models
- Database: Neon Serverless PostgreSQL with SQLModel ORM
- Authentication: Better Auth with JWT configuration
- AI Framework: OpenAI Agents SDK for agent logic and orchestration
- MCP Server: Official MCP SDK (Python) exposing task operations
  as tools
- Containerization: Docker with multi-stage builds,
  Docker Compose for local development
- Orchestration: Kubernetes via Minikube (local),
  cloud providers (Phase V)
- Package Management: Helm charts for Kubernetes deployments
- AIOps: kubectl-ai for K8s operations, Kagent for cluster analysis
- Docker AI: Docker AI Agent (Gordon) for assisted Docker operations
- Chat UI: OpenAI ChatKit with domain allowlist configuration
  for production
- Deployment: Docker containers, Helm charts for Kubernetes

### AI and MCP Architecture Standards
- The MCP server MUST expose tools with clear parameter schemas
  and descriptions
- Each MCP tool MUST accept user_id as a required parameter
  for user isolation
- MCP tool responses MUST return structured JSON with task_id,
  status, and relevant data
- The OpenAI Agents SDK agent MUST be configured with all five
  MCP tools
- The chat endpoint (POST /api/{user_id}/chat) MUST accept
  conversation_id (optional) and message (required)
- The chat response MUST include conversation_id, response text,
  and tool_calls array
- Agent behavior MUST map natural language intents to appropriate
  MCP tool calls

### Conversation and State Management
- Conversation model: user_id, id, created_at, updated_at
- Message model: user_id, id, conversation_id, role
  (user/assistant), content, created_at
- New conversations MUST be created when no conversation_id
  is provided
- Existing conversations MUST be resumed when a valid
  conversation_id is provided
- Full message history MUST be loaded from the database and
  passed to the agent for context
- Both user messages and assistant responses MUST be stored
  in the database immediately

### Containerization Standards
- Each service (frontend, backend) MUST have its own Dockerfile
- Dockerfiles MUST use multi-stage builds: build stage for
  dependencies/compilation, runtime stage for minimal final image
- Base images MUST be pinned to specific versions (no :latest tags)
- .dockerignore files MUST exclude node_modules, __pycache__,
  .git, .env, and other non-essential files
- Container images MUST run as non-root users
- Docker Compose MUST define all services with proper networking,
  volume mounts, and environment variable injection
- Health check endpoints MUST be defined in Dockerfiles or
  Compose configurations
- Container builds MUST be reproducible and deterministic

### Kubernetes and Helm Standards
- Helm chart structure MUST follow standard conventions:
  Chart.yaml, values.yaml, templates/ directory
- All deployments MUST specify resource requests and limits
- Liveness probes MUST verify the application process is running
- Readiness probes MUST verify the application can serve traffic
  (e.g., /health endpoint returns 200)
- ConfigMaps MUST be used for non-sensitive configuration
  (API URLs, feature flags)
- Kubernetes Secrets MUST be used for sensitive data (DB
  credentials, API keys, JWT secrets)
- Services MUST use ClusterIP for internal communication and
  NodePort or Ingress for external access on Minikube
- Helm values.yaml MUST support overrides for image tags,
  replica counts, resource limits, and environment-specific URLs
- All manifests MUST include proper labels and selectors for
  service discovery

### AIOps Standards
- kubectl-ai generated manifests MUST be reviewed before
  application to any cluster
- All infrastructure-as-code artifacts MUST be committed to
  version control
- AI-generated Kubernetes configurations MUST be validated
  with kubectl dry-run or helm template before deployment
- Cluster health checks and resource analysis SHOULD leverage
  Kagent where available
- Deployment operations MUST be logged and auditable

### Quality Standards
- All code MUST be properly tested with adequate test coverage
- Clean code principles and proper project structure MUST
  be maintained
- Proper error handling and input validation MUST be implemented
- Documentation MUST be maintained for all public interfaces
- Proper logging and observability MUST be integrated
- MCP tools MUST include error handling for task-not-found
  and invalid input scenarios
- Agent responses MUST be tested for correct tool selection
  given natural language inputs
- Dockerfiles MUST pass linting (e.g., hadolint) without errors
- Helm charts MUST pass helm lint without errors
- Kubernetes manifests MUST be validated before deployment

## Development Workflow and Quality Gates

### Spec Compliance
- All development MUST reference specific spec files
  (specs/features/, specs/api/, specs/database/, specs/ui/,
  specs/infrastructure/)
- No features may be implemented without corresponding
  specification
- Specifications MUST be updated when requirements change
- All code files MUST contain comments linking to relevant
  Task and Spec sections
- MCP tool implementations MUST reference the MCP tools
  specification
- Dockerfiles and Helm charts MUST reference infrastructure
  specifications

### Code Review and Testing
- All changes MUST pass automated testing before merging
- Peer review is required for all substantial changes
- Performance and security considerations MUST be validated
- API contracts MUST remain backward compatible unless
  explicitly planned as breaking change
- Database migrations MUST be properly tested and reversible
- MCP tool responses MUST be validated against the defined schema
- Chat endpoint MUST be tested for conversation creation,
  resumption, and multi-turn interactions
- Container images MUST be tested by building and running
  locally before pushing
- Helm charts MUST be validated with helm lint and
  helm template before deployment
- Kubernetes deployments MUST be tested on Minikube before
  any cloud deployment

### Phase-Based Delivery
- Each hackathon phase MUST be completed before advancing
  to the next
- Phase III requires: conversational interface via ChatKit,
  OpenAI Agents SDK integration, MCP server with five core
  tools, stateless chat endpoint with database-backed
  conversation persistence
- Phase IV requires: Docker containerization of frontend and
  backend, Helm charts for Kubernetes deployment, successful
  deployment to Minikube locally, health check endpoints for
  all services, use of kubectl-ai and/or Kagent for
  AI-assisted K8s operations
- All Basic Level functionality (Add, Delete, Update, View,
  Mark Complete) MUST be accessible through both the web UI
  (Phase II) and the chatbot (Phase III) and MUST function
  identically when deployed on Kubernetes (Phase IV)
- Proper separation of concerns:
  ChatKit UI → Chat Endpoint → Agents SDK → MCP Tools → Database
- Infrastructure separation of concerns:
  Dockerfile → Helm Chart → Kubernetes Cluster → Service Mesh

## Governance

This constitution represents the binding agreement for all
development activities in the Hackathon Todo project. All
contributors MUST adhere to these principles and guidelines.
Any deviation from these principles requires explicit amendment
to this constitution with proper justification and approval.
All pull requests and code reviews MUST verify compliance with
these principles. Complexity MUST be justified with clear
benefits and documented reasoning.

The hierarchy of authority is:
Constitution > Specify > Plan > Tasks.
If a conflict arises between spec files, the Constitution
takes precedence.

### Amendment Procedure
1. Propose amendment with justification referencing hackathon
   phase requirements or architectural decisions.
2. Version bump follows semantic versioning: MAJOR for principle
   removals/redefinitions, MINOR for new principles/sections,
   PATCH for clarifications/typo fixes.
3. Update Sync Impact Report at the top of this file.
4. Validate all dependent templates for consistency.

### Compliance Review
- All PRs MUST be checked against active constitution principles.
- Infrastructure artifacts (Dockerfiles, Helm charts, K8s
  manifests) MUST comply with containerization and Kubernetes
  standards defined herein.

**Version**: 1.2.0 | **Ratified**: 2026-02-05 | **Last Amended**: 2026-02-09
