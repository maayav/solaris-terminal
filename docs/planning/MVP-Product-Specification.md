# Solaris Terminal MVP - Product Specification Document

**Version:** 1.0  
**Date:** January 31, 2026  
**Status:** Draft - Ready for Development Handoff  
**Team Size:** 2 developers (1 Frontend, 1 Backend)  
**Deployment Target:** Local-first, cloud-ready architecture  

---

## 1. Executive Summary

### 1.1 Core Project Concept

Solaris Terminal is a **proactive event intelligence surface** that fuses global news (GDELT), geospatial context, and market data into a unified map-first interface. It represents a departure from traditional information silos by integrating real-time news aggregation, geospatial visualization, and stock-news correlation into a single decision-support platform.

### 1.2 Target Problem

Financial analysts, geopolitical researchers, and decision-makers currently face:
- **Information Fragmentation**: Critical event data scattered across Bloomberg Terminal, news feeds, and research platforms
- **Reactive Analysis**: Most tools require manual querying rather than proactive surfacing of high-impact events
- **High Cost Barriers**: Professional terminals ($20k+/year) exclude individual analysts and small firms
- **Lack of Context**: News events lack immediate geographic and market correlation

### 1.3 Proposed Solution

A zero-cost foundation MVP delivering:
- **2D/3D Geospatial Event Visualization**: Global events plotted on interactive maps (Leaflet/Cesium)
- **GDELT-Powered Event Intelligence**: Real-time high-impact geopolitical events with severity scoring
- **Market Context Integration**: Related stock tickers with price action alongside events
- **Macro Backdrop**: Key economic indicators as interpretive context

### 1.4 MVP Scope Definition

**In Scope:**
- GDELT event ingestion via BigQuery Sandbox
- 2D map with Leaflet.js + OpenStreetMap
- 3D globe view with CesiumJS (stretch)
- Event filtering (time, region, severity)
- Basic stock correlation via Finnhub/Alpha Vantage
- FRED macro indicators
- Single-tenant deployment (no auth)

**Out of Scope:**
- Multi-agent "hive" orchestration
- Real-time alerting system
- User management/RBAC
- Trade execution capabilities
- Advanced entity linking (Diffbot)
- Mobile-responsive design (desktop-first)

---

## 2. User Stories & Acceptance Criteria

### 2.1 Epic: Event Discovery & Visualization

#### US-001: View Global Events on Map
**As an** analyst, **I want to** see recent high-impact geopolitical events plotted on a world map, **so that** I can visually identify global hotspots at a glance.

**Acceptance Criteria:**
- [ ] Map displays events from last 24-72 hours by default
- [ ] Events are represented as interactive markers
- [ ] Markers are color-coded by Goldstein severity scale:
  - Red: Goldstein < -5 (Severe negative)
  - Orange: Goldstein -5 to 0 (Moderate negative)
  - Yellow: Goldstein 0 to +5 (Neutral/Positive)
  - Green: Goldstein > +5 (Positive)
- [ ] Marker size correlates to NumMentions (visibility/importance)
- [ ] Map supports pan and zoom with smooth performance (< 100ms response)
- [ ] Minimum 500 events load within 3 seconds

**Priority:** P0 | **Effort:** M

---

#### US-002: Filter Events by Time Range
**As an** analyst, **I want to** filter events by time period, **so that** I can focus on recent developments or historical patterns.

**Acceptance Criteria:**
- [ ] Time filter options: Last 24h, 3 days, 7 days
- [ ] Filter updates map markers without full page reload
- [ ] Selected filter persists during session
- [ ] Event count displayed for selected time range
- [ ] Default selection: Last 24 hours

**Priority:** P0 | **Effort:** S

---

#### US-003: Filter Events by Geographic Region
**As an** analyst, **I want to** filter events by geographic region, **so that** I can focus on specific areas of interest.

**Acceptance Criteria:**
- [ ] Region presets available: Global, North America, EMEA, APAC, LATAM
- [ ] Map viewport automatically adjusts to selected region
- [ ] Manual bounding box selection via map viewport (stretch)
- [ ] Region filter combines with time filter (AND logic)

**Priority:** P1 | **Effort:** S

---

#### US-004: Event Clustering for Dense Regions
**As an** analyst, **I want to** see clustered markers in dense event areas, **so that** the map remains readable when many events occur in close proximity.

**Acceptance Criteria:**
- [ ] Markers cluster when zoomed out or in dense areas
- [ ] Cluster displays event count
- [ ] Clicking cluster zooms to reveal individual markers
- [ ] Cluster color indicates dominant severity within cluster
- [ ] Performance: Map remains responsive with 1000+ events

**Priority:** P1 | **Effort:** M

---

### 2.2 Epic: Event Detail Analysis

#### US-005: View Event Details
**As an** analyst, **I want to** click on any event marker to see detailed information, **so that** I can understand the context and significance of the event.

**Acceptance Criteria:**
- [ ] Clicking marker opens detail panel (drawer or modal)
- [ ] Panel displays:
  - Event date/time
  - Actor 1 and Actor 2 names
  - Event type (CAMEO code + human-readable label)
  - Goldstein scale value
  - Average tone (sentiment)
  - Number of mentions
  - Geographic location (name + lat/lon)
- [ ] Source URL is prominently displayed and clickable
- [ ] Panel can be closed to return to map view
- [ ] Multiple events can be compared (stretch: side-by-side)

**Priority:** P0 | **Effort:** M

---

#### US-006: Access Source Articles
**As an** analyst, **I want to** navigate to the original news source of an event, **so that** I can verify information and read full context.

**Acceptance Criteria:**
- [ ] Source URL from GDELT is displayed in event detail
- [ ] Link opens in new tab
- [ ] Link is validated (HTTP 200 check) with visual indicator if broken
- [ ] Multiple sources shown if available (stretch)

**Priority:** P1 | **Effort:** S

---

### 2.3 Epic: Market Context Integration

#### US-007: View Related Stock Tickers
**As an** analyst, **I want to** see stock tickers potentially affected by an event, **so that** I can assess market impact.

**Acceptance Criteria:**
- [ ] Event detail panel shows 3-5 related tickers
- [ ] Ticker mapping uses simple rules:
  - Country-based: Match event location to country ETFs/indexes
  - Actor-based: Match actor names to company tickers (hardcoded mapping)
  - Sector-based: Event type to sector ETFs (e.g., conflict → defense stocks)
- [ ] Mapping configuration stored in JSON/config table
- [ ] Each ticker displays:
  - Current price
  - Daily change %
  - Mini sparkline (5-day trend)

**Priority:** P1 | **Effort:** L

---

#### US-008: Real-time Stock Quotes
**As an** analyst, **I want to** see current stock prices alongside events, **so that** I can correlate price movements with event timing.

**Acceptance Criteria:**
- [ ] Prices fetched from Finnhub API
- [ ] Data caches for 1-5 minutes to respect rate limits (60 calls/min free tier)
- [ ] Visual indicator shows last update time
- [ ] Graceful degradation if API unavailable (show cached or "unavailable")

**Priority:** P1 | **Effort:** M

---

#### US-009: Historical Price Context
**As an** analyst, **I want to** see recent price history for related tickers, **so that** I can identify trends and anomalies.

**Acceptance Criteria:**
- [ ] 5-10 day closing price sparkline displayed per ticker
- [ ] Data sourced from Alpha Vantage
- [ ] Daily fetch to respect rate limits (5 calls/min free tier)
- [ ] Cached in database to minimize API calls

**Priority:** P2 | **Effort:** M

---

### 2.4 Epic: Macro Context Panel

#### US-010: View Macro Indicators
**As an** analyst, **I want to** see key macroeconomic indicators alongside the event map, **so that** I can interpret events within economic context.

**Acceptance Criteria:**
- [ ] Collapsible panel displays 3-5 FRED series:
  - Real GDP Growth (GDPC1)
  - Unemployment Rate (UNRATE)
  - VIX Volatility Index (VIXCLS)
  - 10-Year Treasury Yield (DGS10)
  - Geopolitical Risk Index (where available)
- [ ] Each indicator shows:
  - Current value
  - Previous period value
  - Trend arrow (up/down/stable)
  - Mini sparkline if space permits
- [ ] Data refreshes once daily
- [ ] Panel can be toggled visible/hidden

**Priority:** P2 | **Effort:** M

---

### 2.5 Epic: 3D Visualization (Stretch)

#### US-011: 3D Globe View
**As an** analyst, **I want to** view events on a 3D globe, **so that** I can better visualize global distribution and spatial relationships.

**Acceptance Criteria:**
- [ ] Toggle between 2D map and 3D globe views
- [ ] 3D view uses CesiumJS with WGS84 coordinate system
- [ ] Events plotted as 3D markers with height representing severity
- [ ] Smooth rotation and zoom controls
- [ ] Maintain all filtering capabilities in 3D view

**Priority:** P2 | **Effort:** L

---

## 3. Technical Architecture

### 3.1 System Architecture Diagram

```mermaid
flowchart TB
    subgraph Frontend["Frontend - React + TypeScript"]
        UI[React Components]
        RL[React-Leaflet]
        Cesium[CesiumJS]
        State[Zustand/Redux]
    end

    subgraph Backend["Backend - FastAPI + Python"]
        API[REST API Layer]
        Events[Event Service]
        Market[Market Data Service]
        Macro[Macro Service]
        Cache[Redis Cache]
    end

    subgraph Data["Data Layer"]
        PG[(PostgreSQL + PostGIS)]
        BQ[BigQuery GDELT]
    end

    subgraph External["External APIs"]
        FH[Finnhub]
        AV[Alpha Vantage]
        FRED[FRED API]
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
```

### 3.2 Technology Stack Decisions

| Layer | Technology | Justification |
|-------|-----------|---------------|
| **Frontend Framework** | React 18 + TypeScript | Industry standard, strong type safety, excellent ecosystem for data viz |
| **Map Engine (2D)** | Leaflet.js + React-Leaflet | Lightweight (42KB), free OSM tiles, mature React integration |
| **Map Engine (3D)** | CesiumJS | Industry standard for WGS84 globes, time-dynamic visualization support |
| **State Management** | Zustand | Lightweight, TypeScript-friendly, simpler than Redux for MVP |
| **Backend Framework** | FastAPI (Python) | High-performance async execution, excellent BigQuery client support, auto-generated OpenAPI docs |
| **Database** | PostgreSQL + PostGIS | Robust spatial indexing for future geofencing, Supabase free tier available |
| **Cache Layer** | Redis | Rate limit management, API response caching, session storage |
| **Event Data** | GDELT via BigQuery Sandbox | Largest free event database, 1TB free monthly processing |
| **Stock Quotes** | Finnhub | 60 calls/min free tier, real-time US market data |
| **Historical Prices** | Alpha Vantage | 5 calls/min free tier, comprehensive OHLC data |
| **Macro Data** | FRED API | Free, comprehensive economic indicators from Federal Reserve |

### 3.3 Data Flow Architecture

#### 3.3.1 Event Ingestion Flow
```
GDELT BigQuery → Event Service → PostgreSQL (cached) → Frontend API
```

**Rationale:**
- BigQuery queries are expensive and slow for real-time UI
- Cache recent 7 days of events in PostgreSQL for fast retrieval
- Background job refreshes cache every 15 minutes
- Reduces BigQuery costs and improves response times (< 200ms vs 3-5s)

#### 3.3.2 Market Data Flow
```
Finnhub/AV → Market Service → Redis Cache → Frontend API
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

-- Stock quotes cache
CREATE TABLE stock_quotes (
    symbol VARCHAR(20) PRIMARY KEY,
    current_price DECIMAL(12,4),
    change DECIMAL(12,4),
    change_percent DECIMAL(6,2),
    last_updated TIMESTAMP DEFAULT NOW(),
    raw_data JSONB
);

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
    priority INTEGER DEFAULT 0
);
```

### 3.5 API Design

#### 3.5.1 Endpoints

```yaml
# Events API
GET /api/v1/events
  Query params:
    - start_date: ISO date (default: 24h ago)
    - end_date: ISO date (default: now)
    - region: enum [global, na, emea, apac, latam]
    - min_goldstein: number (default: -10)
    - max_goldstein: number (default: 10)
    - bbox: string (lat1,lon1,lat2,lon2 - optional)
  Response: Event[]

GET /api/v1/events/{event_id}
  Response: EventDetail

# Market Data API
GET /api/v1/market/quotes
  Query params:
    - symbols: comma-separated tickers
  Response: Quote[]

GET /api/v1/market/history/{symbol}
  Query params:
    - days: integer (default: 5)
  Response: PriceHistory

# Macro API
GET /api/v1/macro/indicators
  Response: MacroIndicator[]

GET /api/v1/macro/indicators/{series_id}
  Response: MacroIndicator
```

### 3.6 Rate Limiting & Caching Strategy

| API | Free Tier Limit | Cache Strategy |
|-----|----------------|----------------|
| BigQuery | 1TB/month | Cache 7 days events locally, refresh every 15 min |
| Finnhub | 60 calls/min | Cache quotes 1 min, pre-fetch popular tickers |
| Alpha Vantage | 5 calls/min | Cache daily, fetch once per day per ticker |
| FRED | 120 calls/day | Cache indicators 24 hours |

---

## 4. Feature Backlog & Prioritization

### 4.1 Prioritized Feature List

| ID | Feature | Priority | Effort | Sprint |
|----|---------|----------|--------|--------|
| F-001 | Project setup & infrastructure | P0 | M | 1 |
| F-002 | BigQuery GDELT connection | P0 | M | 1 |
| F-003 | PostgreSQL schema & PostGIS setup | P0 | S | 1 |
| F-004 | Event ingestion service | P0 | L | 2 |
| F-005 | Basic 2D map with Leaflet | P0 | M | 2 |
| F-006 | Event markers with color/size encoding | P0 | M | 2 |
| F-007 | Time filter (24h/3d/7d) | P0 | S | 3 |
| F-008 | Event detail panel | P0 | M | 3 |
| F-009 | Event clustering | P1 | M | 3 |
| F-010 | Region filter presets | P1 | S | 4 |
| F-011 | Finnhub integration | P1 | M | 4 |
| F-012 | Stock quote display | P1 | M | 4 |
| F-013 | Event-ticker mapping rules | P1 | M | 5 |
| F-014 | Alpha Vantage integration | P2 | M | 5 |
| F-015 | Price sparklines | P2 | S | 5 |
| F-016 | FRED API integration | P2 | M | 6 |
| F-017 | Macro context panel | P2 | M | 6 |
| F-018 | 3D globe view (Cesium) | P2 | L | 7 |
| F-019 | Search by country/keyword | P3 | M | 8 |
| F-020 | Legend & onboarding guide | P3 | S | 8 |

### 4.2 Effort Estimates (Story Points)

- **S (Small):** 3-5 points (1-2 days)
- **M (Medium):** 8-13 points (3-5 days)
- **L (Large):** 21-34 points (1-2 weeks)

---

## 5. Success Metrics & KPIs

### 5.1 Technical KPIs

| Metric | Target | Measurement |
|--------|--------|-------------|
| Map Load Time | < 3 seconds | Time to interactive map with 500 events |
| Event Query Response | < 200ms | API response time for filtered events |
| System Uptime | > 99% | Excluding planned maintenance |
| BigQuery Cost | < $10/month | Within Sandbox free tier |
| API Rate Limit Breaches | 0 | No 429 errors from external APIs |

### 5.2 User Experience KPIs

| Metric | Target | Measurement |
|--------|--------|-------------|
| Event Discovery Time | < 30 seconds | Time to find relevant events |
| Detail Panel Load | < 1 second | Time to display event details |
| Filter Response | < 500ms | UI update after filter change |
| Error Rate | < 1% | Failed API calls / total calls |

### 5.3 Product KPIs

| Metric | Target | Measurement |
|--------|--------|-------------|
| Event Coverage | > 1000 events/day | GDELT high-intensity events ingested |
| Data Freshness | < 15 minutes | Time from GDELT update to display |
| Stock Correlation Coverage | > 50 tickers | Mapped to event types |
| User Engagement | 5+ events/day | Average events viewed per session |

---

## 6. Risk Assessment & Mitigation

### 6.1 Technical Risks

| Risk | Likelihood | Impact | Mitigation |
|------|------------|--------|------------|
| **BigQuery rate limits exceeded** | Medium | High | Implement aggressive caching; batch queries; monitor usage weekly |
| **External API downtime** | High | Medium | Circuit breaker pattern; graceful degradation; cached data fallback |
| **GDELT data quality issues** | Medium | Medium | Data validation layer; manual spot-checking; source URL verification |
| **3D map performance issues** | Medium | Medium | Progressive enhancement; WebGL detection; 2D fallback |
| **Rate limit exhaustion (Finnhub/AV)** | Medium | High | Request throttling; priority queue for active views; pre-fetch optimization |

### 6.2 Project Risks

| Risk | Likelihood | Impact | Mitigation |
|------|------------|--------|------------|
| **Scope creep** | High | High | Strict adherence to MVP scope; P2/P3 features in separate backlog |
| **Integration complexity** | Medium | Medium | Early API prototyping; mock services for parallel development |
| **Team availability** | Low | High | Async-friendly documentation; modular architecture allowing solo work |
| **Technical debt accumulation** | Medium | Medium | Code review requirements; linting/static analysis; tech debt tracking |

### 6.3 External Risks

| Risk | Likelihood | Impact | Mitigation |
|------|------------|--------|------------|
| **GDELT data availability changes** | Low | High | Monitor GDELT announcements; backup data source research |
| **API pricing changes** | Medium | Medium | Abstract provider interfaces; budget monitoring alerts |
| **OpenStreetMap tile limits** | Low | Medium | Self-hosted tile server option; Mapbox free tier fallback |

---

## 7. Resource Requirements

### 7.1 Development Resources

| Role | Allocation | Responsibilities |
|------|------------|------------------|
| **Frontend Developer** | 1 FTE | React app, Leaflet/Cesium integration, UI components |
| **Backend Developer** | 1 FTE | FastAPI, BigQuery integration, external APIs, database |

### 7.2 Infrastructure Resources (Zero-Cost Tier)

| Component | Provider | Tier | Cost |
|-----------|----------|------|------|
| Database | Supabase | Free Tier (500MB) | $0 |
| Compute | Railway/Render | Free Tier | $0 |
| BigQuery | Google Cloud | Sandbox (1TB/month) | $0 |
| Maps | OpenStreetMap | Free | $0 |
| Stock Data | Finnhub | Free (60 calls/min) | $0 |
| Historical Data | Alpha Vantage | Free (5 calls/min) | $0 |
| Macro Data | FRED | Free (120 calls/day) | $0 |
| **Total Monthly** | | | **$0** |

### 7.3 Development Tools

| Tool | Purpose | Cost |
|------|---------|------|
| GitHub | Version control | Free |
| VS Code | IDE | Free |
| Postman/Insomnia | API testing | Free |
| pgAdmin/DBeaver | Database management | Free |

### 7.4 Optional Paid Upgrades (Post-MVP)

| Component | Upgrade | Cost |
|-----------|---------|------|
| Database | Supabase Pro | $25/month |
| Compute | Railway Pro | $5-20/month |
| Stock Data | Polygon.io Business | $200+/month |
| Maps | Mapbox GL JS | $0-50/month |

---

## 8. Timeline & Milestones

### 8.1 Sprint Schedule (2-Week Sprints)

| Sprint | Dates | Focus | Deliverables |
|--------|-------|-------|--------------|
| **Sprint 0** | Week 1-2 | Setup & Architecture | Repo setup, CI/CD, DB schema, API contracts |
| **Sprint 1** | Week 3-4 | Data Foundation | BigQuery connection, Event ingestion, Basic API |
| **Sprint 2** | Week 5-6 | Core Map | 2D map, Markers, Time filters |
| **Sprint 3** | Week 7-8 | Event Details | Detail panel, Clustering, Region filters |
| **Sprint 4** | Week 9-10 | Market Data | Finnhub integration, Quote display |
| **Sprint 5** | Week 11-12 | Correlation | Ticker mapping, Alpha Vantage, Sparklines |
| **Sprint 6** | Week 13-14 | Macro Context | FRED integration, Macro panel |
| **Sprint 7** | Week 15-16 | 3D View | CesiumJS globe, 3D markers |
| **Sprint 8** | Week 17-18 | Polish | Search, Legend, Documentation, Bug fixes |

### 8.2 Key Milestones

| Milestone | Target Date | Definition of Done |
|-----------|-------------|-------------------|
| **M1: Data Backbone** | Week 4 | BigQuery → PostgreSQL pipeline working; Events API functional |
| **M2: Working Map** | Week 6 | 2D map displays 500+ events; Time filtering works |
| **M3: Event Details** | Week 8 | Click-to-view details; Source URLs accessible |
| **M4: Market Context** | Week 12 | Related tickers display with quotes; Sparklines working |
| **M5: MVP Complete** | Week 18 | All P0/P1 features complete; 3D view functional; Documentation complete |

### 8.3 Gantt Chart Overview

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

---

## 9. Go-to-Market Considerations

### 9.1 Target Audience Evolution

| Phase | Audience | Size | Value Proposition |
|-------|----------|------|-------------------|
| **MVP** | Founder + close collaborators | 2-5 users | Validate core experience; refine narrative |
| **Alpha** | Early adopter analysts | 10-20 users | Geopolitical risk monitoring for specific use cases |
| **Beta** | Financial analysts, researchers | 50-100 users | Zero-cost alternative to expensive terminals |
| **Launch** | Individual analysts, small firms | 500+ users | Affordable event intelligence platform |

### 9.2 Competitive Positioning

| Competitor | Their Strength | Our Differentiation |
|------------|---------------|---------------------|
| **Bloomberg Terminal** | Comprehensive data, established | Free tier, modern UI, geospatial-first |
| **OpenBB** | Open source, customizable | Integrated event intelligence, 3D visualization |
| **Dataminr Pulse** | Real-time alerts, enterprise | Cost-effective, transparent pricing |
| **Palantir** | Advanced analytics, government | Accessible to individuals, faster setup |

### 9.3 Future Monetization Pathways

| Tier | Features | Price Target |
|------|----------|--------------|
| **Free** | Basic map, 24h events, 5 tickers | $0 |
| **Pro** | 30-day history, unlimited tickers, alerts | $29/month |
| **Enterprise** | Real-time feeds, API access, custom integrations | $500+/month |

### 9.4 Success Criteria for MVP Phase

- [ ] Core map functionality validated by 3+ external users
- [ ] Event data quality confirmed through spot-checking
- [ ] Stock correlation logic provides meaningful insights
- [ ] System runs stably for 30 days without major issues
- [ ] Technical foundation supports Phase 2 features

---

## 10. Appendix

### 10.1 GDELT Event Codes Reference

Key CAMEO event codes for MVP filtering:

| Code | Description | Goldstein Range |
|------|-------------|-----------------|
| 01 | MAKE PUBLIC STATEMENT | -2 to +3 |
| 02 | YIELD | -5 to +5 |
| 03 | DISAPPROVE | -2 to -1 |
| 04 | REJECT | -5 to -2 |
| 05 | THREATEN | -5 to -3 |
| 06 | PROTEST | -4 to -2 |
| 07 | COERCE | -6 to -4 |
| 08 | ASSAULT | -8 to -6 |
| 09 | FIGHT | -10 to -8 |
| 10 | USE UNCONVENTIONAL MASS VIOLENCE | -10 |

### 10.2 Ticker Mapping Initial Set

```json
{
  "country_mappings": {
    "US": ["SPY", "QQQ", "DIA"],
    "CN": ["FXI", "MCHI", "KWEB"],
    "RU": ["RSX"],
    "EU": ["VGK", "EZU"]
  },
  "sector_mappings": {
    "conflict": ["LMT", "NOC", "RTX"],
    "energy_crisis": ["XLE", "USO", "UNG"],
    "trade_war": ["SOXX", "SMH"]
  }
}
```

### 10.3 FRED Series for MVP

| Series ID | Title | Frequency |
|-----------|-------|-----------|
| GDPC1 | Real Gross Domestic Product | Quarterly |
| UNRATE | Unemployment Rate | Monthly |
| VIXCLS | CBOE Volatility Index | Daily |
| DGS10 | 10-Year Treasury Constant Maturity Rate | Daily |
| CPIAUCSL | Consumer Price Index for All Urban Consumers | Monthly |

---

## 11. Document Control

| Version | Date | Author | Changes |
|---------|------|--------|---------|
| 1.0 | 2026-01-31 | Architect | Initial MVP specification |

---

**Next Steps:**
1. Review and approve specification
2. Set up project repositories and infrastructure
3. Begin Sprint 0: Setup & Architecture
4. Schedule weekly sync meetings for development coordination
