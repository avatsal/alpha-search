from typing import Optional
from sqlmodel import SQLModel, Field


class MFScheme(SQLModel, table=True):
    __tablename__ = "mf_schemes"

    id: str = Field(primary_key=True)
    name: str
    short_name: str
    amc: str
    category: str          # equity, debt, hybrid, index, elss, liquid
    subcategory: str
    nav: float
    advisory_fee_rate: float
    benchmark_index: str
    one_year_return: float
    three_year_return: float
    five_year_return: float
    risk_level: str        # low, moderate, high, very-high
    market_cap_focus: str = ""  # "large", "mid", "multi", "small", ""
    sector_focus: str = ""      # "diversified", "banking", "IT", ""


class Family(SQLModel, table=True):
    __tablename__ = "families"

    id: str = Field(primary_key=True)   # e.g. "boutique_mehta"
    scenario: str = Field(index=True)
    slug: str                            # "mehta" — display / URL key within scenario
    name: str
    primary_contact: str
    advisor: str
    risk_profile: str      # conservative, moderate, aggressive
    onboarded_at: str
    city: str
    industry: str
    total_aum: float       # denormalized for quick access


class Individual(SQLModel, table=True):
    __tablename__ = "individuals"

    id: str = Field(primary_key=True)  # e.g. "boutique_mehta_rajesh"
    scenario: str = Field(index=True)
    family_id: str = Field(foreign_key="families.id", index=True)
    name: str
    relation: str
    pan: str
    age: int
    email: str


class LegalEntity(SQLModel, table=True):
    """HUFs, Trusts, Companies — used mainly in ultra_hni scenario."""
    __tablename__ = "legal_entities"

    id: str = Field(primary_key=True)
    scenario: str = Field(index=True)
    family_id: str = Field(foreign_key="families.id", index=True)
    name: str
    entity_type: str       # HUF, Trust, Company
    pan: str
    description: str
    will_registered: bool = False
    poa_holder: str = ""


class Holding(SQLModel, table=True):
    __tablename__ = "holdings"

    id: str = Field(primary_key=True)
    scenario: str = Field(index=True)
    family_id: str = Field(foreign_key="families.id", index=True)
    holder_id: str         # individual_id or legal_entity_id
    holder_type: str       # "individual" | "legal_entity"
    holder_name: str       # denormalized for convenience
    scheme_id: str = Field(foreign_key="mf_schemes.id", index=True)
    folio_number: str
    units: float
    avg_cost_nav: float
    invested_amount: float  # Cr
    current_value: float    # Cr
    xirr: float             # %
    sip_amount: float       # monthly ₹, 0 = lump sum
    since: str              # ISO date
