# FluCast Platform - Findings & Implementation Plan

## 📋 Repository Audit Findings

### Current State (What Exists)

#### ✅ Strong Foundation - Keep & Enhance
1. **Training Pipeline** (`train_backtest.py`, `train_final.py`)
   - Solid XGBoost + LSTM + stacking ensemble models
   - Rolling-origin backtesting with MAE ~0.20, RMSE ~0.47, R² ~0.96
   - Production artifacts in `artifacts/prod/`: model_xgb.json, feature_cols.json, risk_thresholds.json, meta.json
   - **Action**: Keep unchanged; treat as production model bundle

2. **Feature Engineering** (`flucast/features/`)
   - Time features (sin/cos seasonality), lagged targets, weather lags, holidays
   - **Action**: Keep; already comprehensive

3. **Data Fetching** (`flucast/fetch/`)
   - CDC/Delphi FluView ILINet data
   - Meteostat weather data
   - Offline demo mode for testing
   - **Action**: Keep; works well

4. **Existing FastAPI Backend** (`fastapi_app.py`)
   - Basic `/api/forecast` and `/api/regions` endpoints
   - CORS configured for localhost:3000/3001
   - **Action**: Enhance significantly with new endpoints

5. **Existing Frontend** (`frontend/`)
   - Next.js 14 with TypeScript + Tailwind
   - Basic map visualization (Leaflet/Mapbox)
   - Simple UI with TopBar, RiskLegend, InfoPanel, MapCanvas
   - **Action**: Rebuild as `/web` with major UX upgrade

### Current Limitations - Must Address

#### ❌ Critical Gaps
1. **Limited Geographic Coverage**
   - Only 10 states/regions: MD, DC, VA, PA, NY, NJ, DE, WV, NC, OH
   - **Must Add**: All 50 states + DC (51 total)

2. **No ZIP/Place Search**
   - No geocoding capability
   - No lat/lon → state resolution
   - **Must Add**: Nominatim/Google Maps geocoding with caching

3. **No Hospital/Clinic Search**
   - No nearby medical facilities data
   - **Must Add**: OpenStreetMap Overpass API integration

4. **No AI Guidance**
   - No personalized health advice
   - **Must Add**: OpenAI integration with rule-based fallback

5. **Basic UI/UX**
   - Functional but not "wow" level
   - Limited interactions, no animations
   - **Must Upgrade**: Dark theme, glassmorphism, Framer Motion, micro-interactions

6. **Missing API Endpoints**
   - No metadata endpoint
   - No batch forecast for choropleth
   - No search/geocoding endpoint
   - No hospitals endpoint
   - **Must Add**: All above endpoints

---

## 🎯 Implementation Plan

### Phase 1: Backend Enhancement (Python FastAPI)

#### Task 1: Expand State Coverage
- Add complete US state mapping:
  - 50 states + DC FIPS codes
  - State abbreviations ↔ full names
  - Representative cities for each state (for weather proxy)
- Update `flucast/config.py` with comprehensive mappings
- Ensure all states can be forecasted

#### Task 2: Core API Endpoints

**A. GET /api/metadata**
- Return: meta.json contents + list of 51 supported regions + last trained epiweek
- Include: states list, epi_from, epi_to, model metrics

**B. POST /api/forecast (Enhanced)**
- Accept flexible input:
  - `{ "state": "MD" }` → resolve to representative city
  - `{ "region": "Baltimore_MD" }` → direct lookup
  - `{ "zip": "21227" }` → geocode → resolve state → forecast
  - `{ "lat": 39.25, "lon": -76.71 }` → reverse geocode → forecast
- Return: full forecast with risk, wili_pred, risk_score_pct, confidence bands if available

**C. POST /api/batch_forecast**
- Input: `{ "states": ["MD","VA","PA", ...] }` or empty for all states
- Output: Array of `{ state, state_abbr, wili_pred, risk, risk_score_pct }`
- Used by choropleth map for initial load

**D. GET /api/hospitals**
- Query params: `lat`, `lon`, `radius_km` (default 25)
- Query OSM Overpass: amenity=hospital|clinic|doctors|urgent_care|pharmacy
- Return: `[{ name, lat, lon, distance_km, address?, phone? }]` sorted by distance
- Implement 24h cache (file + memory) keyed by (round(lat,3), round(lon,3))

**E. GET /api/search**
- Query param: `q` (ZIP code or place name)
- Geocode via:
  - Google Maps Geocoding API if GOOGLE_MAPS_API_KEY provided
  - Nominatim (free) as fallback
- Return: `{ query, lat, lon, zip?, city?, state?, state_abbr, formatted_address }`
- Cache results for 7 days

**F. POST /api/ai/guidance**
- Input: `{ risk, wili_pred, location: {city?, state_abbr}, audience?: "adult"|"child"|"elderly", temperature_context?: string }`
- Logic:
  - If OPENAI_API_KEY: use GPT-4 for personalized advice
  - Else: rule-based template (Low → "maintain hygiene", Med → "consider mask", High → "minimize gatherings")
- Return: `{ guidance: string, disclaimer: string }`

#### Task 3: Utility Modules

**A. Geocoding Service** (`flucast/services/geocoding.py`)
- Functions: `geocode(query)`, `reverse_geocode(lat, lon)`
- Dual provider support (Google Maps / Nominatim)
- File cache: `.cache/geocoding.json`
- Memory cache: `cachetools.TTLCache(maxsize=1000, ttl=604800)`

**B. Hospital Service** (`flucast/services/hospitals.py`)
- Function: `find_nearby_hospitals(lat, lon, radius_km)`
- Overpass API query with timeout
- File cache: `.cache/hospitals.json`
- Memory cache: `cachetools.TTLCache(maxsize=500, ttl=86400)`

**C. State Mapping Service** (`flucast/services/states.py`)
- Complete FIPS ↔ abbr ↔ name ↔ representative_city mapping
- Function: `resolve_state_info(state_input)` → returns unified state object

#### Task 4: Environment & Dependencies
- Add to `requirements.txt`:
  - `openai` (for AI guidance)
  - `cachetools` (for caching)
  - `geopy` (optional, for geocoding helpers)
- Create `.env.example`:
  ```
  OPENAI_API_KEY=sk-...
  GOOGLE_MAPS_API_KEY=AIza...
  PORT=8000
  ```

---

### Phase 2: Frontend Transformation (Next.js 14 + TypeScript)

#### Task 5: New `/web` Directory Structure
```
web/
├── app/
│   ├── layout.tsx (root layout with dark theme)
│   ├── page.tsx (dashboard with map)
│   ├── globals.css (Tailwind + custom styles)
│   ├── providers.tsx (React Query, context)
│   ├── about/
│   │   └── page.tsx
│   └── api/
│       └── guidance/
│           └── route.ts (optional server action)
├── components/
│   ├── Map/
│   │   ├── ChoroplethMap.tsx
│   │   └── MapTooltip.tsx
│   ├── Search/
│   │   ├── SearchBar.tsx
│   │   └── SearchResults.tsx
│   ├── Detail/
│   │   ├── LocationDrawer.tsx
│   │   ├── RiskCard.tsx
│   │   ├── HospitalList.tsx
│   │   └── AIGuidancePanel.tsx
│   ├── Layout/
│   │   ├── TopNav.tsx
│   │   ├── Legend.tsx
│   │   └── KPIDashboard.tsx
│   └── UI/
│       ├── Card.tsx
│       ├── Button.tsx
│       ├── Badge.tsx
│       └── Skeleton.tsx
├── lib/
│   ├── api.ts (all API fetchers)
│   ├── store.ts (Zustand for global state)
│   ├── geojson.ts (US states topojson loader)
│   └── utils.ts (helpers)
├── public/
│   └── us-states.json (topojson/geojson)
├── package.json
├── tsconfig.json
├── tailwind.config.ts
└── next.config.mjs
```

#### Task 6: Choropleth Map Component
- Use Mapbox GL JS or React Leaflet with GeoJSON overlay
- Load US states topojson (lightweight, ~100KB)
- Color states by risk level:
  - Low: `#10b981` (emerald)
  - Med: `#f59e0b` (amber)
  - High: `#ef4444` (red)
- Hover effects:
  - Glow border
  - Tooltip showing state name, risk chip, %WILI, "View details" hint
- Click handler: open LocationDrawer for that state
- Legend component: color scale + "Data through epiweek..." badge

#### Task 7: Search & Location Detail
- **SearchBar**:
  - Autocomplete suggestions (debounced)
  - Accept ZIP codes and city names
  - "Use my location" button (geolocation API)
- **LocationDrawer** (slide-in from right on mobile, side panel on desktop):
  - Header: Location name, state, resolved coordinates
  - RiskCard: Large risk chip, %WILI prediction, confidence indicator
  - Sparkline: Mini chart of last 6 weeks trend (if data available)
  - HospitalList: Nearby facilities with distance, phone, "Get directions" link
  - AIGuidancePanel: Personalized advice, disclaimer

#### Task 8: AI Guidance Panel
- Call `/api/ai/guidance` with current risk and location context
- Display friendly, readable advice
- Visual styling: distinct background, icon, "General guidance" label
- Disclaimer: "Not medical advice. Consult healthcare professional if symptoms appear."

#### Task 9: UI/UX Polish
- **Design System**:
  - Dark theme: `bg-slate-900` base, `slate-800` cards
  - Glassmorphism: `backdrop-blur-lg`, `bg-white/10`
  - Shadows: soft `shadow-2xl`, colored shadows on hover
  - Typography: Inter font, varied weights
- **Animations** (Framer Motion):
  - Page transitions
  - Drawer slide-in/out
  - Map state transitions (color changes)
  - Loading skeletons → content fade-in
  - Button tap feedback
- **Micro-interactions**:
  - Hover glow on map states
  - Ripple effect on buttons
  - Toast notifications for errors (non-blocking)
  - Smooth scroll to sections
- **Mobile-First**:
  - Map full-width on mobile, drawer slides over
  - Touch-friendly tap targets (min 44px)
  - Collapsible sections

#### Task 10: About/Data Page
- Sections:
  - Data Sources: CDC/Delphi, Meteostat, OpenStreetMap
  - Methodology: Feature engineering, XGBoost model, backtesting
  - Accuracy: MAE, RMSE, R² metrics from `metrics.json`
  - Disclaimers: Not medical advice, for informational purposes
  - Contact/Feedback
- Styled with same design system

#### Task 11: State Management & Data Flow
- Use Zustand or React Query for:
  - Global state (selected state, drawer open/closed)
  - Query caching (batch forecast, metadata)
- On load:
  1. Fetch `/api/metadata` → display last updated
  2. Fetch `/api/batch_forecast` → render choropleth
- On search/click:
  1. Resolve query → `/api/search` or direct state
  2. Fetch `/api/forecast` for that location
  3. Fetch `/api/hospitals` for lat/lon
  4. Fetch `/api/ai/guidance`
  5. Open drawer with all data

---

### Phase 3: Integration & Quality

#### Task 12: Development Workflow
- **Makefile** targets:
  ```makefile
  setup:
      python3 -m venv .venv
      .venv/bin/pip install -r requirements.txt
  
  run-api:
      .venv/bin/uvicorn fastapi_app:app --reload --port 8000
  
  run-web:
      cd web && pnpm dev
  
  dev:
      # Run both concurrently (use foreman or tmux)
  
  test:
      pytest tests/
      cd web && pnpm playwright test
  ```

#### Task 13: Testing
- **Backend (pytest)**:
  - Test geocoding with mocked responses
  - Test hospital search with cached data
  - Test state resolution
  - Validate all endpoints return proper JSON
- **Frontend (Playwright)**:
  - Smoke test: Homepage loads, map visible
  - Search "21227" → drawer opens with risk and hospitals
  - Hover MD → tooltip appears
  - Click state → detail view loads

#### Task 14: Performance & Caching
- Backend caching:
  - `/api/batch_forecast`: 10-minute in-memory cache
  - Geocoding: 7-day file + memory cache
  - Hospitals: 24-hour file + memory cache
- Frontend optimizations:
  - React Query with stale-while-revalidate
  - Lazy-load map component (dynamic import)
  - Optimize GeoJSON (use topojson, ~100KB)
  - Image optimization (Next.js Image)

#### Task 15: Documentation
- **README.md**:
  - Project overview with architecture diagram
  - Setup instructions (backend + frontend)
  - Environment variables
  - Commands (make setup, make dev, make test)
  - Screenshots (dashboard, map, drawer, AI guidance)
  - API documentation
  - License and disclaimers
- **CHANGELOG.md**:
  - Document all major changes from baseline

---

## 📊 Success Criteria (Definition of Done)

### Backend DoD
- ✅ All 6 new endpoints implemented and tested
- ✅ Support for all 50 states + DC
- ✅ Geocoding works for ZIP codes and city names
- ✅ Hospital search returns valid results
- ✅ AI guidance responds (OpenAI or fallback)
- ✅ Caching reduces external API calls
- ✅ No unhandled exceptions, proper error responses
- ✅ `uvicorn fastapi_app:app --reload` runs clean

### Frontend DoD
- ✅ Choropleth map shows all 51 states with correct colors
- ✅ Hover tooltips work on desktop
- ✅ Search bar accepts ZIP/city and opens drawer
- ✅ Location drawer shows risk, hospitals, AI guidance
- ✅ Mobile-responsive (drawer slides over map)
- ✅ Dark theme + animations + micro-interactions implemented
- ✅ No console errors, all data loads gracefully
- ✅ `pnpm dev` in /web runs clean
- ✅ About page is complete

### Integration DoD
- ✅ Both servers run concurrently via `make dev`
- ✅ CORS properly configured
- ✅ End-to-end flow works: search → forecast → hospitals → AI advice
- ✅ Playwright tests pass (map render, search, hover)
- ✅ README complete with setup instructions and screenshots

### Quality DoD
- ✅ No hardcoded secrets (use .env)
- ✅ Graceful error handling (no crashes)
- ✅ Loading states and skeletons throughout UI
- ✅ Accessibility: keyboard navigation, ARIA labels
- ✅ Performance: <3s initial load, smooth interactions

---

## 🚀 Execution Order

1. **Backend State Expansion** → Add all 50 states + DC mappings
2. **Backend Services Layer** → Geocoding + hospitals utilities
3. **Backend API Endpoints** → All 6 new routes
4. **Frontend Structure** → Create /web with base setup
5. **Frontend Map** → Choropleth with 51 states
6. **Frontend Search & Drawer** → Complete location detail flow
7. **Frontend UI Polish** → Apply design system, animations
8. **Integration & Testing** → Run together, fix errors, add tests
9. **Documentation** → README, screenshots, CHANGELOG

---

## 📦 Technology Stack (Final)

### Backend
- Python 3.11+
- FastAPI + Uvicorn
- XGBoost (existing model)
- Requests (HTTP client)
- Cachetools (caching)
- OpenAI Python SDK (AI guidance)
- Geopy (optional, geocoding helpers)

### Frontend
- Next.js 14 (App Router)
- React 18
- TypeScript
- Tailwind CSS
- Framer Motion (animations)
- Mapbox GL JS or React Leaflet (map)
- Zustand or React Query (state/cache)
- Recharts (sparklines)

### Testing
- Pytest (backend)
- Playwright (frontend E2E)

### DevOps
- Make (task runner)
- .env files (secrets)
- Git (version control)

---

## 🎨 Design Philosophy

### Visual Identity
- **Palette**: Deep slate backgrounds, vibrant risk colors (emerald/amber/red), white text
- **Typography**: Inter/SF Pro, clear hierarchy
- **Components**: Glassmorphic cards, rounded corners, subtle shadows
- **Motion**: Purposeful animations that guide attention, not distract

### User Experience
- **Speed**: Instant feedback, skeleton loaders, optimistic updates
- **Clarity**: Clear risk indicators, simple language, contextual help
- **Delight**: Smooth transitions, hover effects, satisfying interactions
- **Trust**: Data transparency, disclaimers, source attribution

---

## ⚠️ Known Constraints & Tradeoffs

1. **Weather Proxy**: Each state maps to one representative city for weather data (not per-ZIP precision)
2. **Model Coverage**: Model trained on 10 states; predictions for other states use weather proxy and may be less accurate
3. **Rate Limits**: Nominatim (2 req/sec), Overpass (conservative limits) → aggressive caching required
4. **AI Guidance**: General advice only, not personalized medical diagnosis
5. **Offline Mode**: Existing OFFLINE_DEMO mode will be preserved but not extended to new endpoints

---

**End of Findings & Plan**

*This document serves as the blueprint for the complete FluCast platform transformation. All code changes will adhere to this plan.*
