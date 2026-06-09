from typing import Optional
from sqlmodel import SQLModel, Field


class MonthlyMetric(SQLModel, table=True):
    __tablename__ = "monthly_metrics"

    id: Optional[int] = Field(default=None, primary_key=True)
    scenario: str = Field(index=True)
    month: str             # "Jul-25"
    month_order: int       # 1-12 for sorting
    aum: float             # ₹ Cr
    net_flows: float       # ₹ Cr
    revenue: float         # ₹ Cr
    new_clients: int


class ScenarioMeta(SQLModel, table=True):
    """Scenario registry — drives the UI switcher."""
    __tablename__ = "scenario_meta"

    id: str = Field(primary_key=True)   # "boutique", "ultra_hni", etc.
    label: str                           # "Boutique Firm"
    description: str
    total_families: int
    total_aum: float
    highlight: str                       # one-line demo talking point
    sort_order: int
