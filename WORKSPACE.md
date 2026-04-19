# Solaris Terminal - Workspace Structure

A scalable monorepo structure designed for growth.

```
solaris-terminal/
├── .env → config/environments/.env.development (symlink)
│
├── solaris-core/                 # Main application
│   ├── backend/                  # FastAPI backend
│   │   ├── app/
│   │   │   ├── api/              # API layer
│   │   │   │   ├── v1/           # API version 1
│   │   │   │   ├── v2/           # Future versions
│   │   │   │   └── middleware/   # Auth, CORS, rate limiting
│   │   │   ├── services/         # Business logic
│   │   │   ├── repositories/     # Data access layer
│   │   │   ├── clients/          # External API clients
│   │   │   ├── models/
│   │   │   │   ├── domain/       # Domain entities
│   │   │   │   ├── schemas/      # Pydantic schemas
│   │   │   │   └── database/     # SQLAlchemy models
│   │   │   ├── core/             # Utilities, exceptions, logging
│   │   │   └── tasks/            # Background tasks
│   │   ├── alembic/              # Database migrations
│   │   ├── tests/
│   │   │   ├── unit/
│   │   │   ├── integration/
│   │   │   └── e2e/
│   │   ├── scripts/              # Utility scripts
│   │   ├── docker/               # Backend-specific Docker files
│   │   └── docs/                 # Backend documentation
│   │
│   ├── frontend/                 # Frontend application
│   │   ├── src/
│   │   │   ├── components/
│   │   │   │   ├── common/       # Reusable components
│   │   │   │   ├── features/     # Feature-specific components
│   │   │   │   └── layout/       # Layout components
│   │   │   ├── pages/            # Page components
│   │   │   ├── hooks/            # Custom React hooks
│   │   │   ├── utils/            # Helper functions
│   │   │   ├── services/         # API client services
│   │   │   ├── stores/           # State management
│   │   │   ├── types/            # TypeScript types
│   │   │   ├── styles/           # CSS/SCSS files
│   │   │   └── assets/           # Static assets
│   │   ├── public/               # Public static files
│   │   └── tests/
│   │
│   └── shared/                   # Shared between frontend/backend
│       ├── types/                # Shared type definitions
│       ├── constants/            # Shared constants
│       └── utils/                # Shared utilities
│
├── config/                       # Configuration
│   ├── credentials/              # Service account keys (gitignored)
│   │   └── gcp-service-account.json
│   ├── environments/             # Environment configs
│   │   ├── .env.example          # Template
│   │   └── .env.development      # Your local env (gitignored)
│   └── secrets/                  # Secret templates
│
├── docs/                         # Project-wide documentation
│   ├── planning/                 # Planning documents
│   │   ├── Backend-Architecture.md
│   │   ├── MVP-Product-Specification.md
│   │   └── Solaris-Terminal-Detailed-MVP-Plan.md
│   ├── context/                  # Context & research docs
│   ├── api/                      # API documentation
│   ├── architecture/             # Architecture docs
│   ├── deployment/               # Deployment guides
│   └── runbooks/                 # Operational runbooks
│
├── infrastructure/               # Deployment & infrastructure
│   ├── docker/                   # Root Docker Compose files
│   ├── kubernetes/
│   │   ├── base/                 # Base K8s manifests
│   │   └── overlays/             # Environment-specific overlays
│   │       ├── development/
│   │       ├── staging/
│   │       └── production/
│   ├── terraform/
│   │   ├── modules/              # Reusable Terraform modules
│   │   └── environments/         # Per-environment configs
│   └── scripts/                  # Deployment scripts
│
├── services/                     # Additional microservices
│   ├── scheduler/                # Background job scheduler
│   ├── workers/                  # Worker processes
│   └── gateway/                  # API gateway (if needed)
│
├── data/                         # Data management
│   ├── raw/                      # Raw data imports
│   ├── processed/                # Processed data
│   ├── migrations/               # Data migrations
│   ├── seeds/                    # Seed data for development
│   └── backups/                  # Backup scripts/configs
│
└── libs/                         # Shared libraries
    ├── python/                   # Python packages
    └── typescript/               # TypeScript packages
```

## Adding New Components

### New API Endpoints
Add to `solaris-core/backend/app/api/v1/` or create `v2/` for breaking changes.

### New External APIs
Add client in `solaris-core/backend/app/clients/`.

### New Services
Create a new directory under `services/` with its own structure.

### New Databases
1. Add client in `solaris-core/backend/app/clients/`
2. Add repository in `solaris-core/backend/app/repositories/`
3. Add models in `solaris-core/backend/app/models/database/`
4. Add migrations in `solaris-core/backend/alembic/versions/`

### Environment Variables
1. Add to `config/environments/.env.example`
2. Update your local `config/environments/.env.development`
3. Update `solaris-core/backend/.env` for backend-specific settings

## Quick Reference

### Backend Development
```bash
cd solaris-core/backend

# Start services
docker-compose up -d

# Run tests
docker-compose exec api pytest

# API docs available at http://localhost:8000/docs
```

### Frontend Development (Coming Soon)
```bash
cd solaris-core/frontend

# Install dependencies
npm install

# Start dev server
npm run dev

# Frontend will be at http://localhost:3000 or http://localhost:5173
```

### API Endpoints
| Endpoint | Description |
|----------|-------------|
| `GET /api/v1/events` | List GDELT events with filtering |
| `GET /api/v1/events/latest` | Get latest events |
| `GET /api/v1/events/{id}` | Get event by ID |
| `GET /api/v1/events/bbox/search` | Search by geographic bounds |
| `GET /api/v1/market` | Market data (skeleton) |
| `GET /health` | Health check |

### CORS Configuration
Backend is configured to accept requests from:
- `http://localhost:3000`
- `http://localhost:5173`
- `http://127.0.0.1:3000`
- `http://127.0.0.1:5173`

Update `SECURITY_CORS_ORIGINS` in `.env` to add more origins.
