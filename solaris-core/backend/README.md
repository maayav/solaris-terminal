# Solaris Terminal Backend

FastAPI-based backend for the Solaris Terminal - Financial & Geopolitical Event Intelligence Platform.

## Architecture

The backend follows **Clean Architecture** principles with 5 distinct layers:

```
┌─────────────────────────────────────────────────────────────┐
│  PRESENTATION LAYER  - API Routes (FastAPI), Middleware     │
├─────────────────────────────────────────────────────────────┤
│  SERVICE LAYER       - Business Logic (Events, Market, etc) │
├─────────────────────────────────────────────────────────────┤
│  REPOSITORY LAYER    - Data Access (PostgreSQL/PostGIS)     │
├─────────────────────────────────────────────────────────────┤
│  CLIENT LAYER        - External API Clients                 │
├─────────────────────────────────────────────────────────────┤
│  INFRASTRUCTURE LAYER - PostgreSQL, Redis, BigQuery, APIs   │
└─────────────────────────────────────────────────────────────┘
```

## Quick Start

### Prerequisites

- Python 3.11+
- PostgreSQL 16 with PostGIS extension
- Redis 7
- Google Cloud credentials (for BigQuery access)

### Installation

1. **Create virtual environment:**
```bash
cd solaris-core/backend
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
```

2. **Install dependencies:**
```bash
pip install -e ".[dev]"
```

3. **Set up environment variables:**
```bash
cp .env.example .env
# Edit .env with your configuration
```

4. **Run database migrations:**
```bash
alembic upgrade head
```

5. **Start the development server:**
```bash
uvicorn app.main:app --reload
```

### Docker Setup

```bash
docker-compose up -d
```

This starts:
- API server on http://localhost:8000
- PostgreSQL with PostGIS on port 5432
- Redis on port 6379

## API Documentation

When running locally, API documentation is available at:
- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

### Key Endpoints

| Endpoint | Description |
|----------|-------------|
| `GET /health` | Health check |
| `GET /api/v1/events` | List events with filters |
| `GET /api/v1/events/latest` | Get recent events |
| `GET /api/v1/events/{id}` | Get event by ID |
| `GET /api/v1/events/bbox/search` | Search by bounding box |

## Project Structure

```
app/
├── api/
│   ├── middleware/      # Custom middleware
│   └── v1/              # API routes
│       ├── events.py    # Event endpoints
│       ├── health.py    # Health checks
│       └── market.py    # Market data endpoints
├── clients/             # External API clients
│   ├── bigquery_client.py   # GDELT BigQuery
│   └── redis_client.py      # Redis cache
├── core/                # Core utilities
│   └── logging.py       # Structured logging
├── models/
│   ├── database/        # SQLAlchemy models
│   │   ├── base.py      # Base model
│   │   ├── event.py     # Event model
│   │   └── session.py   # DB session
│   ├── domain/          # Domain models
│   └── schemas/         # Pydantic schemas
│       └── event.py     # Event schemas
├── repositories/        # Data access layer
│   ├── base.py          # Base repository
│   └── event.py         # Event repository
├── services/            # Business logic
│   └── event_service.py # Event service
├── config.py            # Configuration
└── main.py              # Application entry
```

## External APIs

| API | Purpose | Rate Limit |
|-----|---------|------------|
| **BigQuery (GDELT)** | Event data source | 1TB/month free |
| **Finnhub** | Real-time stock quotes | 60 calls/min |
| **Alpha Vantage** | Historical OHLC data | 5 calls/min |
| **FRED** | Macro indicators | 120 calls/day |

## Testing

```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=app --cov-report=html

# Run specific test types
pytest -m unit
pytest -m integration
```

## Development

### Code Quality

```bash
# Format code
ruff format .

# Lint
ruff check .

# Type check
mypy app
```

### Database Migrations

```bash
# Create migration
alembic revision --autogenerate -m "description"

# Apply migrations
alembic upgrade head

# Rollback
alembic downgrade -1
```

## Configuration

All configuration is managed through environment variables (see `.env.example`):

- `DB_URL` - PostgreSQL connection string
- `REDIS_URL` - Redis connection string
- `BQ_PROJECT_ID` - BigQuery project
- `FINNHUB_API_KEY` - Finnhub API key
- `ALPHA_VANTAGE_API_KEY` - Alpha Vantage API key
- `FRED_API_KEY` - FRED API key

## License

MIT
