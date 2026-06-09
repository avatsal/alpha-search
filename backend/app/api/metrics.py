from fastapi import APIRouter, Depends
from sqlmodel import Session, select
from app.db.session import get_session
from app.models.metrics import MonthlyMetric

router = APIRouter()


@router.get("/{scenario}")
def get_metrics(scenario: str, session: Session = Depends(get_session)):
    rows = session.exec(
        select(MonthlyMetric)
        .where(MonthlyMetric.scenario == scenario)
        .order_by(MonthlyMetric.month_order)
    ).all()
    return rows
