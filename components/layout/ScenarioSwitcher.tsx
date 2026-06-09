"use client";
import { useEffect, useState } from "react";
import { useScenario } from "@/lib/context/ScenarioContext";
import { api, type ScenarioMeta } from "@/lib/api";

const BADGE_COLOR: Record<string, string> = {
  boutique: "bg-blue-500/20 text-blue-300 border-blue-500/30",
  ultra_hni: "bg-amber-500/20 text-amber-300 border-amber-500/30",
  growth_story: "bg-emerald-500/20 text-emerald-300 border-emerald-500/30",
  stressed: "bg-rose-500/20 text-rose-300 border-rose-500/30",
};

export default function ScenarioSwitcher() {
  const { scenario, setScenario } = useScenario();
  const [scenarios, setScenarios] = useState<ScenarioMeta[]>([]);
  const [open, setOpen] = useState(false);

  useEffect(() => {
    api.scenarios().then(setScenarios).catch(() => {});
  }, []);

  const active = scenarios.find((s) => s.id === scenario);

  return (
    <div className="relative">
      <button
        onClick={() => setOpen((p) => !p)}
        className="flex items-center gap-2 px-3 py-1.5 rounded-lg border border-[var(--border)] bg-[var(--bg-card)] hover:border-[var(--gold)]/40 transition-colors text-sm"
      >
        <span className={`inline-flex items-center px-2 py-0.5 rounded-full border text-xs font-medium ${BADGE_COLOR[scenario] ?? "bg-white/10 text-white/70 border-white/20"}`}>
          {active?.label ?? scenario}
        </span>
        <svg className={`w-3.5 h-3.5 text-[var(--text-secondary)] transition-transform ${open ? "rotate-180" : ""}`}
             fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2}>
          <path strokeLinecap="round" strokeLinejoin="round" d="M19 9l-7 7-7-7" />
        </svg>
      </button>

      {open && (
        <>
          <div className="fixed inset-0 z-30" onClick={() => setOpen(false)} />
          <div className="absolute right-0 top-full mt-2 z-40 w-80 rounded-xl border border-[var(--border)] bg-[var(--bg-surface)] shadow-xl shadow-black/40 overflow-hidden">
            <div className="px-4 py-2.5 border-b border-[var(--border)]">
              <p className="text-xs font-semibold text-[var(--text-secondary)] uppercase tracking-wider">Demo Scenario</p>
            </div>
            {scenarios.map((s) => (
              <button
                key={s.id}
                onClick={() => { setScenario(s.id); setOpen(false); }}
                className={`w-full text-left px-4 py-3 hover:bg-[var(--bg-card)] transition-colors border-b border-[var(--border)]/50 last:border-0 ${s.id === scenario ? "bg-[var(--gold-dim)]" : ""}`}
              >
                <div className="flex items-center justify-between mb-1">
                  <span className={`inline-flex items-center px-2 py-0.5 rounded-full border text-xs font-medium ${BADGE_COLOR[s.id] ?? "bg-white/10 text-white/70 border-white/20"}`}>
                    {s.label}
                  </span>
                  <span className="text-xs text-[var(--text-secondary)]">₹{s.total_aum >= 1000 ? `${(s.total_aum / 1000).toFixed(1)}K` : s.total_aum} Cr</span>
                </div>
                <p className="text-xs text-[var(--text-secondary)] truncate">{s.highlight}</p>
              </button>
            ))}
          </div>
        </>
      )}
    </div>
  );
}
