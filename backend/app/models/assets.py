"""
Multi-asset models: DirectEquity, PMS, AIF, FixedDeposit, Insurance,
SchemeHolding (MF look-through), and Goal.
"""
from typing import Optional
from sqlmodel import SQLModel, Field


class DirectEquity(SQLModel, table=True):
    __tablename__ = "direct_equities"

    id: str = Field(primary_key=True)
    scenario: str = Field(index=True)
    family_id: str = Field(foreign_key="families.id", index=True)
    holder_id: str
    holder_type: str          # "individual" | "legal_entity"
    holder_name: str
    ticker: str               # e.g. "RELIANCE"
    company_name: str
    sector: str               # e.g. "Energy", "IT", "Banking"
    market_cap_category: str  # "large", "mid", "small"
    quantity: int
    avg_cost: float           # per share ₹
    ltp: float                # last traded price ₹
    invested_amount: float    # Cr
    current_value: float      # Cr


class PMS(SQLModel, table=True):
    __tablename__ = "pms_holdings"

    id: str = Field(primary_key=True)
    scenario: str = Field(index=True)
    family_id: str = Field(foreign_key="families.id", index=True)
    holder_id: str
    holder_name: str
    provider: str             # e.g. "Motilal Oswal PMS"
    strategy: str             # e.g. "Value Strategy"
    invested_amount: float    # Cr
    current_value: float      # Cr
    inception_date: str
    latest_nav_date: str
    xirr: float
    provenance: str = "statement_fed"


class AIF(SQLModel, table=True):
    __tablename__ = "aif_holdings"

    id: str = Field(primary_key=True)
    scenario: str = Field(index=True)
    family_id: str = Field(foreign_key="families.id", index=True)
    holder_id: str
    holder_name: str
    fund_name: str
    category: str             # "Cat II" | "Cat III"
    commitment: float         # Cr
    drawn_down: float         # Cr
    current_value: float      # Cr
    vintage_year: int
    provenance: str = "statement_fed"


class FixedDeposit(SQLModel, table=True):
    __tablename__ = "fixed_deposits"

    id: str = Field(primary_key=True)
    scenario: str = Field(index=True)
    family_id: str = Field(foreign_key="families.id", index=True)
    holder_id: str
    holder_name: str
    bank: str
    fd_type: str              # "Bank FD" | "Corporate FD"
    principal: float          # Cr
    rate: float               # % p.a.
    maturity_date: str        # ISO date
    current_value: float      # Cr (principal + accrued)
    days_to_maturity: int


class Insurance(SQLModel, table=True):
    __tablename__ = "insurance_policies"

    id: str = Field(primary_key=True)
    scenario: str = Field(index=True)
    family_id: str = Field(foreign_key="families.id", index=True)
    holder_id: str
    holder_name: str
    insurer: str
    policy_type: str          # "Term" | "ULIP" | "Endowment"
    sum_assured: float        # Cr
    annual_premium: float     # Cr
    nominee: str              # "" means missing
    premium_due_date: str     # ISO date


class SchemeHolding(SQLModel, table=True):
    """Top-10 stocks held by an MF scheme — for look-through exposure."""
    __tablename__ = "scheme_holdings"

    id: Optional[int] = Field(default=None, primary_key=True)
    scheme_id: str = Field(foreign_key="mf_schemes.id", index=True)
    ticker: str
    company_name: str
    sector: str
    market_cap_category: str  # "large" | "mid" | "small"
    weight_pct: float         # % of scheme NAV


class Goal(SQLModel, table=True):
    __tablename__ = "goals"

    id: str = Field(primary_key=True)
    scenario: str = Field(index=True)
    family_id: str = Field(foreign_key="families.id", index=True)
    name: str                 # e.g. "Retirement", "Education - Aryan"
    target_amount: float      # Cr
    target_date: str          # ISO date
    current_value: float      # Cr of linked assets
    status: str               # "on_track" | "at_risk" | "off_track"
    linked_asset_ids: str     # JSON array of holding IDs
