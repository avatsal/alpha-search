"use client";

import { useEffect, useState } from "react";
import Link from "next/link";
import { ArrowLeft, User, Building2, Network } from "lucide-react";
import { useScenario } from "@/lib/context/ScenarioContext";
import { api, type FamilyDetail } from "@/lib/api";
import { formatCr, formatPercent, badgeForRisk, badgeForCategory, formatDate } from "@/lib/utils";

function Skeleton({ h = "h-5" }: { h?: string }) {
  return <div className={`${h} rounded animate-pulse w-full`} style={{ background: "var(--bg-surface)" }} />;
}

const CATEGORY_LABEL: Record<string, string> = {
  equity: "Equity", debt: "Debt", hybrid: "Hybrid",
  index: "Index", elss: "ELSS", liquid: "Liquid",
};

export default function FamilyDetailClient({ id }: { id: string }) {
  const { scenario } = useScenario();
  const [detail, setDetail] = useState<FamilyDetail | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    setLoading(true);
    setError(null);
    api.family(scenario, id)
      .then(setDetail)
      .catch((e: Error) => setError(e.message))
      .finally(() => setLoading(false));
  }, [scenario, id]);

  if (loading) return (
    <div className="space-y-4">
      <Skeleton h="h-8" />
      <div className="grid grid-cols-4 gap-4">
        {[...Array(4)].map((_, i) => <Skeleton key={i} h="h-20" />)}
      </div>
      <Skeleton h="h-64" />
    </div>
  );

  if (error || !detail) return (
    <div className="rounded-xl p-6 text-center" style={{ background: "var(--bg-card)", border: "1px solid #ef4444" }}>
      <p className="text-sm font-semibold text-red-400">{error ?? "Family not found"}</p>
      <Link href="/clients" className="text-xs mt-2 block" style={{ color: "var(--gold)" }}>← Back to clients</Link>
    </div>
  );

  const { family, individuals, legal_entities, holdings, relationships, summary } = detail;
  const unrealizedPositive = summary.unrealized_gain >= 0;

  return (
    <div className="space-y-6">
      {/* Breadcrumb */}
      <div className="flex items-center gap-2">
        <Link href="/clients" className="flex items-center gap-1 text-sm hover:opacity-80 transition-opacity"
              style={{ color: "var(--text-secondary)" }}>
          <ArrowLeft size={14} /> Clients
        </Link>
        <span style={{ color: "var(--border)" }}>/</span>
        <span className="text-sm font-medium" style={{ color: "var(--text-primary)" }}>{family.name}</span>
      </div>

      {/* Header */}
      <div className="rounded-xl p-5" style={{ background: "var(--bg-card)", border: "1px solid var(--border)" }}>
        <div className="flex items-start justify-between">
          <div>
            <h1 className="text-lg font-bold" style={{ color: "var(--text-primary)" }}>{family.name}</h1>
            <p className="text-sm mt-0.5" style={{ color: "var(--text-secondary)" }}>
              {family.primary_contact} · {family.city} · {family.industry}
            </p>
            <p className="text-xs mt-1" style={{ color: "var(--text-secondary)" }}>
              Advisor: <span style={{ color: "var(--text-primary)" }}>{family.advisor}</span> ·
              Onboarded: <span style={{ color: "var(--text-primary)" }}>{formatDate(family.onboarded_at)}</span>
            </p>
          </div>
          <div className="flex items-center gap-2">
            <Link
              href={`/graph/${scenario}_${id}`}
              className="flex items-center gap-1.5 px-3 py-1.5 rounded-lg text-xs font-medium transition-opacity hover:opacity-80"
              style={{ background: "var(--gold-dim)", color: "var(--gold)", border: "1px solid rgba(240,180,41,0.3)" }}
            >
              <Network size={12} />
              Knowledge Graph
            </Link>
            <span className={`text-xs px-2.5 py-1 rounded-full font-medium border ${badgeForRisk(family.risk_profile)}`}>
              {family.risk_profile}
            </span>
          </div>
        </div>
      </div>

      {/* Summary stats */}
      <div className="grid grid-cols-2 lg:grid-cols-4 gap-4">
        <div className="rounded-xl p-4" style={{ background: "var(--bg-card)", border: "1px solid var(--border)" }}>
          <p className="text-xs mb-1" style={{ color: "var(--text-secondary)" }}>Current Value</p>
          <p className="text-xl font-bold text-gold-gradient">{formatCr(summary.total_current)}</p>
        </div>
        <div className="rounded-xl p-4" style={{ background: "var(--bg-card)", border: "1px solid var(--border)" }}>
          <p className="text-xs mb-1" style={{ color: "var(--text-secondary)" }}>Invested</p>
          <p className="text-xl font-bold" style={{ color: "var(--text-primary)" }}>{formatCr(summary.total_invested)}</p>
        </div>
        <div className="rounded-xl p-4" style={{ background: "var(--bg-card)", border: "1px solid var(--border)" }}>
          <p className="text-xs mb-1" style={{ color: "var(--text-secondary)" }}>Unrealised P&amp;L</p>
          <p className="text-xl font-bold" style={{ color: unrealizedPositive ? "#22c55e" : "#ef4444" }}>
            {unrealizedPositive ? "+" : ""}{formatCr(summary.unrealized_gain)}
          </p>
          <p className="text-xs" style={{ color: unrealizedPositive ? "#22c55e" : "#ef4444" }}>
            {unrealizedPositive ? "+" : ""}{summary.unrealized_pct}%
          </p>
        </div>
        <div className="rounded-xl p-4" style={{ background: "var(--bg-card)", border: "1px solid var(--border)" }}>
          <p className="text-xs mb-1" style={{ color: "var(--text-secondary)" }}>Active SIPs</p>
          <p className="text-xl font-bold" style={{ color: "var(--text-primary)" }}>{summary.sip_count}</p>
          {summary.monthly_sip > 0 && (
            <p className="text-xs" style={{ color: "var(--text-secondary)" }}>₹{summary.monthly_sip.toFixed(2)}L/mo</p>
          )}
        </div>
      </div>

      {/* Members & Entities */}
      {(individuals.length > 0 || legal_entities.length > 0) && (
        <div className="rounded-xl p-4" style={{ background: "var(--bg-card)", border: "1px solid var(--border)" }}>
          <h3 className="text-sm font-semibold mb-3" style={{ color: "var(--text-secondary)" }}>Family Members & Entities</h3>
          <div className="flex flex-wrap gap-2">
            {individuals.map((ind) => (
              <div key={ind.id} className="flex items-center gap-2 px-3 py-2 rounded-lg"
                   style={{ background: "var(--bg-surface)", border: "1px solid var(--border)" }}>
                <User size={12} style={{ color: "var(--gold)" }} />
                <div>
                  <p className="text-xs font-medium" style={{ color: "var(--text-primary)" }}>{ind.name}</p>
                  <p className="text-[10px]" style={{ color: "var(--text-secondary)" }}>{ind.relation} · {ind.age}y</p>
                </div>
              </div>
            ))}
            {legal_entities.map((e) => (
              <div key={e.id} className="flex items-center gap-2 px-3 py-2 rounded-lg"
                   style={{ background: "var(--bg-surface)", border: "1px solid var(--border)" }}>
                <Building2 size={12} style={{ color: "#3b82f6" }} />
                <div>
                  <p className="text-xs font-medium" style={{ color: "var(--text-primary)" }}>{e.name}</p>
                  <p className="text-[10px]" style={{ color: "var(--text-secondary)" }}>{e.entity_type}</p>
                </div>
              </div>
            ))}
          </div>
          {relationships.length > 0 && (
            <div className="mt-3 flex flex-wrap gap-1.5">
              {relationships.map((r, i) => (
                <span key={i} className="text-[10px] px-2 py-0.5 rounded-full"
                      style={{ background: "var(--gold-dim)", color: "var(--gold)", border: "1px solid rgba(240,180,41,0.2)" }}>
                  {r.edge_type.replace(/_/g, " ")}
                </span>
              ))}
            </div>
          )}
        </div>
      )}

      {/* Holdings table */}
      <div className="rounded-xl overflow-hidden" style={{ background: "var(--bg-card)", border: "1px solid var(--border)" }}>
        <div className="px-5 py-3 border-b" style={{ borderColor: "var(--border)" }}>
          <h3 className="text-sm font-semibold" style={{ color: "var(--text-secondary)" }}>
            Holdings ({holdings.length})
          </h3>
        </div>
        <div className="overflow-x-auto">
          <table className="w-full text-sm">
            <thead>
              <tr className="border-b" style={{ borderColor: "var(--border)" }}>
                {["Scheme", "Holder", "Category", "Invested", "Current Value", "Gain", "XIRR", "Since"].map(h => (
                  <th key={h} className="text-left px-4 py-2.5 text-xs font-medium uppercase tracking-wider"
                      style={{ color: "var(--text-secondary)" }}>{h}</th>
                ))}
              </tr>
            </thead>
            <tbody>
              {holdings.map((h) => {
                const gain = h.current_value - h.invested_amount;
                const gainPct = h.invested_amount > 0 ? (gain / h.invested_amount) * 100 : 0;
                return (
                  <tr key={h.id} className="border-b hover:bg-[var(--bg-surface)] transition-colors"
                      style={{ borderColor: "rgba(30,51,82,0.5)" }}>
                    <td className="px-4 py-3">
                      <p className="font-medium" style={{ color: "var(--text-primary)" }}>{h.scheme_name}</p>
                      <p className="text-xs" style={{ color: "var(--text-secondary)" }}>
                        {h.units.toLocaleString("en-IN", { maximumFractionDigits: 2 })} units @ ₹{h.nav}
                      </p>
                    </td>
                    <td className="px-4 py-3 text-xs" style={{ color: "var(--text-secondary)" }}>
                      {h.holder_name}
                      {h.holder_type === "legal_entity" && (
                        <span className="ml-1 text-[10px] px-1.5 py-0.5 rounded"
                              style={{ background: "rgba(59,130,246,0.15)", color: "#93c5fd" }}>entity</span>
                      )}
                    </td>
                    <td className="px-4 py-3">
                      <span className={`text-xs px-2 py-0.5 rounded-full font-medium border ${badgeForCategory(h.scheme_category)}`}>
                        {CATEGORY_LABEL[h.scheme_category] ?? h.scheme_category}
                      </span>
                    </td>
                    <td className="px-4 py-3 text-xs" style={{ color: "var(--text-secondary)" }}>{formatCr(h.invested_amount)}</td>
                    <td className="px-4 py-3 text-xs font-medium" style={{ color: "var(--gold)" }}>{formatCr(h.current_value)}</td>
                    <td className="px-4 py-3 text-xs font-medium" style={{ color: gain >= 0 ? "#22c55e" : "#ef4444" }}>
                      {gain >= 0 ? "+" : ""}{formatCr(gain)}
                      <span className="ml-1 opacity-70">({gainPct >= 0 ? "+" : ""}{gainPct.toFixed(1)}%)</span>
                    </td>
                    <td className="px-4 py-3 text-xs font-semibold"
                        style={{ color: h.xirr >= 15 ? "#22c55e" : h.xirr >= 10 ? "var(--text-primary)" : "#ef4444" }}>
                      {formatPercent(h.xirr)}
                    </td>
                    <td className="px-4 py-3 text-xs" style={{ color: "var(--text-secondary)" }}>
                      {formatDate(h.since)}
                      {h.sip_amount > 0 && (
                        <span className="ml-1.5 text-[10px] px-1.5 py-0.5 rounded"
                              style={{ background: "rgba(34,197,94,0.12)", color: "#22c55e" }}>
                          SIP ₹{(h.sip_amount / 1000).toFixed(0)}K
                        </span>
                      )}
                    </td>
                  </tr>
                );
              })}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
}
