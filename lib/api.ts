const BASE = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000";

function authHeaders(): HeadersInit {
  try {
    const token = localStorage.getItem("alpha_token");
    if (token) return { Authorization: `Bearer ${token}` };
  } catch {}
  return {};
}

async function get<T>(path: string): Promise<T> {
  const res = await fetch(`${BASE}${path}`, { headers: authHeaders() });
  if (!res.ok) throw new Error(`API ${path} → ${res.status}`);
  return res.json() as Promise<T>;
}

// ── Types ──────────────────────────────────────────────────────────────────

export interface ScenarioMeta {
  id: string;
  label: string;
  description: string;
  total_families: number;
  total_aum: number;
  highlight: string;
  sort_order: number;
}

export interface MonthlyMetric {
  month: string;
  month_order: number;
  aum: number;
  net_flows: number;
  revenue: number;
}

export interface AllocationItem {
  category: string;
  value: number;
  pct: number;
}

export interface AmcItem {
  amc: string;
  value: number;
}

export interface AdvisorItem {
  advisor: string;
  aum: number;
  revenue: number;
}

export interface FamilySummary {
  id: string;
  slug: string;
  name: string;
  primary_contact: string;
  advisor: string;
  risk_profile: string;
  city: string;
  industry: string;
  total_invested: number;
  total_current: number;
  total_aum: number;
  xirr: number;
  schemes_count: number;
  equity_pct: number;
  hybrid_pct: number;
  debt_pct: number;
}

export interface TopScheme {
  id: string;
  name: string;
  amc: string;
  category: string;
  aum: number;
  one_year_return: number;
  risk_level: string;
}

export interface DashboardData {
  totals: {
    total_aum: number;
    total_invested: number;
    total_revenue_annual: number;
    monthly_revenue: number;
    total_families: number;
    total_holdings: number;
    active_sips: number;
    monthly_sip_lakh: number;
  };
  monthly_metrics: MonthlyMetric[];
  allocation_by_category: AllocationItem[];
  amc_distribution: AmcItem[];
  advisor_split: AdvisorItem[];
  top_families: FamilySummary[];
  top_schemes: TopScheme[];
}

export interface Holding {
  id: string;
  scheme_id: string;
  scheme_name: string;
  scheme_category: string;
  scheme_subcategory: string;
  holder_name: string;
  holder_type: string;
  folio_number: string;
  units: number;
  avg_cost_nav: number;
  nav: number;
  invested_amount: number;
  current_value: number;
  xirr: number;
  sip_amount: number;
  since: string;
  one_year_return: number;
}

export interface Individual {
  id: string;
  name: string;
  relation: string;
  age: number;
  email: string;
}

export interface LegalEntity {
  id: string;
  name: string;
  entity_type: string;
  description: string;
}

export interface Relationship {
  from_node_id: string;
  from_node_type: string;
  to_node_id: string;
  to_node_type: string;
  edge_type: string;
}

export interface FamilyDetail {
  family: {
    id: string;
    slug: string;
    name: string;
    primary_contact: string;
    advisor: string;
    risk_profile: string;
    city: string;
    industry: string;
    onboarded_at: string;
    total_aum: number;
  };
  individuals: Individual[];
  legal_entities: LegalEntity[];
  holdings: Holding[];
  relationships: Relationship[];
  summary: {
    total_invested: number;
    total_current: number;
    unrealized_gain: number;
    unrealized_pct: number;
    total_holdings: number;
    sip_count: number;
    monthly_sip: number;
  };
}

export interface MFScheme {
  id: string;
  name: string;
  short_name: string;
  amc: string;
  category: string;
  subcategory: string;
  nav: number;
  advisory_fee_rate: number;
  benchmark_index: string;
  one_year_return: number;
  three_year_return: number;
  five_year_return: number;
  risk_level: string;
}

// ── API calls ──────────────────────────────────────────────────────────────

export const api = {
  scenarios: () => get<ScenarioMeta[]>("/api/scenarios"),
  dashboard: (scenario: string) => get<DashboardData>(`/api/dashboard/${scenario}`),
  families: (scenario: string) => get<FamilySummary[]>(`/api/analytics/${scenario}/family-summaries`),
  family: (scenario: string, slug: string) => get<FamilyDetail>(`/api/families/${scenario}/${slug}`),
  metrics: (scenario: string) => get<MonthlyMetric[]>(`/api/metrics/${scenario}`),
  schemes: () => get<MFScheme[]>("/api/schemes"),
  aumByCategory: (scenario: string) => get<AllocationItem[]>(`/api/analytics/${scenario}/aum-by-category`),
  aumByAmc: (scenario: string) => get<AmcItem[]>(`/api/analytics/${scenario}/aum-by-amc`),
  topSchemes: (scenario: string, n = 5) => get<TopScheme[]>(`/api/analytics/${scenario}/top-schemes?n=${n}`),
  revenueByAdvisor: (scenario: string) => get<AdvisorItem[]>(`/api/analytics/${scenario}/revenue-by-advisor`),
};
