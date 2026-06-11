'use client';

import { useEffect, useState, useCallback } from 'react';
import Link from 'next/link';
import { Sparkles, TrendingUp, Settings, Shield, UserPlus, RefreshCw, AlertCircle, Info } from 'lucide-react';
import { useScenario } from '@/lib/context/ScenarioContext';

const BASE = process.env.NEXT_PUBLIC_API_URL ?? 'http://localhost:8000';

function authHeaders(): HeadersInit {
  try {
    const token = typeof window !== 'undefined' ? localStorage.getItem('alpha_token') : null;
    if (token) return { Authorization: `Bearer ${token}` };
  } catch { /* no-op */ }
  return {};
}

interface AgentEventItem {
  id: number;
  created_at: string;
  scenario: string;
  agent_name: string;
  event_type: string;
  title: string;
  description: string;
  severity: string;
  family_id: string | null;
  family_name: string | null;
  proposal_id: number | null;
}

const AGENTS = [
  {
    name: 'Insights Agent',
    Icon: Sparkles,
    color: '#f0b429',
    bg: 'rgba(240,180,41,0.12)',
    border: 'rgba(240,180,41,0.25)',
    description: 'Answers leadership & RM questions using live portfolio data',
  },
  {
    name: 'Advisory Agent',
    Icon: TrendingUp,
    color: '#3b82f6',
    bg: 'rgba(59,130,246,0.1)',
    border: 'rgba(59,130,246,0.25)',
    description: 'Detects drift, generates rebalancing and SIP step-up proposals',
  },
  {
    name: 'Operations Agent',
    Icon: Settings,
    color: '#22c55e',
    bg: 'rgba(34,197,94,0.1)',
    border: 'rgba(34,197,94,0.25)',
    description: 'Reconciles data feeds, monitors SIP mandates and FD maturities',
  },
  {
    name: 'Compliance Agent',
    Icon: Shield,
    color: '#a855f7',
    bg: 'rgba(168,85,247,0.1)',
    border: 'rgba(168,85,247,0.25)',
    description: 'Monitors KYC expiry, AML flags, and suitability requirements',
  },
  {
    name: 'Onboarding Agent',
    Icon: UserPlus,
    color: '#f97316',
    bg: 'rgba(249,115,22,0.1)',
    border: 'rgba(249,115,22,0.25)',
    description: 'Guides new client onboarding through PAN, DigiLocker, and risk profiling',
  },
] as const;

const SEV_COLORS: Record<string, string> = {
  critical: '#ef4444',
  warning: '#f59e0b',
  info: '#3b82f6',
};

function SeverityDot({ severity }: { severity: string }) {
  return (
    <span
      className="w-2 h-2 rounded-full flex-shrink-0 mt-0.5"
      style={{ background: SEV_COLORS[severity] ?? '#3b82f6' }}
    />
  );
}

function AgentBadge({ name }: { name: string }) {
  const agent = AGENTS.find(a => a.name === name);
  if (!agent) return <span className="text-[10px]">{name}</span>;
  return (
    <span
      className="text-[10px] px-1.5 py-0.5 rounded font-medium flex-shrink-0"
      style={{ background: agent.bg, color: agent.color, border: `1px solid ${agent.border}` }}
    >
      {name}
    </span>
  );
}

function timeAgo(iso: string): string {
  try {
    const diff = Date.now() - new Date(iso).getTime();
    const mins = Math.floor(diff / 60000);
    if (mins < 1) return 'just now';
    if (mins < 60) return `${mins}m ago`;
    const hours = Math.floor(mins / 60);
    if (hours < 24) return `${hours}h ago`;
    return `${Math.floor(hours / 24)}d ago`;
  } catch {
    return '';
  }
}

export default function AgentsPage() {
  const { scenario } = useScenario();
  const [events, setEvents] = useState<AgentEventItem[]>([]);
  const [pendingCount, setPendingCount] = useState(0);
  const [loading, setLoading] = useState(true);
  const [running, setRunning] = useState(false);
  const [runResult, setRunResult] = useState<string | null>(null);

  const fetchData = useCallback(async () => {
    try {
      const [evtRes, propRes] = await Promise.all([
        fetch(`${BASE}/api/agents/events?scenario=${scenario}&limit=30`, { headers: authHeaders() }),
        fetch(`${BASE}/api/agents/proposals?scenario=${scenario}&status=pending`, { headers: authHeaders() }),
      ]);
      if (evtRes.ok) setEvents(await evtRes.json());
      if (propRes.ok) {
        const proposals = await propRes.json();
        setPendingCount(Array.isArray(proposals) ? proposals.length : 0);
      }
    } finally {
      setLoading(false);
    }
  }, [scenario]);

  useEffect(() => {
    setLoading(true);
    fetchData();
    const id = setInterval(fetchData, 30000);
    return () => clearInterval(id);
  }, [fetchData]);

  const runDetectors = async () => {
    setRunning(true);
    setRunResult(null);
    try {
      const res = await fetch(`${BASE}/api/agents/run-detectors?scenario=${scenario}`, {
        method: 'POST',
        headers: authHeaders(),
      });
      if (res.ok) {
        const data = await res.json();
        setRunResult(`+${data.events_created} events, +${data.proposals_created} proposals`);
        setTimeout(fetchData, 600);
      }
    } finally {
      setRunning(false);
    }
  };

  const activeNames = new Set(events.slice(0, 10).map(e => e.agent_name));

  return (
    <div className="max-w-[1200px] mx-auto space-y-6">
      {/* Agent cards */}
      <div className="grid grid-cols-5 gap-3">
        {AGENTS.map(agent => {
          const { Icon } = agent;
          const isActive = activeNames.has(agent.name);
          return (
            <div
              key={agent.name}
              className="rounded-xl p-4"
              style={{ background: 'var(--bg-card)', border: `1px solid ${agent.border}` }}
            >
              <div className="flex items-center justify-between mb-3">
                <div
                  className="w-8 h-8 rounded-lg flex items-center justify-center"
                  style={{ background: agent.bg }}
                >
                  <Icon size={15} style={{ color: agent.color }} />
                </div>
                <span
                  className="flex items-center gap-1 text-[10px] font-medium"
                  style={{ color: isActive ? '#22c55e' : 'var(--text-muted)' }}
                >
                  <span
                    className="w-1.5 h-1.5 rounded-full"
                    style={{ background: isActive ? '#22c55e' : 'var(--border)' }}
                  />
                  {isActive ? 'Active' : 'Idle'}
                </span>
              </div>
              <p className="text-xs font-semibold mb-1" style={{ color: 'var(--text-primary)' }}>
                {agent.name}
              </p>
              <p className="text-[10px] leading-relaxed" style={{ color: 'var(--text-muted)' }}>
                {agent.description}
              </p>
            </div>
          );
        })}
      </div>

      {/* Pending proposals banner */}
      {pendingCount > 0 && (
        <Link href="/approvals">
          <div
            className="rounded-xl px-5 py-3 flex items-center justify-between cursor-pointer hover:opacity-90 transition-opacity"
            style={{ background: 'rgba(245,158,11,0.1)', border: '1px solid rgba(245,158,11,0.35)' }}
          >
            <div className="flex items-center gap-2">
              <AlertCircle size={14} style={{ color: '#f59e0b' }} />
              <span className="text-sm font-medium" style={{ color: '#f59e0b' }}>
                {pendingCount} proposal{pendingCount !== 1 ? 's' : ''} awaiting RM approval
              </span>
            </div>
            <span className="text-xs" style={{ color: '#f59e0b' }}>Go to Approvals →</span>
          </div>
        </Link>
      )}

      {/* Feed header */}
      <div className="flex items-center justify-between">
        <div>
          <h2 className="text-sm font-semibold" style={{ color: 'var(--text-primary)' }}>Live Agent Activity</h2>
          <p className="text-xs" style={{ color: 'var(--text-muted)' }}>
            Auto-refreshes every 30s · {events.length} events
          </p>
        </div>
        <div className="flex items-center gap-2">
          {runResult && (
            <span className="text-xs" style={{ color: '#22c55e' }}>{runResult}</span>
          )}
          <button
            onClick={runDetectors}
            disabled={running}
            className="flex items-center gap-1.5 px-3 py-1.5 rounded-lg text-xs font-medium transition-opacity hover:opacity-80 disabled:opacity-50"
            style={{ background: 'var(--gold-dim)', color: 'var(--gold)', border: '1px solid rgba(240,180,41,0.3)' }}
          >
            <RefreshCw size={12} className={running ? 'animate-spin' : ''} />
            Run Detectors
          </button>
        </div>
      </div>

      {/* Feed */}
      <div
        className="rounded-xl overflow-hidden"
        style={{ background: 'var(--bg-card)', border: '1px solid var(--border)' }}
      >
        {loading ? (
          <div className="p-8 text-center text-sm" style={{ color: 'var(--text-muted)' }}>Loading…</div>
        ) : events.length === 0 ? (
          <div className="p-10 text-center">
            <Info size={20} className="mx-auto mb-2" style={{ color: 'var(--text-muted)' }} />
            <p className="text-sm" style={{ color: 'var(--text-muted)' }}>No events yet for this scenario.</p>
            <p className="text-xs mt-1" style={{ color: 'var(--text-muted)' }}>
              Click &quot;Run Detectors&quot; to trigger agent analysis.
            </p>
          </div>
        ) : (
          <div className="divide-y" style={{ borderColor: 'var(--border)' }}>
            {events.map(evt => (
              <div
                key={evt.id}
                className="px-5 py-3 flex items-start gap-3 hover:bg-[var(--bg-surface)] transition-colors"
              >
                <SeverityDot severity={evt.severity} />
                <div className="flex-1 min-w-0">
                  <div className="flex items-center gap-2 flex-wrap mb-0.5">
                    <AgentBadge name={evt.agent_name} />
                    <span
                      className="text-xs font-medium truncate"
                      style={{ color: 'var(--text-primary)' }}
                    >
                      {evt.title}
                    </span>
                  </div>
                  <p className="text-xs" style={{ color: 'var(--text-secondary)' }}>
                    {evt.description}
                  </p>
                  <div className="flex items-center gap-3 mt-1">
                    {evt.family_name && (
                      <span className="text-[10px]" style={{ color: 'var(--text-muted)' }}>
                        {evt.family_name}
                      </span>
                    )}
                    <span className="text-[10px]" style={{ color: 'var(--text-muted)' }}>
                      {timeAgo(evt.created_at)}
                    </span>
                    {evt.proposal_id && (
                      <Link
                        href="/approvals"
                        className="text-[10px] hover:underline"
                        style={{ color: 'var(--gold)' }}
                      >
                        View proposal →
                      </Link>
                    )}
                  </div>
                </div>
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  );
}
