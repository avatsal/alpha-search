"use client";

import { useEffect, useState } from "react";
import { useScenario } from "@/lib/context/ScenarioContext";
import { api, type DashboardData } from "@/lib/api";
import { formatCr, formatPercent } from "@/lib/utils";
import AumTrendChart from "@/components/charts/AumTrendChart";
import AllocationChart from "@/components/charts/AllocationChart";
import NetFlowsChart from "@/components/charts/NetFlowsChart";
import AmcChart from "@/components/charts/AmcChart";
import RevenueChart from "@/components/charts/RevenueChart";
import Link from "next/link";

function StatCard({ label, value, sub, highlight }: { label: string; value: string; sub?: string; highlight?: boolean }) {
  return (
    <div className="rounded-xl p-4" style={{ background: "var(--bg-card)", border: "1px solid var(--border)" }}>
      <p className="text-xs mb-1" style={{ color: "var(--text-secondary)" }}>{label}</p>
      <p className={`text-2xl font-bold tracking-tight ${highlight ? "text-gold-gradient" : ""}`}
         style={highlight ? {} : { color: "var(--text-primary)" }}>{value}</p>
      {sub && <p className="text-xs mt-1" style={{ color: "var(--text-secondary)" }}>{sub}</p>}
    </div>
  );
}

function SectionCard({ title, children }: { title: string; children: React.ReactNode }) {
  return (
    <div className="rounded-xl p-4" style={{ background: "var(--bg-card)", border: "1px solid var(--border)" }}>
      <h3 className="text-sm font-semibold mb-3" style={{ color: "var(--text-secondary)" }}>{title}</h3>
      {children}
    </div>
  );
}

function Skeleton({ h = "h-5" }: { h?: string }) {
  return <div className={`${h} rounded animate-pulse`} style={{ background: "var(--bg-surface)" }} />;
}

export default function DashboardPage() {
  const { scenario } = useScenario();
  const [data, setData] = useState<DashboardData | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    setLoading(true);
    setError(null);
    api.dashboard(scenario)
      .then(setData)
      .catch((e: Error) => setError(e.message))
      .finally(() => setLoading(false));
  }, [scenario]);

  if (loading) return (
    <div className="space-y-6">
      <div className="grid grid-cols-4 gap-4">
        {[...Array(4)].map((_, i) => <Skeleton key={i} h="h-24" />)}
      </div>
      <div className="grid grid-cols-2 gap-4">
        <Skeleton h="h-64" />
        <Skeleton h="h-64" />
      </div>
    </div>
  );

  if (error) return (
    <div className="rounded-xl p-6 text-center" style={{ background: "var(--bg-card)", border: "1px solid #ef4444" }}>
      <p className="text-sm font-semibold text-red-400">Backend unreachable</p>
      <p className="text-xs mt-1" style={{ color: "var(--text-secondary)" }}>{error}</p>
      <p className="text-xs mt-2" style={{ color: "var(--text-secondary)" }}>
        Start: <code className="text-amber-400">cd backend && uvicorn app.main:app --reload</code>
      </p>
    </div>
  );

  if (!data) return null;

  const { totals, monthly_metrics, allocation_by_category, amc_distribution, advisor_split, top_families, top_schemes } = data;

  return (
    <div className="space-y-6">
      {/* Stat cards */}
      <div className="grid grid-cols-2 lg:grid-cols-4 gap-4">
        <StatCard label="Total AUM" value={formatCr(totals.total_aum)} highlight
          sub={`${totals.total_families} families`} />
        <StatCard label="Monthly Revenue" value={`₹${totals.monthly_revenue.toFixed(2)} Cr`}
          sub={`₹${totals.total_revenue_annual.toFixed(2)} Cr annually`} />
        <StatCard label="Active SIPs" value={`${totals.active_sips}`}
          sub={`₹${totals.monthly_sip_lakh.toFixed(1)}L/mo`} />
        <StatCard label="Total Holdings" value={`${totals.total_holdings}`}
          sub={`${totals.total_families} families`} />
      </div>

      {/* AUM trend + allocation */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-4">
        <div className="lg:col-span-2">
          <SectionCard title="AUM Trend (12 months)">
            <AumTrendChart data={monthly_metrics.map(m => ({ month: m.month, aum: m.aum }))} />
          </SectionCard>
        </div>
        <SectionCard title="Allocation by Category">
          <AllocationChart data={allocation_by_category} />
        </SectionCard>
      </div>

      {/* AMC + Net flows */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-4">
        <SectionCard title="AUM by AMC">
          <AmcChart data={amc_distribution} />
        </SectionCard>
        <SectionCard title="Monthly Net Flows">
          <NetFlowsChart data={monthly_metrics} />
        </SectionCard>
      </div>

      {/* Revenue + Top families */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-4">
        <SectionCard title="Monthly Revenue">
          <RevenueChart data={monthly_metrics} />
        </SectionCard>

        <SectionCard title="Top Families by AUM">
          <div className="space-y-2">
            {top_families.slice(0, 5).map((f) => (
              <Link key={f.id} href={`/clients/${f.slug}`}
                    className="flex items-center justify-between py-2 px-3 rounded-lg hover:bg-[var(--bg-surface)] transition-colors">
                <div>
                  <p className="text-sm font-medium" style={{ color: "var(--text-primary)" }}>{f.name}</p>
                  <p className="text-xs" style={{ color: "var(--text-secondary)" }}>{f.advisor} · {f.city}</p>
                </div>
                <div className="text-right">
                  <p className="text-sm font-semibold" style={{ color: "var(--gold)" }}>{formatCr(f.total_aum)}</p>
                  <p className="text-xs" style={{ color: f.xirr >= 15 ? "#22c55e" : "var(--text-secondary)" }}>
                    {formatPercent(f.xirr)} XIRR
                  </p>
                </div>
              </Link>
            ))}
          </div>
        </SectionCard>
      </div>

      {/* Advisor split + Top schemes */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-4">
        <SectionCard title="Advisor AUM Split">
          <div className="space-y-3">
            {advisor_split.map((a) => {
              const pct = totals.total_aum > 0 ? (a.aum / totals.total_aum) * 100 : 0;
              return (
                <div key={a.advisor}>
                  <div className="flex justify-between text-xs mb-1">
                    <span style={{ color: "var(--text-primary)" }}>{a.advisor}</span>
                    <span style={{ color: "var(--gold)" }}>{formatCr(a.aum)}</span>
                  </div>
                  <div className="h-1.5 rounded-full overflow-hidden" style={{ background: "var(--border)" }}>
                    <div className="h-full rounded-full" style={{ width: `${pct}%`, background: "var(--gold)" }} />
                  </div>
                </div>
              );
            })}
          </div>
        </SectionCard>

        <SectionCard title="Top 5 Schemes by AUM">
          <div className="space-y-2">
            {top_schemes.map((s) => (
              <div key={s.id} className="flex items-center justify-between py-1.5">
                <div className="min-w-0 flex-1">
                  <p className="text-sm font-medium truncate" style={{ color: "var(--text-primary)" }}>{s.name}</p>
                  <p className="text-xs" style={{ color: "var(--text-secondary)" }}>{s.amc}</p>
                </div>
                <div className="text-right ml-3 flex-shrink-0">
                  <p className="text-sm font-semibold" style={{ color: "var(--gold)" }}>{formatCr(s.aum)}</p>
                  <p className="text-xs" style={{ color: "#22c55e" }}>{formatPercent(s.one_year_return)} 1Y</p>
                </div>
              </div>
            ))}
          </div>
        </SectionCard>
      </div>
    </div>
  );
}
