import { HOLDINGS } from './data/holdings';
import { SCHEMES, type SchemeCategory } from './data/schemes';
import { FAMILIES } from './data/families';
import { MONTHLY_METRICS } from './data/metrics';

// ─── AUM by Category ───────────────────────────────────────────────────────────
export function getAumByCategory(): { category: string; aum: number; pct: number }[] {
  const totals: Record<string, number> = {};
  for (const h of HOLDINGS) {
    const scheme = SCHEMES.find(s => s.id === h.schemeId);
    if (!scheme) continue;
    const cat = scheme.category as string;
    totals[cat] = (totals[cat] ?? 0) + h.currentValue;
  }
  const total = Object.values(totals).reduce((a, b) => a + b, 0);
  const labels: Record<string, string> = {
    equity: 'Equity', debt: 'Debt', hybrid: 'Hybrid',
    index: 'Index', elss: 'ELSS', liquid: 'Liquid',
  };
  return Object.entries(totals)
    .map(([cat, aum]) => ({ category: labels[cat] ?? cat, aum, pct: (aum / total) * 100 }))
    .sort((a, b) => b.aum - a.aum);
}

// ─── AUM by AMC ────────────────────────────────────────────────────────────────
export function getAumByAmc(): { amc: string; aum: number; pct: number }[] {
  const totals: Record<string, number> = {};
  for (const h of HOLDINGS) {
    const scheme = SCHEMES.find(s => s.id === h.schemeId);
    if (!scheme) continue;
    totals[scheme.amc] = (totals[scheme.amc] ?? 0) + h.currentValue;
  }
  const total = Object.values(totals).reduce((a, b) => a + b, 0);
  return Object.entries(totals)
    .map(([amc, aum]) => ({ amc, aum, pct: (aum / total) * 100 }))
    .sort((a, b) => b.aum - a.aum);
}

// ─── Family Summary ────────────────────────────────────────────────────────────
export interface FamilySummary {
  id: string;
  name: string;
  advisor: string;
  riskProfile: string;
  city: string;
  industry: string;
  memberCount: number;
  totalAum: number;
  investedAmount: number;
  unrealizedGain: number;
  unrealizedGainPct: number;
  equityPct: number;
  debtPct: number;
  hybridPct: number;
  avgXirr: number;
  monthlySip: number;
  onboardedAt: string;
  schemeCount: number;
}

export function getFamilySummaries(): FamilySummary[] {
  return FAMILIES.map(family => {
    const holdings = HOLDINGS.filter(h => h.familyId === family.id);
    const totalAum = holdings.reduce((s, h) => s + h.currentValue, 0);
    const investedAmount = holdings.reduce((s, h) => s + h.investedAmount, 0);
    const unrealizedGain = totalAum - investedAmount;
    const monthlySip = holdings.reduce((s, h) => s + (h.sipAmount ?? 0), 0);
    const avgXirr = holdings.length > 0
      ? holdings.reduce((s, h) => s + h.xirr, 0) / holdings.length
      : 0;

    let equity = 0, debt = 0, hybrid = 0;
    for (const h of holdings) {
      const scheme = SCHEMES.find(s => s.id === h.schemeId);
      if (!scheme) continue;
      if (['equity', 'elss', 'index'].includes(scheme.category)) equity += h.currentValue;
      else if (scheme.category === 'debt' || scheme.category === 'liquid') debt += h.currentValue;
      else hybrid += h.currentValue;
    }

    return {
      id: family.id,
      name: family.name,
      advisor: family.advisor,
      riskProfile: family.riskProfile,
      city: family.city,
      industry: family.industry,
      memberCount: family.members.length,
      totalAum,
      investedAmount,
      unrealizedGain,
      unrealizedGainPct: (unrealizedGain / investedAmount) * 100,
      equityPct: totalAum > 0 ? (equity / totalAum) * 100 : 0,
      debtPct: totalAum > 0 ? (debt / totalAum) * 100 : 0,
      hybridPct: totalAum > 0 ? (hybrid / totalAum) * 100 : 0,
      avgXirr,
      monthlySip,
      onboardedAt: family.onboardedAt,
      schemeCount: [...new Set(holdings.map(h => h.schemeId))].length,
    };
  }).sort((a, b) => b.totalAum - a.totalAum);
}

// ─── Portfolio Summary for a Family ───────────────────────────────────────────
export interface HoldingDetail {
  holdingId: string;
  schemeName: string;
  schemeShortName: string;
  amc: string;
  category: SchemeCategory;
  subcategory: string;
  memberName: string;
  folioNumber: string;
  units: number;
  currentNav: number;
  investedAmount: number;
  currentValue: number;
  unrealizedGain: number;
  unrealizedGainPct: number;
  xirr: number;
  sipAmount: number;
  since: string;
}

export function getFamilyHoldings(familyId: string): HoldingDetail[] {
  const family = FAMILIES.find(f => f.id === familyId);
  if (!family) return [];

  return HOLDINGS
    .filter(h => h.familyId === familyId)
    .map(h => {
      const scheme = SCHEMES.find(s => s.id === h.schemeId)!;
      const member = family.members.find(m => m.id === h.memberId)!;
      return {
        holdingId: h.id,
        schemeName: scheme.name,
        schemeShortName: scheme.shortName,
        amc: scheme.amc,
        category: scheme.category,
        subcategory: scheme.subcategory,
        memberName: member?.name ?? '—',
        folioNumber: h.folioNumber,
        units: h.units,
        currentNav: scheme.nav,
        investedAmount: h.investedAmount,
        currentValue: h.currentValue,
        unrealizedGain: h.currentValue - h.investedAmount,
        unrealizedGainPct: ((h.currentValue - h.investedAmount) / h.investedAmount) * 100,
        xirr: h.xirr,
        sipAmount: h.sipAmount ?? 0,
        since: h.since,
      };
    })
    .sort((a, b) => b.currentValue - a.currentValue);
}

// ─── Dashboard Totals ──────────────────────────────────────────────────────────
export function getDashboardTotals() {
  const totalAum = HOLDINGS.reduce((s, h) => s + h.currentValue, 0);
  const totalInvested = HOLDINGS.reduce((s, h) => s + h.investedAmount, 0);
  const totalGain = totalAum - totalInvested;
  const monthlySip = HOLDINGS.reduce((s, h) => s + (h.sipAmount ?? 0), 0);

  const current = MONTHLY_METRICS[MONTHLY_METRICS.length - 1];
  const prev = MONTHLY_METRICS[MONTHLY_METRICS.length - 2];
  const aumMom = ((current.aum - prev.aum) / prev.aum) * 100;
  const revMom = ((current.revenue - prev.revenue) / prev.revenue) * 100;

  const totalRevenueTtm = MONTHLY_METRICS.slice(-12).reduce((s, m) => s + m.revenue, 0);

  return {
    totalAum,
    totalInvested,
    totalGain,
    totalGainPct: (totalGain / totalInvested) * 100,
    monthlySip,
    monthlyRevenue: current.revenue,
    monthlyRevenueMom: revMom,
    annualRevenueTtm: totalRevenueTtm,
    aumMom,
    aumPrevMonth: prev.aum,
    netFlowsThisMonth: current.netFlows,
    totalFamilies: FAMILIES.length,
    totalMembers: FAMILIES.reduce((s, f) => s + f.members.length, 0),
  };
}

// ─── Revenue by Advisor ────────────────────────────────────────────────────────
export function getRevenueByAdvisor(): { advisor: string; aum: number; families: number; revenue: number }[] {
  const map: Record<string, { aum: number; families: number }> = {};
  for (const family of FAMILIES) {
    if (!map[family.advisor]) map[family.advisor] = { aum: 0, families: 0 };
    map[family.advisor].aum += family.totalAum;
    map[family.advisor].families += 1;
  }
  return Object.entries(map).map(([advisor, data]) => ({
    advisor,
    aum: data.aum,
    families: data.families,
    revenue: data.aum * 0.005 / 12, // 0.5% annual / 12
  })).sort((a, b) => b.aum - a.aum);
}

// ─── Top Schemes by AUM ────────────────────────────────────────────────────────
export function getTopSchemesByAum(n = 10): { schemeId: string; name: string; amc: string; aum: number; families: number }[] {
  const map: Record<string, { aum: number; families: Set<string> }> = {};
  for (const h of HOLDINGS) {
    if (!map[h.schemeId]) map[h.schemeId] = { aum: 0, families: new Set() };
    map[h.schemeId].aum += h.currentValue;
    map[h.schemeId].families.add(h.familyId);
  }
  return Object.entries(map)
    .map(([schemeId, data]) => {
      const scheme = SCHEMES.find(s => s.id === schemeId)!;
      return { schemeId, name: scheme.shortName, amc: scheme.amc, aum: data.aum, families: data.families.size };
    })
    .sort((a, b) => b.aum - a.aum)
    .slice(0, n);
}
