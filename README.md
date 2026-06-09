# Alpha Search

AI-native wealth management platform for family offices and boutique wealth managers. Built as a client demo prototype.

**Live:** https://alpha-search-frontend.onrender.com
**API docs:** https://alpha-search-api.onrender.com/docs

---

## What It Is

A full-stack demo platform that lets leadership and senior advisors at a family office explore client portfolios, AUM trends, revenue analytics, and net flows — all powered by an AI agent that queries live data via natural language.

Four pre-loaded demo scenarios let you switch context instantly:
- **Boutique Firm** — 10 families, ₹524 Cr AUM
- **Ultra HNI** — 1 family + 3 legal entities (HUF, Trust, Pvt Ltd), ₹2,200 Cr AUM, knowledge graph
- **Growth Story** — 6 families, ₹680 Cr AUM, strong net inflows
- **Stressed Portfolio** — 6 families, ₹380 Cr AUM, declining with redemption risk

---

## Tech Stack

### Frontend
- **Next.js 16.2.7** — App Router, React 19, `output: 'export'` (static site)
- **Tailwind CSS v4** — CSS-based config via `@theme inline` in `globals.css` (no `tailwind.config.js`)
- **Recharts 3.x** — all chart components are `'use client'` and accept data as props
- **lucide-react** — icons

### Backend
- **FastAPI** + **SQLModel** — REST API with automatic OpenAPI docs at `/docs`
- **SQLite** (local dev) / **PostgreSQL** (Render prod) — detected via `DATABASE_URL` prefix
- **Groq API** (`llama-3.3-70b-versatile`) — AI chat with 9 tool-use functions, streamed via SSE

### Hosting (Render)
- `alpha-search-api` — Docker web service (Python)
- `alpha-search-frontend` — Static site (Next.js export)
- `alpha-search-db` — PostgreSQL (free tier)

---

## Project Structure

```
alpha-search/
├── app/                        # Next.js App Router pages
│   ├── dashboard/page.tsx      # Leadership dashboard (AUM, revenue, charts)
│   ├── clients/
│   │   ├── page.tsx            # Family grid
│   │   └── [id]/
│   │       ├── page.tsx        # Server wrapper (generateStaticParams)
│   │       └── FamilyDetailClient.tsx  # Client component (holdings table)
│   └── assistant/page.tsx      # AI chat interface
├── components/
│   ├── layout/
│   │   ├── AppShell.tsx        # Nav + ScenarioProvider wrapper
│   │   └── ScenarioSwitcher.tsx # Dropdown to switch demo scenario
│   └── charts/                 # Recharts components (all accept data as props)
├── lib/
│   ├── api.ts                  # Typed fetch client → FastAPI
│   ├── context/ScenarioContext.tsx  # Active scenario state (localStorage)
│   └── utils.ts                # cn(), formatCr(), formatPercent(), badges
├── backend/
│   ├── Dockerfile
│   ├── requirements.txt
│   ├── app/
│   │   ├── main.py             # FastAPI app + lifespan (create tables + seed)
│   │   ├── api/
│   │   │   ├── chat.py         # POST /api/chat — SSE streaming with tool loop
│   │   │   ├── dashboard.py    # GET /api/dashboard/{scenario}
│   │   │   ├── families.py     # GET /api/families/{scenario}[/{id}]
│   │   │   ├── analytics.py    # GET /api/analytics/{scenario}/*
│   │   │   ├── metrics.py      # GET /api/metrics/{scenario}
│   │   │   ├── schemes.py      # GET /api/schemes
│   │   │   └── scenarios.py    # GET /api/scenarios
│   │   ├── models/
│   │   │   ├── nodes.py        # MFScheme, Family, Individual, LegalEntity, Holding
│   │   │   ├── edges.py        # Relationship (knowledge graph edges)
│   │   │   └── metrics.py      # MonthlyMetric, ScenarioMeta
│   │   └── db/
│   │       ├── session.py      # SQLModel engine + get_session dependency
│   │       └── seed.py         # Full seed for all 4 scenarios (runs on startup)
└── render.yaml                 # Render Blueprint — defines all 3 services
```

---

## Local Development

### Prerequisites
- Node.js 20+
- Python 3.11+
- A [Groq API key](https://console.groq.com)

### Frontend

```bash
npm install
cp .env.local.example .env.local   # set NEXT_PUBLIC_API_URL=http://localhost:8000
npm run dev                         # http://localhost:3000
```

### Backend

```bash
cd backend
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env               # set GROQ_API_KEY=gsk_...
uvicorn app.main:app --reload      # http://localhost:8000
```

The backend creates and seeds the SQLite database on first startup. API docs at `http://localhost:8000/docs`.

---

## AI Agent (Chat)

The assistant at `/assistant` uses `llama-3.3-70b-versatile` via Groq with 9 tool-use functions:

| Tool | What it returns |
|---|---|
| `get_dashboard_summary` | Total AUM, families, active SIPs, MoM change |
| `get_aum_details` | AUM by AMC, by category, 12-month trend |
| `get_client_insights` | Top families, risk profile distribution, avg XIRR |
| `get_revenue_summary` | Monthly revenue, TTM, breakdown by advisor |
| `get_net_flows` | 12-month inflow/outflow data |
| `search_families` | Search by name, city, industry, advisor, risk profile |
| `get_family_portfolio` | Full holdings detail for a specific family |
| `get_scheme_details` | Scheme lookup by name, AMC, or category |
| `get_top_holdings` | Top N schemes by total AUM across all families |

All tools query PostgreSQL directly via SQLModel — no HTTP round-trips. The tool loop handles multi-step reasoning (e.g. "search for a family, then get their portfolio").

---

## Demo Scenarios

Scenario state is stored in `localStorage` and available everywhere via `useScenario()`. All API calls are prefixed with the active scenario ID.

| Scenario ID | Label | Families | AUM |
|---|---|---|---|
| `boutique` | Boutique Firm | 10 | ₹524 Cr |
| `ultra_hni` | Ultra HNI | 1 + 3 entities | ₹2,200 Cr |
| `growth_story` | Growth Story | 6 | ₹680 Cr |
| `stressed` | Stressed Portfolio | 6 | ₹380 Cr |

---

## Environment Variables

### Frontend (baked in at build time)
| Variable | Description |
|---|---|
| `NEXT_PUBLIC_API_URL` | FastAPI base URL (e.g. `http://localhost:8000`) |

### Backend
| Variable | Description |
|---|---|
| `GROQ_API_KEY` | Groq API key — get one at console.groq.com |
| `DATABASE_URL` | Postgres connection string (set automatically by Render) |

---

## Key Conventions

- **Tailwind v4**: config lives in `app/globals.css` under `@theme inline` — there is no `tailwind.config.js`
- **Static export**: `next.config.ts` has `output: 'export'`. No server-side Next.js features (no Route Handlers, no `getServerSideProps`). All data fetching is client-side via `useEffect` + FastAPI.
- **Dynamic routes**: `app/clients/[id]/page.tsx` is a server component that exports `generateStaticParams` (required for static export) and renders `FamilyDetailClient` (the actual `"use client"` component).
- **Scenario IDs**: All DB primary keys are prefixed — e.g. `boutique_mehta`, `boutique_mehta_rajesh`. The scenario switcher changes the prefix used in all queries.
- **Seed**: `backend/app/db/seed.py` → `seed_all(session)` runs on every startup but short-circuits if data exists. Schemes are committed first (separate transaction) to satisfy PostgreSQL FK constraints before holdings are inserted.
