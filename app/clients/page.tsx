"use client";

import { useEffect, useState } from "react";
import Link from "next/link";
import { Users, TrendingUp, MapPin, Briefcase } from "lucide-react";
import { useScenario } from "@/lib/context/ScenarioContext";
import { api, type FamilySummary } from "@/lib/api";
import { formatCr, formatPercent, badgeForRisk } from "@/lib/utils";

function Skeleton({ h = "h-5" }: { h?: string }) {
  return <div className={`${h} rounded animate-pulse`} style={{ background: "var(--bg-surface)" }} />;
}

export default function ClientsPage() {
  const { scenario } = useScenario();
  const [families, setFamilies] = useState<FamilySummary[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    setLoading(true);
    setError(null);
    api.families(scenario)
      .then(setFamilies)
      .catch((e: Error) => setError(e.message))
      .finally(() => setLoading(false));
  }, [scenario]);

  if (loading) return (
    <div className="grid grid-cols-1 md:grid-cols-2 xl:grid-cols-3 gap-4">
      {[...Array(6)].map((_, i) => <Skeleton key={i} h="h-56" />)}
    </div>
  );

  if (error) return (
    <div className="rounded-xl p-6 text-center" style={{ background: "var(--bg-card)", border: "1px solid #ef4444" }}>
      <p className="text-sm font-semibold text-red-400">Backend unreachable</p>
      <p className="text-xs mt-1" style={{ color: "var(--text-secondary)" }}>{error}</p>
    </div>
  );

  const totalAum = families.reduce((s, f) => s + f.total_aum, 0);

  return (
    <div className="space-y-6">
      {/* Header stats */}
      <div className="flex items-center justify-between">
        <div>
          <h2 className="text-lg font-semibold" style={{ color: "var(--text-primary)" }}>
            {families.length} Client Families
          </h2>
          <p className="text-sm" style={{ color: "var(--text-secondary)" }}>
            {formatCr(totalAum)} total AUM
          </p>
        </div>
      </div>

      {/* Family cards */}
      <div className="grid grid-cols-1 md:grid-cols-2 xl:grid-cols-3 gap-4">
        {families.map((f) => (
          <Link key={f.id} href={`/clients/${f.slug}`}
                className="block rounded-xl p-5 hover:border-[var(--gold)]/30 transition-all duration-200 card-glow"
                style={{ background: "var(--bg-card)", border: "1px solid var(--border)" }}>

            <div className="flex items-start justify-between mb-3">
              <div>
                <h3 className="text-sm font-semibold" style={{ color: "var(--text-primary)" }}>{f.name}</h3>
                <p className="text-xs mt-0.5" style={{ color: "var(--text-secondary)" }}>{f.primary_contact}</p>
              </div>
              <span className={`text-xs px-2 py-0.5 rounded-full font-medium border ${badgeForRisk(f.risk_profile)}`}>
                {f.risk_profile}
              </span>
            </div>

            {/* AUM */}
            <div className="mb-3">
              <span className="text-xl font-bold text-gold-gradient">{formatCr(f.total_aum)}</span>
              <span className="text-xs ml-2" style={{ color: f.xirr >= 15 ? "#22c55e" : "var(--text-secondary)" }}>
                {formatPercent(f.xirr)} XIRR
              </span>
            </div>

            {/* Equity/Hybrid/Debt bar */}
            <div className="mb-3">
              <div className="flex h-1.5 rounded-full overflow-hidden gap-0.5">
                <div style={{ width: `${f.equity_pct}%`, background: "#8b5cf6" }} className="rounded-l-full" />
                <div style={{ width: `${f.hybrid_pct}%`, background: "#3b82f6" }} />
                <div style={{ width: `${f.debt_pct}%`, background: "#14b8a6" }} className="rounded-r-full" />
              </div>
              <div className="flex gap-3 mt-1.5 text-[10px]" style={{ color: "var(--text-secondary)" }}>
                <span>Equity {f.equity_pct}%</span>
                <span>Hybrid {f.hybrid_pct}%</span>
                <span>Debt {f.debt_pct}%</span>
              </div>
            </div>

            {/* Meta */}
            <div className="flex items-center gap-3 text-xs" style={{ color: "var(--text-secondary)" }}>
              <span className="flex items-center gap-1"><MapPin size={10} />{f.city}</span>
              <span className="flex items-center gap-1"><Briefcase size={10} />{f.industry}</span>
              <span className="flex items-center gap-1 ml-auto"><TrendingUp size={10} />{f.schemes_count} schemes</span>
            </div>

            <div className="mt-2 text-xs" style={{ color: "var(--text-secondary)" }}>
              Advisor: <span style={{ color: "var(--text-primary)" }}>{f.advisor}</span>
            </div>
          </Link>
        ))}
      </div>
    </div>
  );
}
