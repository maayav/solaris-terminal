# Solaris Terminal API Documentation

## Overview

The Solaris Terminal API provides access to geopolitical events from GDELT and financial market data.

**Base URL:** `http://localhost:8000`

**OpenAPI Docs:** `http://localhost:8000/docs`

---

## Authentication

> ⚠️ **Note:** Authentication is currently disabled for local development. All endpoints are publicly accessible.

---

## Endpoints

### Events

#### List Events
```http
GET /api/v1/events
```

Query Parameters:
| Parameter | Type | Description |
|-----------|------|-------------|
| `page` | int | Page number (default: 1) |
| `page_size` | int | Items per page (default: 50, max: 500) |
| `start_date` | datetime | Filter from date |
| `end_date` | datetime | Filter to date |
| `country_code` | string | Filter by country |
| `event_code` | string | Filter by CAMEO event code |
| `quad_class` | int | Filter by quad class (1-4) |
| `min_goldstein` | float | Min Goldstein scale (-10 to 10) |
| `max_goldstein` | float | Max Goldstein scale (-10 to 10) |
| `actor1_country` | string | Actor 1 country code |
| `actor2_country` | string | Actor 2 country code |
| `sort_by` | string | Sort field (date, goldstein_scale, num_mentions, avg_tone) |
| `sort_order` | string | Sort order (asc, desc) |

Response:
```json
{
  "items": [...],
  "total": 1000,
  "page": 1,
  "page_size": 50,
  "pages": 20
}
```

#### Get Latest Events
```http
GET /api/v1/events/latest
```

Query Parameters:
| Parameter | Type | Description |
|-----------|------|-------------|
| `limit` | int | Number of events (default: 100, max: 500) |

#### Get Event by ID
```http
GET /api/v1/events/{event_id}
```

Response:
```json
{
  "id": 123456789,
  "date": "2026-02-01T00:00:00Z",
  "event_code": "010",
  "event_base_code": "01",
  "event_root_code": "0",
  "quad_class": 1,
  "goldstein_scale": 3.0,
  "avg_tone": 5.2,
  "num_mentions": 10,
  "num_sources": 3,
  "num_articles": 5,
  "actor1": {
    "code": "USA",
    "name": "United States",
    "country_code": "USA"
  },
  "actor2": {
    "code": "CHN",
    "name": "China",
    "country_code": "CHN"
  },
  "location": {
    "full_name": "Washington, DC, United States",
    "country_code": "US",
    "adm1_code": "USDC",
    "lat": 38.9072,
    "lon": -77.0369,
    "geo_type": 3
  },
  "source_url": "https://example.com/news",
  "source_name": "example.com",
  "datetime_added": "2026-02-01T12:00:00Z",
  "created_at": "2026-02-01T12:00:00Z",
  "updated_at": "2026-02-01T12:00:00Z"
}
```

#### Search by Bounding Box
```http
GET /api/v1/events/bbox/search
```

Query Parameters:
| Parameter | Type | Description |
|-----------|------|-------------|
| `min_lat` | float | Minimum latitude (-90 to 90) |
| `max_lat` | float | Maximum latitude (-90 to 90) |
| `min_lon` | float | Minimum longitude (-180 to 180) |
| `max_lon` | float | Maximum longitude (-180 to 180) |
| `limit` | int | Maximum results (default: 500, max: 1000) |

---

### Market Data

#### Get Market Data
```http
GET /api/v1/market
```

> ⚠️ **Note:** Market data endpoints are currently skeleton implementations.

---

### Health Checks

#### Health Status
```http
GET /health
```

Response:
```json
{
  "status": "healthy",
  "version": "0.1.0",
  "timestamp": "2026-02-01T12:00:00Z",
  "services": {
    "database": "connected",
    "redis": "connected"
  }
}
```

#### Readiness Probe
```http
GET /ready
```

#### Liveness Probe
```http
GET /live
```

---

## CORS

The API is configured to accept cross-origin requests from:
- `http://localhost:3000`
- `http://localhost:5173`
- `http://127.0.0.1:3000`
- `http://127.0.0.1:5173`

For local development, the frontend can run on any of these ports.

---

## Rate Limiting

Rate limiting is implemented but currently set to generous limits for local development.

---

## Error Responses

All errors follow this format:
```json
{
  "detail": "Error message"
}
```

Common status codes:
| Code | Meaning |
|------|---------|
| 400 | Bad Request - Invalid parameters |
| 404 | Not Found - Resource doesn't exist |
| 422 | Validation Error - Invalid input data |
| 500 | Internal Server Error |
