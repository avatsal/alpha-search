from fastapi import APIRouter, Depends
from sqlmodel import Session, select
from app.db.session import get_session
from app.models.metrics import ScenarioMeta

router = APIRouter()


@router.get("")
def list_scenarios(session: Session = Depends(get_session)):
    rows = session.exec(select(ScenarioMeta).order_by(ScenarioMeta.sort_order)).all()
    return rows
