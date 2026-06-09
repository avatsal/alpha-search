const BASE = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000";

function authHeaders(): HeadersInit {
  try {
    const token = localStorage.getItem("alpha_token");
    if (token) return { Authorization: `Bearer ${token}` };
  } catch {}
  return {};
}

async function apiGet(path: string) {
  try {
    const res = await fetch(`${BASE}${path}`, { headers: authHeaders() });
    if (!res.ok) throw new Error(`${res.status}`);
    return res.json();
  } catch {
    return { error: `API call failed: ${path}` };
  }
}

export type ToolName =
  | "get_dashboard_summary"
  | "get_aum_details"
  | "get_client_insights"
  | "get_revenue_summary"
  | "get_net_flows"
  | "search_families"
  | "get_family_portfolio"
  | "get_scheme_details"
  | "get_top_holdings";

export async function executeTool(
  name: ToolName,
  input: Record<string, unknown>,
  scenario = "boutique"
): Promise<unknown> {
  switch (name) {
    case "get_dashboard_summary": {
      const d = await apiGet(`/api/dashboard/${scenario}`);
      if (d.error) return d;
      const { totals, monthly_metrics } = d;
      const last = monthly_metrics[monthly_metrics.length - 1];
      const prev = monthly_metrics[monthly_metrics.length - 2];
      return {
        totalAum: `₹${totals.total_aum.toFixed(1)} Cr`,
        aumMoM: prev ? `${((last.aum - prev.aum) / prev.aum * 100).toFixed(1)}%` : "N/A",
        monthlyRevenue: `₹${totals.monthly_revenue.toFixed(2)} Cr`,
        annualRevenueTTM: `₹${(totals.monthly_revenue * 12).toFixed(1)} Cr`,
        totalFamilies: totals.total_families,
        totalHoldings: totals.total_holdings,
        activeSIPs: totals.active_sips,
        monthlySIP: `₹${totals.monthly_sip_lakh.toFixed(1)}L/mo`,
        netFlowsLatest: last ? `${last.net_flows >= 0 ? "+" : ""}₹${last.net_flows.toFixed(1)} Cr` : "N/A",
        categoryAllocation: d.allocation_by_category.map(
          (c: { category: string; value: number; pct: number }) => `${c.category}: ₹${c.value.toFixed(1)} Cr (${c.pct}%)`
        ),
      };
    }

    case "get_aum_details": {
      const [amc, cat, metrics] = await Promise.all([
        apiGet(`/api/analytics/${scenario}/aum-by-amc`),
        apiGet(`/api/analytics/${scenario}/aum-by-category`),
        apiGet(`/api/metrics/${scenario}`),
      ]);
      return {
        byAMC: amc.map((a: { amc: string; value: number; pct: number }) => ({
          amc: a.amc, aum: `₹${a.value.toFixed(1)} Cr`, share: `${a.pct}%`,
        })),
        byCategory: cat.map((c: { category: string; value: number; pct: number }) => ({
          category: c.category, aum: `₹${c.value.toFixed(1)} Cr`, share: `${c.pct}%`,
        })),
        trend12M: metrics.map((m: { month: string; aum: number }) => ({
          month: m.month, aum: `₹${m.aum.toFixed(1)} Cr`,
        })),
      };
    }

    case "get_client_insights": {
      const families = await apiGet(`/api/analytics/${scenario}/family-summaries`);
      if (!Array.isArray(families)) return families;
      const total = families.reduce((s: number, f: { total_aum: number }) => s + f.total_aum, 0);
      return {
        totalFamilies: families.length,
        totalAUM: `₹${total.toFixed(1)} Cr`,
        byRiskProfile: {
          aggressive: families.filter((f: { risk_profile: string }) => f.risk_profile === "aggressive").length,
          moderate: families.filter((f: { risk_profile: string }) => f.risk_profile === "moderate").length,
          conservative: families.filter((f: { risk_profile: string }) => f.risk_profile === "conservative").length,
        },
        topByAUM: families.slice(0, 5).map((f: {
          name: string; total_aum: number; risk_profile: string; advisor: string; xirr: number
        }) => ({
          name: f.name,
          aum: `₹${f.total_aum.toFixed(1)} Cr`,
          risk: f.risk_profile,
          advisor: f.advisor,
          xirr: `${f.xirr.toFixed(1)}%`,
        })),
        avgXIRR: families.length
          ? `${(families.reduce((s: number, f: { xirr: number }) => s + f.xirr, 0) / families.length).toFixed(1)}%`
          : "N/A",
      };
    }

    case "get_revenue_summary": {
      const [metrics, advisors] = await Promise.all([
        apiGet(`/api/metrics/${scenario}`),
        apiGet(`/api/analytics/${scenario}/revenue-by-advisor`),
      ]);
      if (!Array.isArray(metrics)) return metrics;
      const last = metrics[metrics.length - 1];
      const prev = metrics[metrics.length - 2];
      const ttm = metrics.reduce((s: number, m: { revenue: number }) => s + m.revenue, 0);
      return {
        currentMonthRevenue: `₹${last.revenue.toFixed(2)} Cr`,
        previousMonthRevenue: prev ? `₹${prev.revenue.toFixed(2)} Cr` : "N/A",
        ttmRevenue: `₹${ttm.toFixed(1)} Cr`,
        byAdvisor: advisors.map((a: { advisor: string; aum: number; revenue: number }) => ({
          advisor: a.advisor,
          aum: `₹${a.aum.toFixed(1)} Cr`,
          annualRevenue: `₹${(a.revenue).toFixed(2)} Cr`,
        })),
        monthly12M: metrics.map((m: { month: string; revenue: number }) => ({
          month: m.month, revenue: `₹${m.revenue.toFixed(2)} Cr`,
        })),
      };
    }

    case "get_net_flows": {
      const metrics = await apiGet(`/api/metrics/${scenario}`);
      if (!Array.isArray(metrics)) return metrics;
      const inflows = metrics.filter((m: { net_flows: number }) => m.net_flows > 0).reduce((s: number, m: { net_flows: number }) => s + m.net_flows, 0);
      const outflows = metrics.filter((m: { net_flows: number }) => m.net_flows < 0).reduce((s: number, m: { net_flows: number }) => s + m.net_flows, 0);
      return {
        last12Months: metrics.map((m: { month: string; net_flows: number }) => ({
          month: m.month, flows: `${m.net_flows >= 0 ? "+" : ""}₹${m.net_flows.toFixed(1)} Cr`,
        })),
        totalInflows: `₹${inflows.toFixed(1)} Cr`,
        totalOutflows: `₹${Math.abs(outflows).toFixed(1)} Cr`,
        net12M: `₹${(inflows + outflows).toFixed(1)} Cr`,
      };
    }

    case "search_families": {
      const query = ((input.query as string) ?? "").toLowerCase();
      const families = await apiGet(`/api/analytics/${scenario}/family-summaries`);
      if (!Array.isArray(families)) return families;
      const matches = families.filter((f: {
        name: string; city: string; industry: string; advisor: string; risk_profile: string
      }) =>
        f.name.toLowerCase().includes(query) ||
        f.city.toLowerCase().includes(query) ||
        f.industry.toLowerCase().includes(query) ||
        f.advisor.toLowerCase().includes(query) ||
        f.risk_profile.toLowerCase().includes(query)
      );
      if (matches.length === 0) return { message: "No families match the search query.", query };
      return matches.map((f: {
        name: string; total_aum: number; advisor: string; risk_profile: string;
        city: string; industry: string; xirr: number
      }) => ({
        name: f.name,
        aum: `₹${f.total_aum.toFixed(1)} Cr`,
        advisor: f.advisor,
        risk: f.risk_profile,
        city: f.city,
        industry: f.industry,
        xirr: `${f.xirr.toFixed(1)}%`,
      }));
    }

    case "get_family_portfolio": {
      const slug = (input.familyId as string) ?? "";
      const d = await apiGet(`/api/families/${scenario}/${slug}`);
      if (d.error || !d.family) return { error: `Family '${slug}' not found in scenario '${scenario}'` };
      const { family, holdings, summary } = d;
      return {
        family: family.name,
        advisor: family.advisor,
        riskProfile: family.risk_profile,
        totalAUM: `₹${summary.total_current.toFixed(1)} Cr`,
        invested: `₹${summary.total_invested.toFixed(1)} Cr`,
        unrealizedGain: `₹${summary.unrealized_gain.toFixed(1)} Cr (${summary.unrealized_pct}%)`,
        activeSIPs: summary.sip_count,
        holdings: holdings.slice(0, 15).map((h: {
          scheme_name: string; scheme_category: string; holder_name: string;
          invested_amount: number; current_value: number; xirr: number; sip_amount: number
        }) => ({
          scheme: h.scheme_name,
          category: h.scheme_category,
          holder: h.holder_name,
          invested: `₹${h.invested_amount.toFixed(2)} Cr`,
          currentValue: `₹${h.current_value.toFixed(2)} Cr`,
          xirr: `${h.xirr.toFixed(1)}%`,
          sip: h.sip_amount > 0 ? `₹${(h.sip_amount / 1000).toFixed(0)}K/mo` : "Lump sum",
        })),
      };
    }

    case "get_scheme_details": {
      const query = ((input.query as string) ?? "").toLowerCase();
      const schemes = await apiGet("/api/schemes");
      if (!Array.isArray(schemes)) return schemes;
      const matches = schemes.filter((s: {
        name: string; short_name: string; amc: string; category: string; subcategory: string
      }) =>
        s.name.toLowerCase().includes(query) ||
        s.short_name.toLowerCase().includes(query) ||
        s.amc.toLowerCase().includes(query) ||
        s.category.toLowerCase().includes(query) ||
        s.subcategory.toLowerCase().includes(query)
      );
      return matches.slice(0, 8).map((s: {
        short_name: string; amc: string; category: string; subcategory: string;
        nav: number; one_year_return: number; three_year_return: number; five_year_return: number;
        benchmark_index: string; risk_level: string
      }) => ({
        name: s.short_name,
        amc: s.amc,
        category: `${s.category} — ${s.subcategory}`,
        nav: `₹${s.nav}`,
        returns: { "1Y": `${s.one_year_return}%`, "3Y": `${s.three_year_return}%`, "5Y": `${s.five_year_return}%` },
        benchmark: s.benchmark_index,
        risk: s.risk_level,
      }));
    }

    case "get_top_holdings": {
      const n = (input.n as number) ?? 10;
      const top = await apiGet(`/api/analytics/${scenario}/top-schemes?n=${n}`);
      if (!Array.isArray(top)) return top;
      return top.map((s: { name: string; amc: string; aum: number; one_year_return: number }, i: number) => ({
        rank: i + 1,
        scheme: s.name,
        amc: s.amc,
        totalAUM: `₹${s.aum.toFixed(1)} Cr`,
        oneYearReturn: `${s.one_year_return}%`,
      }));
    }

    default:
      return { error: `Unknown tool: ${name}` };
  }
}

export const TOOL_DEFINITIONS = [
  {
    name: "get_dashboard_summary",
    description: "Get high-level business summary: total AUM, revenue, client count, net flows, category allocation, and MoM changes.",
    input_schema: { type: "object", properties: {}, required: [] },
  },
  {
    name: "get_aum_details",
    description: "Get AUM breakdown by AMC (fund house), by asset category (equity, debt, hybrid, etc.), and 12-month AUM trend.",
    input_schema: { type: "object", properties: {}, required: [] },
  },
  {
    name: "get_client_insights",
    description: "Get client and family insights: count, risk profile distribution, top families by AUM, average XIRR, total SIP.",
    input_schema: { type: "object", properties: {}, required: [] },
  },
  {
    name: "get_revenue_summary",
    description: "Get revenue summary: monthly advisory fees, TTM revenue, MoM change, revenue by advisor.",
    input_schema: { type: "object", properties: {}, required: [] },
  },
  {
    name: "get_net_flows",
    description: "Get net flows (purchases minus redemptions) over the last 12 months.",
    input_schema: { type: "object", properties: {}, required: [] },
  },
  {
    name: "search_families",
    description: "Search families by name, city, industry, advisor name, or risk profile.",
    input_schema: {
      type: "object",
      properties: {
        query: { type: "string", description: "Search term (family name, city, industry, advisor, or risk profile)" },
      },
      required: ["query"],
    },
  },
  {
    name: "get_family_portfolio",
    description: "Get detailed portfolio for a specific family: all holdings, invested amounts, current values, XIRR, SIPs.",
    input_schema: {
      type: "object",
      properties: {
        familyId: {
          type: "string",
          description: "Family slug (e.g. mehta, kapoor, sharma, oberoi, nair, reddy, varma). Use the slug part without the scenario prefix.",
        },
      },
      required: ["familyId"],
    },
  },
  {
    name: "get_scheme_details",
    description: "Look up mutual fund scheme details by name, AMC, or category.",
    input_schema: {
      type: "object",
      properties: {
        query: { type: "string", description: "Scheme name, AMC name, or category (equity, debt, midcap, etc.)" },
      },
      required: ["query"],
    },
  },
  {
    name: "get_top_holdings",
    description: "Get top N schemes by total AUM across all families in the current scenario.",
    input_schema: {
      type: "object",
      properties: {
        n: { type: "number", description: "Number of top schemes to return (default 10)" },
      },
      required: [],
    },
  },
] as const;
