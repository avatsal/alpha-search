from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.db.session import create_db_and_tables, get_session
from app.db.seed import seed_all
from app.api import scenarios, dashboard, families, analytics, metrics, schemes, chat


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

app.include_router(scenarios.router, prefix="/api/scenarios", tags=["scenarios"])
app.include_router(dashboard.router, prefix="/api/dashboard", tags=["dashboard"])
app.include_router(families.router, prefix="/api/families", tags=["families"])
app.include_router(analytics.router, prefix="/api/analytics", tags=["analytics"])
app.include_router(metrics.router, prefix="/api/metrics", tags=["metrics"])
app.include_router(schemes.router, prefix="/api/schemes", tags=["schemes"])
app.include_router(chat.router, prefix="/api/chat", tags=["chat"])


@app.get("/health")
def health():
    return {"status": "ok"}
