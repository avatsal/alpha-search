from fastapi import APIRouter, Depends
from sqlmodel import Session, select
from app.db.session import get_session
from app.models.nodes import MFScheme

router = APIRouter()


@router.get("")
def list_schemes(session: Session = Depends(get_session)):
    return session.exec(select(MFScheme).order_by(MFScheme.amc, MFScheme.name)).all()


@router.get("/{scheme_id}")
def get_scheme(scheme_id: str, session: Session = Depends(get_session)):
    obj = session.get(MFScheme, scheme_id)
    if not obj:
        from fastapi import HTTPException
        raise HTTPException(404, "Scheme not found")
    return obj
