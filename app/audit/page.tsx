'use client';

import { useState, useEffect } from 'react';
import { Shield, RefreshCw } from 'lucide-react';
import { useScenario } from '@/lib/context/ScenarioContext';

// ─── Types ────────────────────────────────────────────────────────────────────

interface AuditStats {
  total_interactions: number;
  avg_grounding_score: number;
  grounding_rate_display: string;
  tool_calls: number;
  governed_refusals: number;
  sessions_today: number;
}

interface AuditRecord {
  id: number;
  created_at: string;
  scenario: string;
  session_id: string;
  message_role: string;
  content_preview: string;
  tool_name: string | null;
  grounding_score: number | null;
  tokens_used: number | null;
}

// ─── Helpers ──────────────────────────────────────────────────────────────────

function roleColor(role: string): string {
  switch (role) {
    case 'user': return '#3b82f6';
    case 'assistant': return 'var(--gold)';
    case 'tool': return '#a78bfa';
    default: return 'var(--text-muted)';
  }
}

function roleBg(role: string): string {
  switch (role) {
    case 'user': return 'rgba(59,130,246,0.1)';
    case 'assistant': return 'rgba(240,180,41,0.1)';
    case 'tool': return 'rgba(167,139,250,0.1)';
    default: return 'var(--bg-surface)';
  }
}

function GroundingBar({ score }: { score: number | null }) {
  if (score == null) return <span style={{ color: 'var(--text-muted)', fontSize: 11 }}>—</span>;
  const pct = Math.round(score * 100);
  const color = pct >= 95 ? 'var(--success)' : pct >= 80 ? 'var(--gold)' : 'var(--danger)';
  return (
    <div className="flex items-center gap-2">
      <div className="flex-1 h-1.5 rounded-full overflow-hidden" style={{ background: 'var(--border)', minWidth: 48 }}>
        <div
          className="h-full rounded-full transition-all"
          style={{ width: `${pct}%`, background: color }}
        />
      </div>
      <span className="text-[11px] font-medium tabular-nums" style={{ color }}>{pct}%</span>
    </div>
  );
}

function StatChip({
  label,
  value,
  highlight,
}: {
  label: string;
  value: string | number;
  highlight?: boolean;
}) {
  return (
    <div
      className="rounded-xl px-5 py-4 flex flex-col gap-1"
      style={{
        background: 'var(--bg-card)',
        border: `1px solid ${highlight ? 'rgba(240,180,41,0.3)' : 'var(--border)'}`,
      }}
    >
      <div className="text-xs font-medium uppercase tracking-wide" style={{ color: 'var(--text-muted)' }}>
        {label}
      </div>
      <div className="text-2xl font-bold tabular-nums" style={{ color: highlight ? 'var(--gold)' : 'var(--text-primary)' }}>
        {value}
      </div>
    </div>
  );
}

// ─── Main page ────────────────────────────────────────────────────────────────

const SCENARIOS = ['', 'boutique', 'ultra_hni', 'growth_story', 'stressed'];

export default function AuditPage() {
  const { scenario: ctxScenario } = useScenario();
  const [stats, setStats] = useState<AuditStats | null>(null);
  const [records, setRecords] = useState<AuditRecord[]>([]);
  const [filterScenario, setFilterScenario] = useState<string>('');
  const [loadingStats, setLoadingStats] = useState(true);
  const [loadingRecords, setLoadingRecords] = useState(true);
  const [refreshTick, setRefreshTick] = useState(0);

  const API = process.env.NEXT_PUBLIC_API_URL ?? 'http://localhost:8000';
  const token = typeof window !== 'undefined' ? localStorage.getItem('alpha_token') : null;

  const headers: Record<string, string> = {
    'Content-Type': 'application/json',
    ...(token ? { Authorization: `Bearer ${token}` } : {}),
  };

  useEffect(() => {
    setLoadingStats(true);
    fetch(`${API}/api/audit/stats`, { headers })
      .then(r => r.json())
      .then(data => {
        setStats(data as AuditStats);
        setLoadingStats(false);
      })
      .catch(() => setLoadingStats(false));
  // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [refreshTick]);

  useEffect(() => {
    setLoadingRecords(true);
    const params = new URLSearchParams({ limit: '50' });
    if (filterScenario) params.set('scenario', filterScenario);
    fetch(`${API}/api/audit?${params.toString()}`, { headers })
      .then(r => r.json())
      .then(data => {
        setRecords(Array.isArray(data) ? (data as AuditRecord[]) : []);
        setLoadingRecords(false);
      })
      .catch(() => setLoadingRecords(false));
  // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [filterScenario, refreshTick]);

  const groundingGood = stats ? parseFloat(stats.grounding_rate_display) >= 95 : false;

  return (
    <div className="max-w-[1200px] mx-auto space-y-6">
      {/* ── Header ── */}
      <div className="flex items-center justify-between">
        <div className="flex items-center gap-3">
          <div
            className="w-9 h-9 rounded-xl flex items-center justify-center"
            style={{ background: 'var(--gold-dim)', border: '1px solid rgba(240,180,41,0.25)' }}
          >
            <Shield size={17} style={{ color: 'var(--gold)' }} />
          </div>
          <div>
            <h1 className="text-lg font-bold" style={{ color: 'var(--text-primary)' }}>AI Audit Log</h1>
            <p className="text-xs" style={{ color: 'var(--text-muted)' }}>
              Full traceability of every agent interaction
            </p>
          </div>
        </div>
        <button
          onClick={() => setRefreshTick(t => t + 1)}
          className="flex items-center gap-2 px-3 py-2 rounded-lg text-xs font-medium transition-all hover:opacity-80"
          style={{ background: 'var(--bg-card)', border: '1px solid var(--border)', color: 'var(--text-secondary)' }}
        >
          <RefreshCw size={13} />
          Refresh
        </button>
      </div>

      {/* ── Stats ── */}
      {loadingStats ? (
        <div className="grid grid-cols-5 gap-4">
          {Array.from({ length: 5 }).map((_, i) => (
            <div
              key={i}
              className="rounded-xl h-20 animate-pulse"
              style={{ background: 'var(--bg-card)', border: '1px solid var(--border)' }}
            />
          ))}
        </div>
      ) : stats ? (
        <div className="grid grid-cols-5 gap-4">
          <StatChip label="Total Interactions" value={stats.total_interactions} />
          <StatChip
            label="Grounding Rate"
            value={stats.grounding_rate_display}
            highlight={groundingGood}
          />
          <StatChip label="Tool Calls" value={stats.tool_calls} />
          <StatChip label="Governed Refusals" value={stats.governed_refusals} />
          <StatChip label="Sessions Today" value={stats.sessions_today} />
        </div>
      ) : (
        <div
          className="rounded-xl px-5 py-4 text-sm"
          style={{ background: 'var(--bg-card)', border: '1px solid var(--border)', color: 'var(--text-muted)' }}
        >
          Could not load stats. Ensure the backend is running.
        </div>
      )}

      {/* ── Filters ── */}
      <div className="flex items-center gap-3">
        <label className="text-xs font-medium" style={{ color: 'var(--text-muted)' }}>
          Filter by scenario:
        </label>
        <select
          value={filterScenario}
          onChange={e => setFilterScenario(e.target.value)}
          className="text-xs rounded-lg px-3 py-1.5 outline-none"
          style={{
            background: 'var(--bg-card)',
            border: '1px solid var(--border)',
            color: 'var(--text-primary)',
          }}
        >
          <option value="">All scenarios</option>
          {SCENARIOS.filter(Boolean).map(s => (
            <option key={s} value={s}>{s}</option>
          ))}
        </select>
      </div>

      {/* ── Table ── */}
      <div
        className="rounded-xl overflow-hidden"
        style={{ background: 'var(--bg-card)', border: '1px solid var(--border)' }}
      >
        {/* Table header */}
        <div
          className="grid text-[11px] font-semibold uppercase tracking-wide px-4 py-3 border-b"
          style={{
            borderColor: 'var(--border)',
            color: 'var(--text-muted)',
            gridTemplateColumns: '160px 80px 80px 100px 1fr 120px',
          }}
        >
          <span>Timestamp</span>
          <span>Scenario</span>
          <span>Role</span>
          <span>Tool</span>
          <span>Content Preview</span>
          <span>Grounding</span>
        </div>

        {/* Rows */}
        {loadingRecords ? (
          <div className="space-y-px">
            {Array.from({ length: 8 }).map((_, i) => (
              <div
                key={i}
                className="h-12 animate-pulse mx-4 my-1 rounded"
                style={{ background: 'var(--bg-surface)' }}
              />
            ))}
          </div>
        ) : records.length === 0 ? (
          <div className="px-5 py-10 text-center text-sm" style={{ color: 'var(--text-muted)' }}>
            No audit records found.
          </div>
        ) : (
          <div className="divide-y" style={{ borderColor: 'var(--border)' }}>
            {records.map(rec => (
              <div
                key={rec.id}
                className="grid items-center gap-2 px-4 py-3 hover:opacity-90 transition-opacity"
                style={{ gridTemplateColumns: '160px 80px 80px 100px 1fr 120px' }}
              >
                {/* Timestamp */}
                <div className="text-[11px] font-mono truncate" style={{ color: 'var(--text-muted)' }}>
                  {new Date(rec.created_at).toLocaleString('en-IN', {
                    dateStyle: 'short',
                    timeStyle: 'short',
                  })}
                </div>

                {/* Scenario */}
                <div className="text-[11px] truncate" style={{ color: 'var(--text-secondary)' }}>
                  {rec.scenario}
                </div>

                {/* Role */}
                <div>
                  <span
                    className="text-[10px] font-semibold px-2 py-0.5 rounded-full"
                    style={{ background: roleBg(rec.message_role), color: roleColor(rec.message_role) }}
                  >
                    {rec.message_role}
                  </span>
                </div>

                {/* Tool */}
                <div className="text-[11px] truncate" style={{ color: '#a78bfa' }}>
                  {rec.tool_name ?? '—'}
                </div>

                {/* Content preview */}
                <div className="text-[11px] truncate" style={{ color: 'var(--text-secondary)' }}>
                  {rec.content_preview || '—'}
                </div>

                {/* Grounding */}
                <GroundingBar score={rec.grounding_score} />
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  );
}
