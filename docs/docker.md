# Docker Containerization & Orchestration (Phase 17)

## 1. Architectural Overview

The **JANADHWANI (ಜನಧ್ವನಿ)** deployment architecture is containerized into a multi-service Docker stack orchestrated via Docker Compose. The setup decouples the relational database, the asynchronous FastAPI machine learning backend, and the React Nginx frontend while isolating internal communication within a dedicated bridge network.

```
+---------------------------------------------------------------------------------------------------+
|                                  DOCKER ORCHESTRATION ARCHITECTURE                                |
+---------------------------------------------------------------------------------------------------+
|                                                                                                   |
|     Host Ports 80 / 3000                                          Host Port 8000                  |
|              |                                                          |                         |
|              v                                                          v                         |
|   +------------------------------------+                     +--------------------------------+   |
|   | janadhwani-frontend                |                     | janadhwani-backend             |   |
|   | (nginx:1.27-alpine)                |                     | (python:3.10-slim)             |   |
|   |                                    |                     |                                |   |
|   | - Serves React 18 SPA              |   Reverse Proxy     | - FastAPI REST Server          |   |
|   | - Handles SPA routing (/index.html)| ------------------> | - Direct Kannada NLP Pipeline  |   |
|   | - Gzip & Static Asset Caching      |   http://backend:   | - TF-IDF + Calibrated LinearSVC|   |
|   | - Reverse proxies /api/ requests   |   8000/api/         | - Alembic Migration & Seeding  |   |
|   +------------------------------------+                     | - Non-root user: janadhwani    |   |
|                     \                                        +--------------------------------+   |
|                      \                                                       /                    |
|                       \             Internal Bridge Network                 /                     |
|                        +------------------+--------------------------------+                      |
|                                           |                                                       |
|                                           | postgresql://janadhwani_user:...@db:5432              |
|                                           v                                                       |
|                              +---------------------------------------+                            |
|                              | janadhwani-db                         |                            |
|                              | (postgres:16-alpine)                  |                            |
|                              |                                       |                            |
|                              | - Relational schema & JSON embeddings |                            |
|                              | - Healthcheck: pg_isready             |                            |
|                              | - Persistent Volume: postgres_data    |                            |
|                              +---------------------------------------+                            |
|                                                  |                                                |
|                                                  v                                                |
|                                      [ Persistent Docker Volume ]                                 |
|                                      janadhwani_postgres_data                                     |
|                                                                                                   |
+---------------------------------------------------------------------------------------------------+
```

---

## 2. Service Specifications

### A. PostgreSQL Database (`db`)
- **Base Image**: `postgres:16-alpine`
- **Container Name**: `janadhwani-db`
- **Volume Mount**: `postgres_data` mounted to `/var/lib/postgresql/data` ensures data persistence across container restarts and updates.
- **Healthcheck**: Executes `pg_isready -U janadhwani_user -d janadhwani_db` every 10 seconds. The backend service will NOT start until the database is fully initialized and reporting healthy.

### B. Intelligence Backend (`backend`)
- **Base Image**: Multi-stage `python:3.10-slim`
- **Container Name**: `janadhwani-backend`
- **Security Hardening**:
  - Non-root user execution (`janadhwani`, UID 1000).
  - Multi-stage build discards compilation toolchains (`build-essential`, `libpq-dev`), minimizing final image attack surface.
- **Entrypoint Lifecycle (`docker-entrypoint.sh`)**:
  1. Awaits database readiness.
  2. Executes `python -m alembic upgrade head` to apply all database migrations.
  3. Executes idempotent seed verification (`seed_database`) to ensure baseline departments, categories, and wards are populated.
  4. Launches high-performance asynchronous Uvicorn workers on port 8000.
- **Healthcheck**: Queries `curl -f http://localhost:8000/api/health` every 30 seconds.

### C. Nginx Web & Reverse Proxy (`frontend`)
- **Base Image**: Multi-stage build:
  - **Stage 1 (Builder)**: `node:20-alpine` runs `npm ci` and `npm run build` (Type check and Vite production bundle).
  - **Stage 2 (Runtime)**: `nginx:1.27-alpine` serves the precompiled static assets from `/usr/share/nginx/html`.
- **Nginx Reverse Proxy Configuration (`nginx.conf`)**:
  - Proxies `/api/` directly to `http://backend:8000/api/`.
  - Supports WebSocket connections and streaming uploads (up to 20 MB for voice recordings).
  - Configures Single Page Application (SPA) routing with `try_files $uri $uri/ /index.html;` so deep URLs (`/admin`, `/track`) reload cleanly.
  - Implements Gzip compression and 1-year cache headers on static hashed chunks.

---

## 3. Quickstart & Deployment Instructions

### Starting the Multi-Container Stack
From the project root directory, run:
```bash
docker-compose up --build -d
```

### Access URLs
| Service | URL | Purpose |
|---|---|---|
| **Citizen Submission Portal** | `http://localhost/` or `http://localhost:3000/` | Spoken / typed Kannada grievance filing |
| **Grievance Tracking** | `http://localhost/track` | Citizen bilingual status lookup |
| **Admin Intelligence Dashboard** | `http://localhost/admin` | Municipal officer triage & analytics |
| **Backend REST API Docs** | `http://localhost:8000/api/docs` | Interactive Swagger / OpenAPI console |
| **Backend Healthcheck** | `http://localhost:8000/api/health` | Container monitoring endpoint |

### Inspecting Logs
```bash
# View all logs
docker-compose logs -f

# View backend AI inference logs
docker-compose logs -f backend
```

### Stopping the Stack
```bash
# Stop containers (preserves database data)
docker-compose down

# Stop containers and remove persistent volume
docker-compose down -v
```

---

## 4. Production Security & Environment Hardening

1. **Non-Root Execution**: The backend container runs as dedicated user `janadhwani` without sudo privileges, adhering to the principle of least privilege.
2. **Offline Model Execution**: Container environment variables `HF_HUB_OFFLINE=1` and `TRANSFORMERS_OFFLINE=1` ensure models run in air-gapped or restricted network environments without attempting unvetted external calls.
3. **CORS Isolation**: The FastAPI backend restricts Allowed Origins to `http://localhost,http://127.0.0.1` and the containerized frontend.
4. **Volume Persistence**: PostgreSQL relational tables and duplicate cluster relationships are isolated in named volume `janadhwani_postgres_data`.

---

## 5. Viva Voce Examination Questions & Answers

**Q1: Why use a multi-stage Dockerfile for the frontend instead of serving Vite via Node.js?**
> In development, Vite runs on Node.js to provide Hot Module Replacement (HMR). However, in production, serving a static React SPA through Node.js incurs high memory usage (~120 MB RAM), slower static asset delivery, and introduces unnecessary Node runtime attack vectors. By using a multi-stage build, Node.js is used solely to compile the TypeScript and Vite bundle, after which only the static artifacts are copied into `nginx:alpine` (~25 MB total image, <10 MB RAM, and near-instant static delivery).

**Q2: What is the purpose of the Docker Compose `condition: service_healthy` dependency?**
> A common failure mode in containerized microservices is a race condition where the backend container boots up and attempts database migrations before PostgreSQL has finished initializing its socket, leading to fatal `connection refused` crashes. By defining a healthcheck (`pg_isready`) on the `db` service and specifying `depends_on: { db: { condition: service_healthy } }`, Docker Compose guarantees that the backend container will not launch until the database is fully listening.

**Q3: How does Nginx reverse proxying resolve Cross-Origin Resource Sharing (CORS) issues in production?**
> In production, the citizen's browser accesses `http://localhost/` for both the UI and the API (`/api/complaints`). Nginx handles `/api/` requests internally on the Docker bridge network (`http://backend:8000/api/`). Because both the web page and the API requests originate from the same domain and port (`localhost:80`), browser Same-Origin Policy is satisfied, eliminating preflight CORS latency and cross-origin blocking.
