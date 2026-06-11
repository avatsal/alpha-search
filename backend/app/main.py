from contextlib import asynccontextmanager
from fastapi import FastAPI, Depends
from fastapi.middleware.cors import CORSMiddleware

from app.db.session import create_db_and_tables, get_session
from app.db.seed import seed_all
from app.api import scenarios, dashboard, families, analytics, metrics, schemes, chat, audit, graph, agents
from app.api.auth import verify_token
from app.models import audit as _audit_models  # noqa: F401 — ensures tables are registered
from app.models import assets as _asset_models  # noqa: F401
from app.models import graph as _graph_models  # noqa: F401
from app.models import proposals as _proposal_models  # noqa: F401


@asynccontextmanager
async def lifespan(app: FastAPI):
    create_db_and_tables()
    from sqlmodel import Session
    from app.db.session import engine
    with Session(engine) as session:
        seed_all(session)
    yield


app = FastAPI(title="Alpha Search API", version="0.1.0", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

_auth = [Depends(verify_token)]

app.include_router(scenarios.router, prefix="/api/scenarios", tags=["scenarios"], dependencies=_auth)
app.include_router(dashboard.router, prefix="/api/dashboard", tags=["dashboard"], dependencies=_auth)
app.include_router(families.router, prefix="/api/families", tags=["families"], dependencies=_auth)
app.include_router(analytics.router, prefix="/api/analytics", tags=["analytics"], dependencies=_auth)
app.include_router(metrics.router, prefix="/api/metrics", tags=["metrics"], dependencies=_auth)
app.include_router(schemes.router, prefix="/api/schemes", tags=["schemes"], dependencies=_auth)
app.include_router(chat.router, prefix="/api/chat", tags=["chat"], dependencies=_auth)
app.include_router(audit.router, prefix="/api/audit", tags=["audit"], dependencies=_auth)
app.include_router(graph.router, prefix="/api/graph", tags=["graph"], dependencies=_auth)
app.include_router(agents.router, prefix="/api/agents", tags=["agents"], dependencies=_auth)


@app.get("/health")
def health():
    return {"status": "ok"}
