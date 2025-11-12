# Claude Automation Orchestrator - Architecture Documentation

## Overview

The Claude Automation Orchestrator is a full-stack application for managing Claude-powered automation workflows. The system enables users to create projects, define workflows with multiple steps, execute automation runs, and monitor performance through a comprehensive dashboard.

## System Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                         Frontend (React)                     │
│  ┌─────────────┐  ┌─────────────┐  ┌──────────────────┐   │
│  │  Dashboard  │  │   Projects  │  │   Workflow       │   │
│  │    Page     │  │    Detail   │  │    Detail        │   │
│  └─────────────┘  └─────────────┘  └──────────────────┘   │
│         │                │                   │              │
│         └────────────────┼───────────────────┘              │
│                          │                                  │
│                  ┌───────▼────────┐                        │
│                  │   React Query  │                        │
│                  │   (State Mgmt) │                        │
│                  └───────┬────────┘                        │
│                          │                                  │
│                  ┌───────▼────────┐                        │
│                  │  API Client    │                        │
│                  │  (Axios)       │                        │
│                  └───────┬────────┘                        │
└──────────────────────────┼──────────────────────────────────┘
                           │ HTTP/REST
                           │
┌──────────────────────────▼──────────────────────────────────┐
│                    Backend (FastAPI)                         │
│  ┌──────────────────────────────────────────────────────┐  │
│  │                    Routers                            │  │
│  │  ┌──────────┐ ┌──────────┐ ┌──────────┐ ┌─────────┐ │  │
│  │  │ Projects │ │Workflows │ │   Runs   │ │Dashboard│ │  │
│  │  └────┬─────┘ └────┬─────┘ └────┬─────┘ └────┬────┘ │  │
│  └───────┼────────────┼────────────┼─────────────┼──────┘  │
│          │            │            │             │          │
│  ┌───────▼────────────▼────────────▼─────────────▼──────┐  │
│  │              CRUD Operations Layer                    │  │
│  └───────────────────────┬───────────────────────────────┘  │
│                          │                                  │
│  ┌───────────────────────▼───────────────────────────────┐  │
│  │           SQLAlchemy ORM & Database Layer            │  │
│  └───────────────────────┬───────────────────────────────┘  │
└──────────────────────────┼──────────────────────────────────┘
                           │
                  ┌────────▼─────────┐
                  │  SQLite / PSQL   │
                  │    Database      │
                  └──────────────────┘
```

## Technology Stack

### Backend
- **Framework**: FastAPI 0.115.5
- **ORM**: SQLAlchemy 2.0.36
- **Validation**: Pydantic 2.9.2
- **Database**: SQLite (development) / PostgreSQL (production)
- **Testing**: pytest 8.3.3
- **Server**: Uvicorn 0.32.1

### Frontend
- **Framework**: React 19.2.0
- **Language**: TypeScript 5.9.3
- **Build Tool**: Vite 7.1.9
- **State Management**: TanStack Query 5.90.2
- **HTTP Client**: Axios 1.12.2
- **Charts**: Recharts 2.15.3

### DevOps
- **Containerization**: Docker & Docker Compose
- **Web Server**: Nginx (for frontend in production)
- **Environment**: Node 20, Python 3.11

## Data Model

### Entity Relationship Diagram

```
┌─────────────┐           ┌──────────────┐          ┌─────────────────┐
│   Project   │ 1       * │   Workflow   │ 1      * │  WorkflowStep   │
│─────────────│───────────│──────────────│──────────│─────────────────│
│ id          │           │ id           │          │ id              │
│ name        │           │ project_id   │          │ workflow_id     │
│ description │           │ name         │          │ name            │
│ owner       │           │ description  │          │ description     │
│ status      │           │ trigger      │          │ order           │
│ created_at  │           │ created_at   │          │ action_type     │
│ updated_at  │           │              │          │ config          │
└─────────────┘           └──────┬───────┘          └─────────────────┘
                                 │
                                 │ 1
                                 │
                                 │ *
                          ┌──────▼────────┐
                          │ AutomationRun │
                          │───────────────│
                          │ id            │
                          │ workflow_id   │
                          │ status        │
                          │ triggered_by  │
                          │ notes         │
                          │ started_at    │
                          │ finished_at   │
                          └───────┬───────┘
                                  │ 1
                                  │
                                  │ *
                          ┌───────▼────────┐
                          │   RunEvent     │
                          │────────────────│
                          │ id             │
                          │ run_id         │
                          │ step_id        │
                          │ status         │
                          │ message        │
                          │ context        │
                          │ timestamp      │
                          └────────────────┘
```

### Relationships

1. **Project → Workflow** (One-to-Many, Cascade Delete)
   - A project can have multiple workflows
   - Deleting a project deletes all its workflows

2. **Workflow → WorkflowStep** (One-to-Many, Cascade Delete)
   - A workflow consists of ordered steps
   - Steps define the automation actions

3. **Workflow → AutomationRun** (One-to-Many)
   - Each execution of a workflow creates a run
   - Tracks execution status and timing

4. **AutomationRun → RunEvent** (One-to-Many, Cascade Delete)
   - Events log the progress of a run
   - Each event captures status changes and messages

## API Endpoints

### Projects
```
GET    /projects              - List all projects (paginated)
POST   /projects              - Create a new project
GET    /projects/{id}         - Get project by ID
PATCH  /projects/{id}         - Update project
DELETE /projects/{id}         - Delete project
```

### Workflows
```
POST   /workflows/projects/{project_id}  - Create workflow for project
GET    /workflows/{id}                   - Get workflow by ID
PATCH  /workflows/{id}                   - Update workflow
```

### Automation Runs
```
POST   /runs/workflows/{workflow_id}     - Create a new run
GET    /runs/workflows/{workflow_id}     - List runs for workflow (paginated)
PATCH  /runs/{id}                        - Update run status
POST   /runs/{id}/events                 - Append event to run
```

### Dashboard
```
GET    /dashboard/metrics                - Get dashboard metrics
```

### Health Check
```
GET    /healthz                          - Health check endpoint
```

## Key Features

### 1. Pagination
All list endpoints support pagination with `skip` and `limit` query parameters:
```
GET /projects?skip=0&limit=50
```
- Default limit: 50
- Maximum limit: 100 (enforced)

### 2. Validation
Comprehensive Pydantic validation with constraints:
- String fields: min/max length
- Numeric fields: range validation
- Type safety with TypeScript on frontend

### 3. Error Handling
- Backend: Proper HTTP status codes and error messages
- Frontend: Error boundary and error interceptors
- Logging: Structured logging throughout the application

### 4. Performance Optimization
- SQL aggregations for dashboard metrics (no in-memory processing)
- Database indexes on foreign keys
- React Query caching with 30s stale time
- Nginx caching for static assets

### 5. Security
- CORS configuration (environment-based)
- Input sanitization via Pydantic
- SQL injection prevention via SQLAlchemy ORM
- Security headers in Nginx configuration

## Project Structure

```
claude-computer-use/
├── backend/
│   ├── app/
│   │   ├── __init__.py
│   │   ├── main.py              # FastAPI application entry point
│   │   ├── database.py          # Database configuration
│   │   ├── models.py            # SQLAlchemy models
│   │   ├── schemas.py           # Pydantic schemas
│   │   ├── crud.py              # CRUD operations
│   │   ├── utils.py             # Utility functions
│   │   ├── dependencies.py      # FastAPI dependencies
│   │   ├── services.py          # Business logic
│   │   └── routers/
│   │       ├── projects.py      # Project endpoints
│   │       ├── workflows.py     # Workflow endpoints
│   │       ├── runs.py          # Run endpoints
│   │       └── dashboard.py     # Dashboard endpoints
│   ├── tests/
│   │   ├── test_projects.py     # Integration tests
│   │   ├── test_crud.py         # CRUD operation tests
│   │   └── test_validation.py   # Validation tests
│   ├── requirements.txt
│   ├── Dockerfile
│   ├── .dockerignore
│   └── .env.example
│
├── frontend/
│   ├── src/
│   │   ├── main.tsx             # React entry point
│   │   ├── App.tsx              # Root component
│   │   ├── api/
│   │   │   ├── client.ts        # Axios configuration
│   │   │   └── projects.ts      # API functions
│   │   ├── hooks/
│   │   │   └── useProjects.ts   # React Query hooks
│   │   ├── pages/
│   │   │   ├── Dashboard.tsx
│   │   │   ├── ProjectDetail.tsx
│   │   │   └── WorkflowDetail.tsx
│   │   ├── components/
│   │   │   └── ErrorBoundary.tsx
│   │   └── types/
│   │       └── index.ts         # TypeScript types
│   ├── Dockerfile
│   ├── nginx.conf
│   ├── .dockerignore
│   └── .env.example
│
├── docker-compose.yml
└── ARCHITECTURE.md (this file)
```

## Deployment

### Development

1. **Backend**:
   ```bash
   cd backend
   pip install -r requirements.txt
   uvicorn app.main:app --reload
   ```

2. **Frontend**:
   ```bash
   cd frontend
   npm install
   npm run dev
   ```

### Production (Docker)

```bash
# Build and start all services
docker-compose up -d

# View logs
docker-compose logs -f

# Stop services
docker-compose down
```

The application will be available at:
- Frontend: http://localhost:3000
- Backend: http://localhost:8000
- API Docs: http://localhost:8000/docs

## Environment Variables

### Backend
```env
ORCHESTRATOR_DB_URL=sqlite:///./data/orchestrator.db
CORS_ORIGINS=http://localhost:3000
ORCHESTRATOR_SKIP_SEED=0
LOG_LEVEL=INFO
```

### Frontend
```env
VITE_API_BASE_URL=http://localhost:8000
```

## Testing

### Backend Tests
```bash
cd backend
pytest tests/ -v
```

Test coverage:
- **test_projects.py**: Integration tests for full lifecycle
- **test_crud.py**: Unit tests for all CRUD operations
- **test_validation.py**: Validation and error handling tests

### Frontend Tests
```bash
cd frontend
npm test
```

## Performance Considerations

1. **Database Queries**
   - Use SQL aggregations for metrics
   - Implement pagination on all list endpoints
   - Add indexes on foreign keys

2. **Caching**
   - React Query with 30-second stale time
   - Nginx caching for static assets
   - Browser caching with proper cache headers

3. **Optimization**
   - Lazy loading of routes
   - Debouncing of search inputs
   - Optimistic updates in React Query

## Security Considerations

1. **API Security**
   - CORS restricted to specific origins
   - Input validation at API boundary
   - SQL injection prevention via ORM

2. **Frontend Security**
   - XSS protection headers
   - Content Security Policy (CSP)
   - Secure cookie settings

3. **Deployment Security**
   - Environment-based configuration
   - Secrets management (not in version control)
   - Regular dependency updates

## Future Enhancements

1. **Authentication & Authorization**
   - JWT-based authentication
   - Role-based access control (RBAC)
   - API key management

2. **Database Migration**
   - Integrate Alembic for schema migrations
   - Support PostgreSQL for production

3. **Monitoring & Observability**
   - Structured logging with correlation IDs
   - Metrics collection (Prometheus)
   - Distributed tracing (OpenTelemetry)

4. **CI/CD Pipeline**
   - GitHub Actions for automated testing
   - Automated deployments
   - Code quality checks (linting, type checking)

5. **Advanced Features**
   - Webhook support for workflow triggers
   - Real-time updates via WebSockets
   - Workflow scheduling (cron-like)
   - Audit logs for compliance

## Troubleshooting

### Common Issues

1. **CORS Errors**
   - Ensure `CORS_ORIGINS` includes your frontend URL
   - Check that backend is running on expected port

2. **Database Connection**
   - Verify `ORCHESTRATOR_DB_URL` is correct
   - Check file permissions on SQLite database

3. **Build Failures**
   - Clear Docker cache: `docker-compose build --no-cache`
   - Check Node/Python versions match requirements

## Contributing

When contributing to this project:

1. Follow existing code style
2. Add tests for new features
3. Update documentation
4. Ensure all tests pass
5. Keep commits focused and descriptive

## License

[Add license information here]

## Contact

[Add contact information here]
