# Solaris Terminal MVP - Detailed Implementation Plan

**Version:** 2.0  
**Date:** January 31, 2026  
**Status:** Ready for Development Execution  
**Document Type:** Technical Specification & Development Roadmap  

---

## Executive Summary

Solaris Terminal is a **proactive event intelligence surface** that fuses global news (GDELT), geospatial context, and market data into a unified map-first interface. This document provides a comprehensive, actionable MVP plan that a development team can execute against immediately.

### Core Value Proposition
- **Zero-cost foundation**: Entirely free-tier infrastructure ($0-50/month)
- **Map-first visualization**: 2D/3D geospatial event plotting with severity encoding
- **Event-market correlation**: Contextual stock data alongside geopolitical events
- **Real-time intelligence**: GDELT-powered high-impact event detection

---

## 1. Success Criteria & KPIs

### 1.1 Technical Success Metrics (Must Achieve)

| Metric | Target | Measurement Method | Validation Gate |
|--------|--------|-------------------|-----------------|
| Map Load Time | < 3 seconds | Lighthouse / Custom timing | Sprint 2 Review |
| Event Query Response | < 200ms | API latency monitoring | Sprint 1 Review |
| System Uptime | > 99% | Uptime monitoring | Post-MVP |
| BigQuery Cost | < $10/month | GCP billing dashboard | Weekly |
| API Rate Limit Breaches | 0 | Error log monitoring | Daily |
| Event Coverage | > 1,000 events/day | Database count | Sprint 3 Review |
| Data Freshness | < 15 minutes | Timestamp comparison | Sprint 1 Review |

### 1.2 User Experience Success Metrics

| Metric | Target | Measurement Method |
|--------|--------|-------------------|
| Event Discovery Time | < 30 seconds | User testing sessions |
| Detail Panel Load | < 1 second | Performance monitoring |
| Filter Response | < 500ms | UI interaction timing |
| Error Rate | < 1% | Sentry/error tracking |
| User Engagement | 5+ events/session | Analytics tracking |

### 1.3 Product Success Criteria

**MVP Launch Gate Criteria:**
1. [ ] Core map functionality validated by 3+ external users
2. [ ] Event data quality confirmed through spot-checking (95% accuracy)
3. [ ] Stock correlation logic provides meaningful insights
4. [ ] System runs stably for 30 days without major issues
5. [ ] Technical foundation supports Phase 2 features
6. [ ] All P0/P1 features complete and tested

---

## 2. Prioritized Feature Breakdown

### 2.1 Feature Priority Matrix

| ID | Feature | Priority | Effort | Sprint | Dependencies |
|----|---------|----------|--------|--------|--------------|
| F-001 | Project setup & infrastructure | P0 | M | 1 | None |
| F-002 | BigQuery GDELT connection | P0 | M | 1 | F-001 |
| F-003 | PostgreSQL schema & PostGIS | P0 | S | 1 | F-001 |
| F-004 | Event ingestion service | P0 | L | 2 | F-002, F-003 |
| F-005 | Basic 2D map with Leaflet | P0 | M | 2 | F-001 |
| F-006 | Event markers with encoding | P0 | M | 2 | F-004, F-005 |
| F-007 | Time filter (24h/3d/7d) | P0 | S | 3 | F-006 |
| F-008 | Event detail panel | P0 | M | 3 | F-006 |
| F-009 | Event clustering | P1 | M | 3 | F-006 |
| F-010 | Region filter presets | P1 | S | 4 | F-005 |
| F-011 | Finnhub integration | P1 | M | 4 | F-001 |
| F-012 | Stock quote display | P1 | M | 4 | F-011, F-008 |
| F-013 | Event-ticker mapping | P1 | M | 5 | F-012 |
| F-014 | Alpha Vantage integration | P2 | M | 5 | F-001 |
| F-015 | Price sparklines | P2 | S | 5 | F-014, F-012 |
| F-016 | FRED API integration | P2 | M | 6 | F-001 |
| F-017 | Macro context panel | P2 | M | 6 | F-016 |
| F-018 | 3D globe view (Cesium) | P2 | L | 7 | F-005 |
| F-019 | Search by country/keyword | P3 | M | 8 | F-008 |
| F-020 | Legend & onboarding | P3 | S | 8 | All UI |

### 2.2 User Stories with Acceptance Criteria

#### Epic 1: Event Discovery & Visualization

**US-001: View Global Events on Map**
```
As an analyst, I want to see recent high-impact geopolitical events plotted on a world map,
so that I can visually identify global hotspots at a glance.

Acceptance Criteria:
- [ ] Map displays events from last 24-72 hours by default
- [ ] Events represented as interactive markers
- [ ] Markers color-coded by Goldstein severity:
    - Red: Goldstein < -5 (Severe negative)
    - Orange: Goldstein -5 to 0 (Moderate negative)
    - Yellow: Goldstein 0 to +5 (Neutral/Positive)
    - Green: Goldstein > +5 (Positive)
- [ ] Marker size correlates to NumMentions
- [ ] Map supports pan/zoom with < 100ms response
- [ ] Minimum 500 events load within 3 seconds

Definition of Done:
- Feature deployed to staging
- Unit tests > 80% coverage
- Performance benchmarks met
- Code reviewed and approved
```

**US-002: Filter Events by Time Range**
```
As an analyst, I want to filter events by time period,
so that I can focus on recent developments or historical patterns.

Acceptance Criteria:
- [ ] Time filter options: Last 24h, 3 days, 7 days
- [ ] Filter updates map markers without full page reload
- [ ] Selected filter persists during session
- [ ] Event count displayed for selected time range
- [ ] Default selection: Last 24 hours
- [ ] API response time < 200ms for filtered queries
```

**US-003: Filter Events by Geographic Region**
```
As an analyst, I want to filter events by geographic region,
so that I can focus on specific areas of interest.

Acceptance Criteria:
- [ ] Region presets: Global, North America, EMEA, APAC, LATAM
- [ ] Map viewport auto-adjusts to selected region
- [ ] Region filter combines with time filter (AND logic)
- [ ] Manual bounding box selection via map viewport (stretch)
```

**US-004: Event Clustering for Dense Regions**
```
As an analyst, I want to see clustered markers in dense event areas,
so that the map remains readable when many events occur in close proximity.

Acceptance Criteria:
- [ ] Markers cluster when zoomed out or in dense areas
- [ ] Cluster displays event count
- [ ] Clicking cluster zooms to reveal individual markers
- [ ] Cluster color indicates dominant severity within cluster
- [ ] Map remains responsive with 1000+ events
```

#### Epic 2: Event Detail Analysis

**US-005: View Event Details**
```
As an analyst, I want to click on any event marker to see detailed information,
so that I can understand the context and significance of the event.

Acceptance Criteria:
- [ ] Clicking marker opens detail panel (drawer/modal)
- [ ] Panel displays:
    - Event date/time
    - Actor 1 and Actor 2 names
    - Event type (CAMEO code + human-readable label)
    - Goldstein scale value
    - Average tone (sentiment)
    - Number of mentions
    - Geographic location (name + lat/lon)
- [ ] Source URL prominently displayed and clickable
- [ ] Panel can be closed to return to map view
- [ ] Panel loads within 1 second
```

**US-006: Access Source Articles**
```
As an analyst, I want to navigate to the original news source of an event,
so that I can verify information and read full context.

Acceptance Criteria:
- [ ] Source URL from GDELT displayed in event detail
- [ ] Link opens in new tab
- [ ] Link validated with visual indicator if broken
- [ ] Multiple sources shown if available (stretch)
```

#### Epic 3: Market Context Integration

**US-007: View Related Stock Tickers**
```
As an analyst, I want to see stock tickers potentially affected by an event,
so that I can assess market impact.

Acceptance Criteria:
- [ ] Event detail panel shows 3-5 related tickers
- [ ] Ticker mapping uses rules:
    - Country-based: Match event location to country ETFs/indexes
    - Actor-based: Match actor names to company tickers
    - Sector-based: Event type to sector ETFs
- [ ] Mapping configuration stored in JSON/config table
- [ ] Each ticker displays:
    - Current price
    - Daily change %
    - Mini sparkline (5-day trend)
```

**US-008: Real-time Stock Quotes**
```
As an analyst, I want to see current stock prices alongside events,
so that I can correlate price movements with event timing.

Acceptance Criteria:
- [ ] Prices fetched from Finnhub API
- [ ] Data caches for 1-5 minutes (respect 60 calls/min limit)
- [ ] Visual indicator shows last update time
- [ ] Graceful degradation if API unavailable
```

**US-009: Historical Price Context**
```
As an analyst, I want to see recent price history for related tickers,
so that I can identify trends and anomalies.

Acceptance Criteria:
- [ ] 5-10 day closing price sparkline per ticker
- [ ] Data sourced from Alpha Vantage
- [ ] Daily fetch to respect rate limits (5 calls/min)
- [ ] Cached in database to minimize API calls
```

#### Epic 4: Macro Context Panel

**US-010: View Macro Indicators**
```
As an analyst, I want to see key macroeconomic indicators alongside the event map,
so that I can interpret events within economic context.

Acceptance Criteria:
- [ ] Collapsible panel displays 3-5 FRED series:
    - Real GDP Growth (GDPC1)
    - Unemployment Rate (UNRATE)
    - VIX Volatility Index (VIXCLS)
    - 10-Year Treasury Yield (DGS10)
- [ ] Each indicator shows:
    - Current value
    - Previous period value
    - Trend arrow (up/down/stable)
    - Mini sparkline
- [ ] Data refreshes once daily
- [ ] Panel can be toggled visible/hidden
```

---

## 3. Technical Implementation Roadmap

### 3.1 System Architecture

```mermaid
flowchart TB
    subgraph Frontend["Frontend - React 18 + TypeScript"]
        UI[React Components]
        RL[React-Leaflet]
        Cesium[CesiumJS]
        State[Zustand State Mgmt]
        Charts[Recharts/Chart.js]
    end

    subgraph Backend["Backend - FastAPI + Python 3.11+"]
        API[REST API Layer]
        Events[Event Service]
        Market[Market Data Service]
        Macro[Macro Service]
        Cache[Redis Cache Layer]
        Scheduler[Background Scheduler]
    end

    subgraph Data["Data Layer"]
        PG[(PostgreSQL 15 + PostGIS)]
        BQ[BigQuery GDELT]
    end

    subgraph External["External APIs"]
        FH[Finnhub]
        AV[Alpha Vantage]
        FRED[FRED API]
        OSM[OpenStreetMap Tiles]
    end

    UI --> API
    RL --> API
    Cesium --> API
    API --> Events
    API --> Market
    API --> Macro
    Events --> BQ
    Events --> PG
    Market --> FH
    Market --> AV
    Macro --> FRED
    Market --> PG
    Macro --> PG
    API --> Cache
    Scheduler --> Events
    Scheduler --> Market
    Scheduler --> Macro
```

### 3.2 Technology Stack Justifications

| Layer | Technology | Justification | Alternative Considered |
|-------|-----------|---------------|----------------------|
| **Frontend Framework** | React 18 + TypeScript | Industry standard, strong type safety, excellent ecosystem | Vue 3 (rejected: smaller ecosystem) |
| **Map Engine (2D)** | Leaflet.js + React-Leaflet | Lightweight (42KB), free OSM tiles, mature React integration | Mapbox GL (rejected: cost) |
| **Map Engine (3D)** | CesiumJS | Industry standard for WGS84 globes, time-dynamic visualization | Three.js alone (rejected: less GIS support) |
| **State Management** | Zustand | Lightweight, TypeScript-friendly, simpler than Redux | Redux Toolkit (rejected: overkill for MVP) |
| **Backend Framework** | FastAPI (Python) | High-performance async, excellent BigQuery client, auto OpenAPI | Node.js/Express (rejected: Python better for data) |
| **Database** | PostgreSQL + PostGIS | Robust spatial indexing, Supabase free tier available | MongoDB (rejected: poor geospatial) |
| **Cache Layer** | Redis | Rate limit management, API response caching | In-memory (rejected: doesn't persist) |
| **Event Data** | GDELT via BigQuery Sandbox | Largest free event database, 1TB free monthly | NewsAPI (rejected: limited scope) |
| **Stock Quotes** | Finnhub | 60 calls/min free tier, real-time US market data | Polygon.io (rejected: cost for MVP) |
| **Historical Prices** | Alpha Vantage | 5 calls/min free tier, comprehensive OHLC | Yahoo Finance (rejected: unofficial API) |
| **Macro Data** | FRED API | Free, comprehensive economic indicators | Trading Economics (rejected: cost) |

### 3.3 Data Flow Architecture

#### Event Ingestion Flow
```
GDELT BigQuery → Event Service → PostgreSQL (cached) → Frontend API
                    ↓
            Background Scheduler (15-min refresh)
```

**Rationale:**
- BigQuery queries are expensive and slow for real-time UI
- Cache recent 7 days of events in PostgreSQL for fast retrieval
- Background job refreshes cache every 15 minutes
- Reduces BigQuery costs and improves response times (< 200ms vs 3-5s)

#### Market Data Flow
```
Finnhub/AV → Market Service → Redis Cache → Frontend API
                  ↓
         Circuit Breaker (failure handling)
```

**Rationale:**
- External APIs have strict rate limits
- Redis caches quotes for 1-5 minutes, historical data for 24 hours
- Circuit breaker pattern for API failures
- Graceful degradation to cached/stale data

### 3.4 Database Schema

```sql
-- Events table (cached from GDELT)
CREATE TABLE events (
    id BIGSERIAL PRIMARY KEY,
    global_event_id BIGINT UNIQUE NOT NULL,
    sql_date DATE NOT NULL,
    event_datetime TIMESTAMP WITH TIME ZONE,
    actor1_name VARCHAR(255),
    actor2_name VARCHAR(255),
    event_code VARCHAR(10),
    event_base_code VARCHAR(10),
    goldstein_scale DECIMAL(4,2),
    num_mentions INTEGER,
    avg_tone DECIMAL(6,4),
    actor1_geo_lat DECIMAL(10,6),
    actor1_geo_lon DECIMAL(10,6),
    actor1_geo_fullname VARCHAR(500),
    source_url TEXT,
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW(),
    geom GEOMETRY(Point, 4326)
);

CREATE INDEX idx_events_date ON events(sql_date DESC);
CREATE INDEX idx_events_geom ON events USING GIST(geom);
CREATE INDEX idx_events_goldstein ON events(goldstein_scale);
CREATE INDEX idx_events_actor1 ON events(actor1_name);

-- Stock quotes cache
CREATE TABLE stock_quotes (
    symbol VARCHAR(20) PRIMARY KEY,
    current_price DECIMAL(12,4),
    change DECIMAL(12,4),
    change_percent DECIMAL(6,2),
    last_updated TIMESTAMP DEFAULT NOW(),
    raw_data JSONB
);

CREATE INDEX idx_quotes_updated ON stock_quotes(last_updated);

-- Historical prices
CREATE TABLE stock_prices (
    id BIGSERIAL PRIMARY KEY,
    symbol VARCHAR(20) NOT NULL,
    date DATE NOT NULL,
    open DECIMAL(12,4),
    high DECIMAL(12,4),
    low DECIMAL(12,4),
    close DECIMAL(12,4),
    volume BIGINT,
    UNIQUE(symbol, date)
);

CREATE INDEX idx_prices_symbol_date ON stock_prices(symbol, date DESC);

-- Macro indicators
CREATE TABLE macro_indicators (
    series_id VARCHAR(50) PRIMARY KEY,
    title VARCHAR(255),
    last_value DECIMAL(15,6),
    prev_value DECIMAL(15,6),
    last_updated DATE,
    frequency VARCHAR(20),
    units VARCHAR(50),
    raw_data JSONB
);

-- Event-ticker mapping (manual curation)
CREATE TABLE event_ticker_mappings (
    id SERIAL PRIMARY KEY,
    actor_name VARCHAR(255),
    country_code VARCHAR(10),
    event_code VARCHAR(10),
    ticker VARCHAR(20) NOT NULL,
    mapping_type VARCHAR(50), -- 'actor', 'country', 'sector'
    priority INTEGER DEFAULT 0,
    created_at TIMESTAMP DEFAULT NOW()
);

CREATE INDEX idx_mappings_actor ON event_ticker_mappings(actor_name);
CREATE INDEX idx_mappings_country ON event_ticker_mappings(country_code);

-- API request log (for rate limiting monitoring)
CREATE TABLE api_request_log (
    id BIGSERIAL PRIMARY KEY,
    provider VARCHAR(50) NOT NULL,
    endpoint VARCHAR(255),
    request_time TIMESTAMP DEFAULT NOW(),
    response_status INTEGER,
    error_message TEXT
);

CREATE INDEX idx_api_log_provider_time ON api_request_log(provider, request_time);
```

### 3.5 API Specifications

#### Events API

```yaml
# GET /api/v1/events
# Query Parameters:
#   - start_date: ISO date (default: 24h ago)
#   - end_date: ISO date (default: now)
#   - region: enum [global, na, emea, apac, latam]
#   - min_goldstein: number (default: -10)
#   - max_goldstein: number (default: 10)
#   - bbox: string (lat1,lon1,lat2,lon2 - optional)
#   - limit: integer (default: 1000, max: 5000)

# Response: Event[]
{
  "events": [
    {
      "id": "123456789",
      "global_event_id": 123456789,
      "date": "2026-01-31",
      "datetime": "2026-01-31T14:30:00Z",
      "actor1": "United States",
      "actor2": "China",
      "event_code": "040",
      "event_description": "Consult",
      "goldstein_scale": -2.0,
      "num_mentions": 45,
      "avg_tone": -1.2345,
      "location": {
        "name": "Beijing, China",
        "lat": 39.9042,
        "lon": 116.4074
      },
      "source_url": "https://example.com/news/article"
    }
  ],
  "meta": {
    "total": 1247,
    "returned": 1000,
    "filters_applied": {
      "start_date": "2026-01-30",
      "region": "global"
    }
  }
}

# GET /api/v1/events/{event_id}
# Response: EventDetail
{
  "id": "123456789",
  "global_event_id": 123456789,
  "date": "2026-01-31",
  "datetime": "2026-01-31T14:30:00Z",
  "actor1": "United States",
  "actor2": "China",
  "event_code": "040",
  "event_base_code": "04",
  "event_description": "Consult",
  "goldstein_scale": -2.0,
  "num_mentions": 45,
  "avg_tone": -1.2345,
  "location": {
    "name": "Beijing, China",
    "lat": 39.9042,
    "lon": 116.4074
  },
  "source_url": "https://example.com/news/article",
  "related_tickers": [
    {
      "symbol": "FXI",
      "name": "iShares China Large-Cap ETF",
      "current_price": 25.43,
      "change": -0.32,
      "change_percent": -1.24,
      "sparkline": [25.75, 25.68, 25.60, 25.55, 25.43]
    }
  ]
}
```

#### Market Data API

```yaml
# GET /api/v1/market/quotes
# Query Parameters:
#   - symbols: comma-separated tickers (required)

# Response: Quote[]
{
  "quotes": [
    {
      "symbol": "AAPL",
      "current_price": 185.92,
      "change": 2.15,
      "change_percent": 1.17,
      "last_updated": "2026-01-31T14:30:00Z",
      "cached": false
    }
  ]
}

# GET /api/v1/market/history/{symbol}
# Query Parameters:
#   - days: integer (default: 5, max: 30)
#   - interval: enum [daily, weekly] (default: daily)

# Response: PriceHistory
{
  "symbol": "AAPL",
  "interval": "daily",
  "data": [
    {
      "date": "2026-01-31",
      "open": 183.77,
      "high": 186.50,
      "low": 183.20,
      "close": 185.92,
      "volume": 54200000
    }
  ]
}
```

#### Macro API

```yaml
# GET /api/v1/macro/indicators
# Response: MacroIndicator[]
{
  "indicators": [
    {
      "series_id": "VIXCLS",
      "title": "CBOE Volatility Index",
      "last_value": 18.45,
      "prev_value": 19.20,
      "change": -0.75,
      "change_percent": -3.91,
      "last_updated": "2026-01-30",
      "frequency": "daily",
      "units": "index",
      "sparkline": [19.20, 19.50, 19.10, 18.80, 18.45]
    }
  ]
}

# GET /api/v1/macro/indicators/{series_id}
# Response: MacroIndicator (detailed)
```

### 3.6 Rate Limiting & Caching Strategy

| API | Free Tier Limit | Cache Strategy | Implementation |
|-----|----------------|----------------|----------------|
| BigQuery | 1TB/month | Cache 7 days events locally, refresh every 15 min | PostgreSQL + background job |
| Finnhub | 60 calls/min | Cache quotes 1 min, pre-fetch popular tickers | Redis with 60s TTL |
| Alpha Vantage | 5 calls/min | Cache daily, fetch once per day per ticker | PostgreSQL + daily scheduler |
| FRED | 120 calls/day | Cache indicators 24 hours | PostgreSQL + daily scheduler |
| OpenStreetMap | Fair use | Cache tiles in browser | Leaflet default caching |

---

## 4. Risk Assessment & Mitigation

### 4.1 Technical Risks

| Risk | Likelihood | Impact | Mitigation Strategy | Owner |
|------|------------|--------|---------------------|-------|
| **BigQuery rate limits exceeded** | Medium | High | - Implement aggressive caching (15-min refresh)<br>- Batch queries to minimize scans<br>- Monitor usage weekly with alerts<br>- Fallback to cached data if limit reached | Backend Dev |
| **External API downtime** | High | Medium | - Circuit breaker pattern implementation<br>- Graceful degradation to cached data<br>- "Data temporarily unavailable" messaging<br>- Retry with exponential backoff | Backend Dev |
| **GDELT data quality issues** | Medium | Medium | - Data validation layer (schema validation)<br>- Manual spot-checking procedures<br>- Source URL verification<br>- Filter events with null coordinates | Backend Dev |
| **3D map performance issues** | Medium | Medium | - Progressive enhancement approach<br>- WebGL capability detection<br>- Automatic 2D fallback<br>- Optimize marker count in 3D view | Frontend Dev |
| **Rate limit exhaustion (Finnhub/AV)** | Medium | High | - Request throttling middleware<br>- Priority queue for active views<br>- Pre-fetch optimization for popular tickers<br>- Usage monitoring dashboard | Backend Dev |

### 4.2 Project Risks

| Risk | Likelihood | Impact | Mitigation Strategy | Owner |
|------|------------|--------|---------------------|-------|
| **Scope creep** | High | High | - Strict MVP scope documentation<br>- P2/P3 features in separate backlog<br>- Change request process<br>- Weekly scope review meetings | Tech Lead |
| **Integration complexity** | Medium | Medium | - Early API prototyping<br>- Mock services for parallel development<br>- Contract-first API design<br>- Integration testing from Sprint 1 | Backend Dev |
| **Team availability** | Low | High | - Async-friendly documentation<br>- Modular architecture allowing solo work<br>- Knowledge sharing sessions<br>- Bus factor documentation | Tech Lead |
| **Technical debt accumulation** | Medium | Medium | - Code review requirements<br>- Linting/static analysis (ESLint, Black, mypy)<br>- Tech debt tracking in backlog<br>- Refactoring sprints post-MVP | Tech Lead |

### 4.3 External Risks

| Risk | Likelihood | Impact | Mitigation Strategy | Owner |
|------|------------|--------|---------------------|-------|
| **GDELT data availability changes** | Low | High | - Monitor GDELT announcements<br>- Backup data source research (NewsAPI, EventRegistry)<br>- Data export procedures for migration | Tech Lead |
| **API pricing changes** | Medium | Medium | - Abstract provider interfaces<br>- Budget monitoring alerts<br>- Alternative provider evaluation<br>- Graceful degradation design | Tech Lead |
| **OpenStreetMap tile limits** | Low | Medium | - Self-hosted tile server option<br>- Mapbox free tier fallback<br>- Caching strategy optimization | Frontend Dev |

---

## 5. Resource Requirements

### 5.1 Development Resources

| Role | Allocation | Responsibilities | Skills Required |
|------|------------|------------------|-----------------|
| **Frontend Developer** | 1 FTE | React app, Leaflet/Cesium integration, UI components, state management | React, TypeScript, Leaflet, CSS/Tailwind |
| **Backend Developer** | 1 FTE | FastAPI, BigQuery integration, external APIs, database design, caching | Python, FastAPI, PostgreSQL, Redis, BigQuery |
| **Tech Lead/Architect** | 0.25 FTE | Architecture decisions, code reviews, technical planning, risk management | System design, both stacks |

### 5.2 Infrastructure Resources (Zero-Cost Tier)

| Component | Provider | Tier | Specifications | Cost |
|-----------|----------|------|----------------|------|
| Database | Supabase | Free Tier | 500MB storage, 2GB bandwidth | $0 |
| Compute | Railway/Render | Free Tier | 512MB RAM, shared CPU | $0 |
| BigQuery | Google Cloud | Sandbox | 1TB query processing/month | $0 |
| Maps | OpenStreetMap | Free | Unlimited via Leaflet | $0 |
| Stock Data | Finnhub | Free | 60 calls/minute | $0 |
| Historical Data | Alpha Vantage | Free | 5 calls/minute | $0 |
| Macro Data | FRED | Free | 120 calls/day | $0 |
| **Total Monthly** | | | | **$0** |

### 5.3 Development Tools

| Tool | Purpose | Cost | Setup Required |
|------|---------|------|----------------|
| GitHub | Version control | Free | Repository setup, branch protection |
| VS Code | IDE | Free | Extensions: Python, ESLint, Prettier |
| Postman/Insomnia | API testing | Free | Collection sharing |
| pgAdmin/DBeaver | Database management | Free | Connection to Supabase |
| Sentry | Error tracking | Free tier | Integration with frontend/backend |
| Vercel | Frontend hosting (optional) | Free tier | CI/CD for frontend |

### 5.4 Optional Paid Upgrades (Post-MVP)

| Component | Upgrade | Cost | When to Upgrade |
|-----------|---------|------|-----------------|
| Database | Supabase Pro | $25/month | > 500MB data or > 2GB bandwidth |
| Compute | Railway Pro | $5-20/month | Need dedicated CPU/memory |
| Stock Data | Polygon.io Business | $200+/month | Production launch, redistribution |
| Maps | Mapbox GL JS | $0-50/month | Need custom styling, > 50k loads |
| Monitoring | Datadog/New Relic | $15+/month | Need advanced APM |

---

## 6. Timeline & Milestones

### 6.1 Sprint Schedule (2-Week Sprints)

| Sprint | Dates | Focus | Key Deliverables | Success Criteria |
|--------|-------|-------|------------------|------------------|
| **Sprint 0** | Week 1-2 | Setup & Architecture | Repo setup, CI/CD, DB schema, API contracts | All devs can run locally |
| **Sprint 1** | Week 3-4 | Data Foundation | BigQuery connection, Event ingestion, Basic API | /events returns real data |
| **Sprint 2** | Week 5-6 | Core Map | 2D map, Markers, Time filters | 500+ events on map |
| **Sprint 3** | Week 7-8 | Event Details | Detail panel, Clustering, Region filters | Click-to-view works |
| **Sprint 4** | Week 9-10 | Market Data | Finnhub integration, Quote display | Stock prices display |
| **Sprint 5** | Week 11-12 | Correlation | Ticker mapping, Alpha Vantage, Sparklines | Related tickers show |
| **Sprint 6** | Week 13-14 | Macro Context | FRED integration, Macro panel | Macro indicators visible |
| **Sprint 7** | Week 15-16 | 3D View | CesiumJS globe, 3D markers | 3D toggle works |
| **Sprint 8** | Week 17-18 | Polish | Search, Legend, Documentation, Bug fixes | MVP complete |

### 6.2 Key Milestones

| Milestone | Target Date | Definition of Done | Validation Method |
|-----------|-------------|-------------------|-------------------|
| **M1: Data Backbone** | Week 4 | - BigQuery → PostgreSQL pipeline working<br>- Events API functional<br>- Background refresh job running | - API returns 1000+ events<br>- Response time < 200ms<br>- Data freshness < 15 min |
| **M2: Working Map** | Week 6 | - 2D map displays 500+ events<br>- Time filtering works<br>- Basic interactivity functional | - Map loads < 3 seconds<br>- Filters update < 500ms<br>- No console errors |
| **M3: Event Details** | Week 8 | - Click-to-view details<br>- Source URLs accessible<br>- Clustering works | - Panel loads < 1 second<br>- All event fields display<br>- Links open correctly |
| **M4: Market Context** | Week 12 | - Related tickers display with quotes<br>- Sparklines working<br>- Rate limits respected | - Quotes display<br>- No API rate limit errors<br>- Cached data fallback works |
| **M5: MVP Complete** | Week 18 | - All P0/P1 features complete<br>- 3D view functional<br>- Documentation complete<br>- 30-day stability test | - All acceptance criteria met<br>- < 1% error rate<br>- User validation complete |

### 6.3 Gantt Chart Overview

```
Week:  1  2  3  4  5  6  7  8  9  10 11 12 13 14 15 16 17 18
       |--Sprint 0--|--Sprint 1--|--Sprint 2--|--Sprint 3--|
       
Setup  [====]
Data        [========]
Map              [========]
Details                  [========]
Market                         [========]
Macro                                [========]
3D                                         [========]
Polish                                             [========]

M1: Data [===]
M2: Map       [===]
M3: Details         [===]
M4: Market                [===]
M5: MVP                         [=============]
```

### 6.4 Dependency Graph

```mermaid
dependencies
    title MVP Feature Dependencies
    
    section Infrastructure
        Project Setup --> Database Schema
        Project Setup --> API Contracts
        
    section Data Layer
        Database Schema --> BigQuery Connection
        API Contracts --> Event Ingestion
        BigQuery Connection --> Event Ingestion
        Event Ingestion --> Events API
        
    section Frontend Core
        Project Setup --> Basic 2D Map
        Events API --> Event Markers
        Basic 2D Map --> Event Markers
        Event Markers --> Time Filters
        Event Markers --> Event Clustering
        Event Markers --> Event Detail Panel
        
    section Market Data
        Project Setup --> Finnhub Integration
        Finnhub Integration --> Stock Quote Display
        Event Detail Panel --> Stock Quote Display
        Project Setup --> Alpha Vantage Integration
        Alpha Vantage Integration --> Price Sparklines
        Stock Quote Display --> Price Sparklines
        Stock Quote Display --> Event-Ticker Mapping
        
    section Macro
        Project Setup --> FRED Integration
        FRED Integration --> Macro Panel
        
    section 3D
        Basic 2D Map --> 3D Globe View
        Event Markers --> 3D Markers
```

---

## 7. UI/UX Component Hierarchy

### 7.1 Application Layout

```
┌─────────────────────────────────────────────────────────────┐
│  Header Bar (Logo, Time Filter, Region Filter, User Menu)   │
├─────────────────────────────────────────────────────────────┤
│                                                             │
│  ┌─────────────┐  ┌──────────────────────────────────────┐  │
│  │             │  │                                      │  │
│  │   Macro     │  │                                      │  │
│  │   Panel     │  │           MAP VIEWPORT               │  │
│  │  (collapsible)│  │      (Leaflet/Cesium)               │  │
│  │             │  │                                      │  │
│  │  • VIX      │  │    • Event Markers                   │  │
│  │  • GDP      │  │    • Clusters                        │  │
│  │  • Unemployment│  │    • Zoom Controls                 │  │
│  │             │  │                                      │  │
│  └─────────────┘  └──────────────────────────────────────┘  │
│                                                             │
│  ┌────────────────────────────────────────────────────────┐ │
│  │              Event Detail Drawer (slide-over)          │ │
│  │  ┌──────────────┐  ┌────────────────────────────────┐  │ │
│  │  │ Event Info   │  │ Market Context                 │  │ │
│  │  │ • Actors     │  │ • Related Tickers              │  │ │
│  │  │ • Goldstein  │  │ • Price Sparklines             │  │ │
│  │  │ • Mentions   │  │ • Change %                     │  │ │
│  │  │ • Source URL │  │                                │  │ │
│  │  └──────────────┘  └────────────────────────────────┘  │ │
│  └────────────────────────────────────────────────────────┘ │
│                                                             │
│  ┌─────────────┐                                            │
│  │   Legend    │  (toggleable)                              │
│  │  ━━━━━━━━   │                                            │
│  └─────────────┘                                            │
└─────────────────────────────────────────────────────────────┘
```

### 7.2 Component Tree

```
App
├── Layout
│   ├── Header
│   │   ├── Logo
│   │   ├── TimeFilter (24h/3d/7d)
│   │   ├── RegionFilter (Global/NA/EMEA/APAC/LATAM)
│   │   └── ViewToggle (2D/3D)
│   ├── MainContent
│   │   ├── MacroPanel (collapsible sidebar)
│   │   │   ├── IndicatorCard (VIX, GDP, etc.)
│   │   │   │   ├── CurrentValue
│   │   │   │   ├── TrendArrow
│   │   │   │   └── MiniSparkline
│   │   │   └── RefreshButton
│   │   ├── MapContainer
│   │   │   ├── LeafletMap (2D)
│   │   │   │   ├── TileLayer (OSM)
│   │   │   │   ├── MarkerClusterGroup
│   │   │   │   │   └── EventMarker
│   │   │   │   │       ├── MarkerIcon (color/size encoded)
│   │   │   │   │       └── Popup (on hover)
│   │   │   │   └── ZoomControl
│   │   │   └── CesiumViewer (3D)
│   │   │       ├── Globe
│   │   │       ├── EntityCollection
│   │   │       │   └── EventEntity (3D marker)
│   │   │       └── CameraControls
│   │   └── EventDetailDrawer (slide-over)
│   │       ├── EventHeader
│   │       │   ├── DateTime
│   │       │   ├── SeverityBadge
│   │       │   └── CloseButton
│   │       ├── EventInfo
│   │       │   ├── ActorsDisplay
│   │       │   ├── EventType
│   │       │   ├── GoldsteinScale
│   │       │   ├── ToneIndicator
│   │       │   ├── MentionsCount
│   │       │   └── LocationDisplay
│   │       ├── SourceSection
│   │       │   └── SourceLink
│   │       └── MarketContext
│   │           ├── TickerList
│   │           │   └── TickerCard
│   │           │       ├── Symbol
│   │           │       ├── Price
│   │           │       ├── ChangeIndicator
│   │           │       └── SparklineChart
│   │           └── LastUpdated
│   └── LegendOverlay (toggleable)
│       ├── ColorScale (Goldstein)
│       └── SizeScale (Mentions)
└── ErrorBoundary
    ├── ErrorDisplay
    └── RetryButton
```

### 7.3 State Management

```typescript
// Zustand Store Structure
interface AppState {
  // UI State
  viewMode: '2d' | '3d';
  selectedEventId: string | null;
  isDetailDrawerOpen: boolean;
  isMacroPanelOpen: boolean;
  
  // Filter State
  timeFilter: '24h' | '3d' | '7d';
  regionFilter: 'global' | 'na' | 'emea' | 'apac' | 'latam';
  
  // Data State
  events: Event[];
  eventsLoading: boolean;
  eventsError: Error | null;
  
  // Market Data
  quotes: Record<string, Quote>;
  priceHistory: Record<string, PricePoint[]>;
  
  // Macro Data
  macroIndicators: MacroIndicator[];
  
  // Actions
  setTimeFilter: (filter: TimeFilter) => void;
  setRegionFilter: (filter: RegionFilter) => void;
  selectEvent: (eventId: string) => void;
  fetchEvents: () => Promise<void>;
  fetchQuotes: (symbols: string[]) => Promise<void>;
}
```

---

## 8. Testing Strategy

### 8.1 Testing Pyramid

```
                    ┌─────────┐
                    │   E2E   │  (5% - Critical paths)
                    │  Tests  │  Cypress/Playwright
                    ├─────────┤
                   ┌┤Integration├┐  (15% - API, Services)
                  ┌┘│   Tests   │└┐  Jest + Supertest
                 ┌┘ ├───────────┤ └┐
                ┌┘  │    Unit    │  └┐  (80% - Functions, Components)
               ┌┘   │   Tests    │   └┐  Jest + React Testing Library
               │    └────────────┘    │
               └──────────────────────┘
```

### 8.2 Unit Testing

| Component Type | Framework | Coverage Target | Examples |
|----------------|-----------|-----------------|----------|
| Frontend Components | Jest + React Testing Library | 80% | EventMarker, DetailPanel, FilterControls |
| Frontend Hooks | Jest | 80% | useEvents, useQuotes, useFilters |
| Backend Services | pytest | 80% | EventService, MarketService |
| Backend API | pytest + TestClient | 80% | /events, /market, /macro endpoints |
| Utilities | Jest/pytest | 90% | Data transformers, formatters |

**Unit Test Examples:**
```typescript
// Frontend: EventMarker.test.tsx
describe('EventMarker', () => {
  it('renders with correct color based on Goldstein scale', () => {
    const severeEvent = { goldstein_scale: -8, num_mentions: 100 };
    render(<EventMarker event={severeEvent} />);
    expect(screen.getByTestId('marker')).toHaveStyle('background-color: red');
  });
  
  it('calls onClick when clicked', () => {
    const onClick = jest.fn();
    render(<EventMarker event={mockEvent} onClick={onClick} />);
    fireEvent.click(screen.getByTestId('marker'));
    expect(onClick).toHaveBeenCalledWith(mockEvent.id);
  });
});

// Backend: test_events_service.py
def test_fetch_events_by_date_range():
    events = event_service.fetch_events(
        start_date='2026-01-01',
        end_date='2026-01-31'
    )
    assert len(events) > 0
    assert all('2026-01-01' <= e.sql_date <= '2026-01-31' for e in events)
```

### 8.3 Integration Testing

| Integration | Scope | Approach | Tools |
|-------------|-------|----------|-------|
| API Integration | Backend + Database | Test endpoints with real database | pytest, TestClient, test database |
| External API | Backend + Finnhub/AV/FRED | Mock external APIs, test integration | responses, pytest-mock |
| Frontend-Backend | Full stack | Test critical user flows | MSW (Mock Service Worker) |
| Database Migrations | Schema changes | Test migration up/down | Alembic tests |

**Integration Test Examples:**
```python
# Test BigQuery to PostgreSQL pipeline
def test_event_ingestion_pipeline():
    # Given: BigQuery has events
    # When: Ingestion job runs
    event_service.ingest_recent_events()
    
    # Then: Events exist in PostgreSQL
    events = db.query(Event).all()
    assert len(events) > 0
    assert all(e.geom is not None for e in events)  # PostGIS populated
```

### 8.4 End-to-End Testing

| Flow | Test Scenario | Priority |
|------|---------------|----------|
| Event Discovery | User opens app, sees events on map, filters by time | P0 |
| Event Detail | User clicks marker, views details, clicks source URL | P0 |
| Market Context | User views event, sees related tickers with prices | P1 |
| 3D View | User toggles to 3D, navigates globe, returns to 2D | P2 |
| Error Handling | API fails, user sees appropriate error message | P1 |

**E2E Test Example:**
```typescript
// Cypress test
describe('Event Discovery Flow', () => {
  it('displays events and allows filtering', () => {
    cy.visit('/');
    cy.get('[data-testid="map"]').should('be.visible');
    cy.get('[data-testid="event-marker"]').should('have.length.at.least', 10);
    
    cy.get('[data-testid="time-filter-7d"]').click();
    cy.get('[data-testid="event-marker"]').should('have.length.at.least', 50);
    
    cy.get('[data-testid="event-marker"]').first().click();
    cy.get('[data-testid="detail-panel"]').should('be.visible');
  });
});
```

### 8.5 Performance Testing

| Metric | Test | Target | Tool |
|--------|------|--------|------|
| Map Load | Time to interactive | < 3s | Lighthouse |
| API Response | /events endpoint | < 200ms | k6/Artillery |
| Filter Update | UI response | < 500ms | React Profiler |
| 3D Rendering | Frame rate | > 30fps | Chrome DevTools |

### 8.6 User Acceptance Testing

| Phase | Participants | Focus | Success Criteria |
|-------|--------------|-------|------------------|
| Alpha | 2-5 internal users | Core functionality | Can complete all use cases |
| Beta | 5-10 external analysts | Real-world usage | 80% satisfaction score |
| Pre-launch | 10-20 target users | Complete workflows | All P0 features validated |

---

## 9. Deployment & Infrastructure

### 9.1 Environment Strategy

| Environment | Purpose | Data | Updates |
|-------------|---------|------|---------|
| Local | Development | Mock + local DB | On save |
| Development | Integration testing | Staging DB | On PR merge |
| Staging | Pre-production validation | Production-like | On release candidate |
| Production | Live application | Production | Manual promotion |

### 9.2 Deployment Pipeline

```mermaid
flowchart LR
    subgraph Development
        A[Developer] --> B[Local Testing]
        B --> C[Git Push]
    end
    
    subgraph CI/CD
        C --> D[GitHub Actions]
        D --> E[Lint & Test]
        E --> F[Build Images]
        F --> G[Deploy to Dev]
    end
    
    subgraph Staging
        G --> H[Integration Tests]
        H --> I[Manual QA]
        I --> J[Deploy to Staging]
    end
    
    subgraph Production
        J --> K[Approval Gate]
        K --> L[Deploy to Prod]
        L --> M[Smoke Tests]
        M --> N[Monitoring]
    end
```

### 9.3 Infrastructure as Code

```yaml
# docker-compose.yml for local development
version: '3.8'
services:
  frontend:
    build: ./frontend
    ports:
      - "3000:3000"
    environment:
      - REACT_APP_API_URL=http://localhost:8000
    volumes:
      - ./frontend:/app
      
  backend:
    build: ./backend
    ports:
      - "8000:8000"
    environment:
      - DATABASE_URL=postgresql://user:pass@db:5432/solaris
      - REDIS_URL=redis://redis:6379
      - BIGQUERY_PROJECT_ID=${BIGQUERY_PROJECT_ID}
    volumes:
      - ./backend:/app
      
  db:
    image: postgis/postgis:15-3.3
    environment:
      - POSTGRES_USER=user
      - POSTGRES_PASSWORD=pass
      - POSTGRES_DB=solaris
    volumes:
      - postgres_data:/var/lib/postgresql/data
      
  redis:
    image: redis:7-alpine
    
volumes:
  postgres_data:
```

### 9.4 Production Deployment (Railway/Render)

```yaml
# railway.yml
services:
  frontend:
    build:
      context: ./frontend
      dockerfile: Dockerfile.prod
    port: 3000
    
  backend:
    build:
      context: ./backend
      dockerfile: Dockerfile.prod
    port: 8000
    environment:
      - DATABASE_URL=${{Postgres.DATABASE_URL}}
      - REDIS_URL=${{Redis.REDIS_URL}}
    healthcheck:
      path: /api/health
      interval: 30s
```

### 9.5 Monitoring & Alerting

| Component | Tool | Metrics | Alerts |
|-----------|------|---------|--------|
| Application | Sentry | Errors, exceptions | Error rate > 1% |
| Performance | Railway/Render | Response time, CPU, memory | Response time > 500ms |
| Database | Supabase Dashboard | Query performance, storage | Storage > 80% |
| External APIs | Custom dashboard | Rate limit usage, errors | Rate limit > 80% |
| Uptime | UptimeRobot | Availability | Downtime > 1 min |

### 9.6 Backup & Recovery

| Data | Backup Strategy | Frequency | Retention |
|------|-----------------|-----------|-----------|
| PostgreSQL | Automated Supabase backups | Daily | 7 days |
| Event Cache | BigQuery is source of truth | N/A | Regenerable |
| Configuration | Git repository | Continuous | Forever |
| API Keys | Environment variables | Manual | N/A |

---

## 10. Post-MVP Iteration Path

### 10.1 Phase 2: Context Layer & Stock Integration (Months 4-6)

| Feature | Description | Value | Effort |
|---------|-------------|-------|--------|
| Hierarchical Agent System | "Group Head" layer with continental hives | Scalable intelligence | L |
| Entity Linking | Diffbot integration for actor-to-ticker mapping | Accurate correlations | M |
| FinBERT Sentiment | News tone scoring for GPR index | Quantified sentiment | M |
| Real-time Alerts | High-intensity event notifications | Proactive intelligence | M |
| User Accounts | Basic auth and preferences | Personalization | M |

### 10.2 Phase 3: Intelligence Layer & Scaling (Months 7-12)

| Feature | Description | Value | Effort |
|---------|-------------|-------|--------|
| Polygon.io Integration | Production-grade market data | Legal redistribution | M |
| 4D Visualization | CesiumJS time-dynamic analysis | Temporal patterns | L |
| Agentic Economy | Automated trade signal generation | Actionable insights | XL |
| Mobile App | iOS/Android companion | Accessibility | L |
| API Access | Public REST API for developers | Platform expansion | M |

### 10.3 Monetization Roadmap

| Tier | Features | Price Target | Timing |
|------|----------|--------------|--------|
| **Free** | Basic map, 24h events, 5 tickers, 2D only | $0 | MVP |
| **Pro** | 30-day history, unlimited tickers, alerts, 3D view | $29/month | Month 6 |
| **Enterprise** | Real-time feeds, API access, custom integrations, support | $500+/month | Month 12 |

### 10.4 Technical Debt & Refactoring

| Item | Description | Priority | Sprint |
|------|-------------|----------|--------|
| Test Coverage | Increase to 90% | High | Post-MVP |
| Performance | Implement virtual scrolling for large datasets | Medium | Month 4 |
| Security | Add authentication and authorization | High | Month 4 |
| Documentation | API documentation with Swagger/OpenAPI | Medium | Month 3 |
| Monitoring | Advanced APM with distributed tracing | Low | Month 6 |

---

## 11. Assumptions & Validations

### 11.1 Key Assumptions

| ID | Assumption | Impact if Wrong | Validation Method | By When |
|----|-----------|-----------------|-------------------|---------|
| A1 | GDELT data quality is sufficient for MVP | Poor user experience | Spot-check 100 events | Sprint 1 |
| A2 | Free-tier APIs support MVP usage | Rate limit breaches | Load testing | Sprint 2 |
| A3 | Leaflet + OSM meets performance needs | Poor map experience | Performance testing | Sprint 2 |
| A4 | Simple ticker mapping provides value | Users don't find correlations useful | User testing | Sprint 5 |
| A5 | 2-person team can deliver in 18 weeks | Missed deadlines | Velocity tracking | Weekly |
| A6 | Target users prefer map-first interface | Low adoption | User interviews | Month 2 |

### 11.2 Validation Plan

| Week | Validation Activity | Success Criteria |
|------|---------------------|------------------|
| 2 | GDELT data review | > 90% events have valid coordinates |
| 4 | API load testing | No rate limit breaches at expected load |
| 6 | Map performance test | < 3s load time with 1000 markers |
| 8 | Internal demo | Team can complete all use cases |
| 10 | User interview #1 | 3/5 users find ticker mapping useful |
| 12 | Alpha testing | 80% task completion rate |
| 16 | Beta testing | 70% satisfaction score |
| 18 | MVP validation | All success criteria met |

---

## 12. Appendix

### 12.1 GDELT Event Codes Reference

| Code | Description | Goldstein Range | Example |
|------|-------------|-----------------|---------|
| 01 | MAKE PUBLIC STATEMENT | -2 to +3 | Press release, speech |
| 02 | YIELD | -5 to +5 | Surrender, concede |
| 03 | DISAPPROVE | -2 to -1 | Criticize, complain |
| 04 | REJECT | -5 to -2 | Refuse, reject proposal |
| 05 | THREATEN | -5 to -3 | Threaten force, sanctions |
| 06 | PROTEST | -4 to -2 | Demonstrate, rally |
| 07 | COERCE | -6 to -4 | Arrest, detain, sanctions |
| 08 | ASSAULT | -8 to -6 | Attack, clash |
| 09 | FIGHT | -10 to -8 | Battle, war |
| 10 | USE UNCONVENTIONAL MASS VIOLENCE | -10 | Chemical, biological, nuclear |

### 12.2 Ticker Mapping Initial Set

```json
{
  "country_mappings": {
    "US": ["SPY", "QQQ", "DIA", "IWM"],
    "CN": ["FXI", "MCHI", "KWEB", "ASHR"],
    "RU": ["RSX", "ERUS"],
    "EU": ["VGK", "EZU", "IEV"],
    "JP": ["EWJ", "HEWJ"],
    "IN": ["INDA", "MINDX"],
    "BR": ["EWZ", "BRZU"]
  },
  "sector_mappings": {
    "conflict": ["LMT", "NOC", "RTX", "GD"],
    "energy_crisis": ["XLE", "USO", "UNG", "OXY"],
    "trade_war": ["SOXX", "SMH", "TSM", "NVDA"],
    "health_emergency": ["XBI", "PFE", "JNJ", "MRNA"]
  },
  "actor_mappings": {
    "Apple Inc": ["AAPL"],
    "Microsoft": ["MSFT"],
    "Tesla": ["TSLA"],
    "Amazon": ["AMZN"],
    "Google": ["GOOGL"]
  }
}
```

### 12.3 FRED Series for MVP

| Series ID | Title | Frequency | Description |
|-----------|-------|-----------|-------------|
| GDPC1 | Real Gross Domestic Product | Quarterly | Inflation-adjusted GDP |
| UNRATE | Unemployment Rate | Monthly | US unemployment % |
| VIXCLS | CBOE Volatility Index | Daily | Market volatility/fear gauge |
| DGS10 | 10-Year Treasury Rate | Daily | 10-year Treasury yield |
| CPIAUCSL | Consumer Price Index | Monthly | Inflation measure |

### 12.4 API Keys & Environment Variables

```bash
# Required Environment Variables

# BigQuery
BIGQUERY_PROJECT_ID=your-project-id
BIGQUERY_SERVICE_ACCOUNT_KEY=path/to/service-account.json

# External APIs
FINNHUB_API_KEY=your-finnhub-key
ALPHA_VANTAGE_API_KEY=your-av-key
FRED_API_KEY=your-fred-key

# Database
DATABASE_URL=postgresql://user:pass@host:5432/dbname
REDIS_URL=redis://host:6379

# Application
ENVIRONMENT=development|staging|production
LOG_LEVEL=debug|info|warning|error
```

---

## 13. Document Control

| Version | Date | Author | Changes |
|---------|------|--------|---------|
| 1.0 | 2026-01-31 | Architect | Initial MVP specification |
| 2.0 | 2026-01-31 | Architect | Comprehensive detailed plan with risk mitigation, resource estimates, testing strategy, deployment requirements |

---

## 14. Next Steps

### Immediate Actions (This Week)

1. **Review and Approve Plan**
   - [ ] Technical lead review
   - [ ] Stakeholder approval
   - [ ] Resource confirmation

2. **Setup Development Environment**
   - [ ] Create GitHub repositories
   - [ ] Setup Supabase project
   - [ ] Configure BigQuery access
   - [ ] Setup Railway/Render accounts
   - [ ] Configure CI/CD pipelines

3. **Begin Sprint 0**
   - [ ] Project scaffolding
   - [ ] Database schema creation
   - [ ] API contract definition
   - [ ] Development environment documentation

### Success Metrics for Next Review

- [ ] All developers can run project locally within 30 minutes
- [ ] Database schema deployed to Supabase
- [ ] BigQuery connection tested and working
- [ ] CI/CD pipeline passing
- [ ] Sprint 0 stories completed

---

**End of Document**

*This plan is a living document. Update as requirements change, assumptions are validated, or new information becomes available.*
