# Solaris Backend Test Suite

Comprehensive test suite for the Solaris Terminal backend API.

## Test Structure

```
tests/
├── conftest.py                    # Global test configuration and fixtures
├── unit/                          # Unit tests (fast, isolated)
│   ├── test_core/                 # Core component tests
│   │   ├── test_circuit_breaker.py
│   │   └── test_rate_limiter.py
│   └── test_services/             # Service layer tests
│       ├── test_cache_service.py
│       └── test_event_service.py
├── integration/                   # Integration tests (requires DB/Redis)
│   ├── test_api/                  # API endpoint tests
│   │   ├── test_health.py
│   │   └── test_events.py
│   └── test_database/             # Database/repository tests
│       └── test_event_repository.py
├── e2e/                          # End-to-end tests
│   └── test_api_workflows.py
└── fixtures/                     # Test data and fixtures
    └── sample_events.py
```

## Running Tests

### Run All Tests
```bash
cd solaris-core/backend
pytest
```

### Run by Test Type
```bash
# Unit tests only (fast, no external dependencies)
pytest -m unit

# Integration tests (requires PostgreSQL and Redis)
pytest -m integration

# Database tests only
pytest -m database

# End-to-end tests
pytest -m e2e
```

### Run Specific Test Files
```bash
# Circuit breaker tests
pytest tests/unit/test_core/test_circuit_breaker.py -v

# Event API tests
pytest tests/integration/test_api/test_events.py -v
```

### Run with Coverage
```bash
pytest --cov=app --cov-report=html --cov-report=term-missing
```

## Test Configuration

### Environment Variables

Create a `.env.test` file or set environment variables:

```bash
# Test Database (PostgreSQL with PostGIS)
TEST_DB_URL=postgresql+asyncpg://postgres:postgres@localhost:5432/solaris_test

# Test Redis
TEST_REDIS_URL=redis://localhost:6379/15

# Other settings
ENVIRONMENT=test
LOG_LEVEL=WARNING
```

### pytest.ini Configuration

The test suite is configured via [`pytest.ini`](pytest.ini):

- **asyncio_mode**: `auto` - Automatic async test detection
- **Markers**: `unit`, `integration`, `database`, `redis`, `e2e`, `slow`
- **Coverage**: Minimum 80% coverage required

## Fixtures

### Database Fixtures

- `test_engine`: Async SQLAlchemy engine for tests
- `db_session`: Fresh database session per test
- `db_session_with_cleanup`: Session with automatic cleanup

### Application Fixtures

- `app`: Configured FastAPI application
- `async_client`: HTTPX async client for API testing

### Data Fixtures

- `event_factory`: Factory for creating test events
- `sample_event`: Single sample event
- `sample_events`: Batch of 10 sample events
- `sample_event_data`: Sample event data dictionary

### Mock Fixtures

- `mock_cache_backend`: Mock cache backend
- `redis_client`: Mock Redis client

## Writing Tests

### Unit Test Example

```python
import pytest
from app.core.circuit_breaker import CircuitBreaker, CircuitState

@pytest.mark.unit
class TestCircuitBreaker:
    async def test_initial_state_is_closed(self):
        breaker = CircuitBreaker(name="test")
        assert breaker.state == CircuitState.CLOSED
```

### Integration Test Example

```python
import pytest
from httpx import AsyncClient

@pytest.mark.integration
class TestHealthEndpoints:
    async def test_health_endpoint_returns_200(self, async_client: AsyncClient):
        response = await async_client.get("/health")
        assert response.status_code == 200
```

### Using Factories

```python
@pytest.mark.integration
async def test_create_event(self, db_session, event_factory):
    event = await event_factory.create(
        db_session,
        event_code="010",
        goldstein_scale=3.0,
    )
    assert event.id is not None
    assert event.event_code == "010"
```

## Test Data

Sample event data is available in [`tests/fixtures/sample_events.py`](fixtures/sample_events.py):

- `SAMPLE_EVENTS_DATA`: 10 sample GDELT events
- `BOUNDING_BOXES`: Predefined geographic regions
- Helper functions for filtering events

## Continuous Integration

The test suite is designed to run in CI environments:

1. **Unit tests**: Run on every commit (fast feedback)
2. **Integration tests**: Run on PRs (requires services)
3. **E2E tests**: Run before releases

### GitHub Actions Example

```yaml
name: Tests
on: [push, pull_request]

jobs:
  test:
    runs-on: ubuntu-latest
    services:
      postgres:
        image: postgis/postgis:15-3.3
        env:
          POSTGRES_PASSWORD: postgres
          POSTGRES_DB: solaris_test
      redis:
        image: redis:7-alpine
    steps:
      - uses: actions/checkout@v3
      - uses: actions/setup-python@v4
        with:
          python-version: '3.11'
      - run: pip install -e ".[dev]"
      - run: pytest -v --cov=app
```

## Troubleshooting

### Database Connection Issues

Ensure PostgreSQL with PostGIS extension is running:
```bash
docker run -d \
  -e POSTGRES_PASSWORD=postgres \
  -e POSTGRES_DB=solaris_test \
  -p 5432:5432 \
  postgis/postgis:15-3.3
```

### Redis Connection Issues

Ensure Redis is running:
```bash
docker run -d -p 6379:6379 redis:7-alpine
```

### Test Database Not Found

The test database is created automatically. If you see errors:
```bash
# Create database manually
psql -U postgres -c "CREATE DATABASE solaris_test;"
psql -U postgres -d solaris_test -c "CREATE EXTENSION postgis;"
```

## Code Coverage

Current coverage targets:

- **Overall**: 80%
- **Core modules**: 90%
- **API endpoints**: 85%

View coverage report:
```bash
pytest --cov=app --cov-report=html
open htmlcov/index.html
```
