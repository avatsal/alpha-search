'use client';

import { useEffect, useState, useCallback } from 'react';
import { CheckCircle2, XCircle, ChevronDown, ChevronUp, X, MessageSquare } from 'lucide-react';
import { useScenario } from '@/lib/context/ScenarioContext';

const BASE = process.env.NEXT_PUBLIC_API_URL ?? 'http://localhost:8000';

function authHeaders(): HeadersInit {
  try {
    const token = typeof window !== 'undefined' ? localStorage.getItem('alpha_token') : null;
    if (token) return { Authorization: `Bearer ${token}` };
  } catch { /* no-op */ }
  return {};
}

interface SuitabilityCheckItem {
  id: number;
  proposal_id: number;
  check_name: string;
  passed: boolean;
  detail: string;
}

interface ProposalItem {
  id: number;
  created_at: string;
  scenario: string;
  family_id: string;
  family_name: string;
  agent_name: string;
  proposal_type: string;
  title: string;
  rationale: string;
  evidence: { ref: string; detail: string }[];
  before_allocation: Record<string, number>;
  after_allocation: Record<string, number>;
  estimated_impact: string;
  suitability_passed: boolean;
  suitability_score: string;
  status: string;
  approved_by: string | null;
  approved_at: string | null;
  client_message_preview: string | null;
  suitability_checks: SuitabilityCheckItem[];
}

const ALLOC_COLORS: Record<string, string> = {
  equity: '#3b82f6',
  debt: '#22c55e',
  hybrid: '#f59e0b',
};

function StatusBadge({ status }: { status: string }) {
  const cfg: Record<string, { label: string; bg: string; color: string }> = {
    pending: { label: 'Pending', bg: 'rgba(245,158,11,0.15)', color: '#f59e0b' },
    approved: { label: 'Approved', bg: 'rgba(34,197,94,0.12)', color: '#22c55e' },
    rejected: { label: 'Rejected', bg: 'rgba(239,68,68,0.12)', color: '#ef4444' },
    executed: { label: 'Executed', bg: 'rgba(168,85,247,0.12)', color: '#a855f7' },
  };
  const c = cfg[status] ?? cfg.pending;
  return (
    <span
      className="text-[11px] px-2 py-0.5 rounded-full font-semibold"
      style={{ background: c.bg, color: c.color }}
    >
      {c.label}
    </span>
  );
}

function AllocationBar({ allocation, label }: { allocation: Record<string, number>; label: string }) {
  const entries = Object.entries(allocation).filter(([, v]) => v > 0);
  return (
    <div>
      <p className="text-[10px] mb-1.5 font-semibold uppercase tracking-wider" style={{ color: 'var(--text-muted)' }}>
        {label}
      </p>
      <div className="flex rounded-md overflow-hidden h-6 gap-px">
        {entries.map(([k, v]) => (
          <div
            key={k}
            className="flex items-center justify-center text-[9px] font-bold text-white"
            style={{ width: `${v}%`, background: ALLOC_COLORS[k] ?? '#888', minWidth: 20 }}
          >
            {v}%
          </div>
        ))}
      </div>
      <div className="flex gap-3 mt-1.5">
        {entries.map(([k, v]) => (
          <span key={k} className="flex items-center gap-1 text-[10px]" style={{ color: 'var(--text-muted)' }}>
            <span className="inline-block w-2 h-2 rounded-sm" style={{ background: ALLOC_COLORS[k] ?? '#888' }} />
            {k.charAt(0).toUpperCase() + k.slice(1)} {v}%
          </span>
        ))}
      </div>
    </div>
  );
}

function WhatsAppModal({ message, onClose }: { message: string; onClose: () => void }) {
  return (
    <div
      className="fixed inset-0 z-50 flex items-center justify-center"
      style={{ background: 'rgba(0,0,0,0.75)' }}
      onClick={onClose}
    >
      <div
        className="rounded-2xl p-6 max-w-sm w-full mx-4 space-y-4"
        style={{ background: 'var(--bg-card)', border: '1px solid var(--border)' }}
        onClick={e => e.stopPropagation()}
      >
        <div className="flex items-center justify-between">
          <div className="flex items-center gap-2">
            <MessageSquare size={16} style={{ color: '#22c55e' }} />
            <span className="text-sm font-semibold" style={{ color: 'var(--text-primary)' }}>
              Client Notification Preview
            </span>
          </div>
          <button onClick={onClose} className="p-1 rounded hover:opacity-70">
            <X size={16} style={{ color: 'var(--text-muted)' }} />
          </button>
        </div>

        {/* WhatsApp phone frame */}
        <div
          className="rounded-xl p-4"
          style={{ background: '#0a1628', border: '1px solid rgba(34,197,94,0.2)' }}
        >
          <div
            className="flex items-center gap-2 mb-3 pb-2 border-b"
            style={{ borderColor: 'rgba(34,197,94,0.15)' }}
          >
            <div className="w-6 h-6 rounded-full bg-green-500 flex items-center justify-center text-[10px] font-bold text-white">
              W
            </div>
            <span className="text-xs font-medium" style={{ color: '#22c55e' }}>
              WhatsApp · Alpha Wealth
            </span>
          </div>
          <div
            className="rounded-lg p-3 text-xs leading-relaxed"
            style={{ background: 'rgba(34,197,94,0.08)', color: 'var(--text-primary)' }}
          >
            {message}
          </div>
          <p className="text-[10px] mt-2 text-right" style={{ color: 'var(--text-muted)' }}>
            Simulated delivery · Just now
          </p>
        </div>

        <div className="flex items-center gap-1.5">
          <CheckCircle2 size={12} style={{ color: '#22c55e' }} />
          <span className="text-xs" style={{ color: '#22c55e' }}>
            Proposal approved and execution simulated
          </span>
        </div>

        <button
          onClick={onClose}
          className="w-full py-2 rounded-lg text-sm font-medium hover:opacity-80 transition-opacity"
          style={{ background: 'var(--gold-dim)', color: 'var(--gold)', border: '1px solid rgba(240,180,41,0.3)' }}
        >
          Close
        </button>
      </div>
    </div>
  );
}

function ProposalCard({
  proposal,
  onUpdate,
}: {
  proposal: ProposalItem;
  onUpdate: (p: ProposalItem) => void;
}) {
  const [showChecks, setShowChecks] = useState(false);
  const [approving, setApproving] = useState(false);
  const [rejecting, setRejecting] = useState(false);
  const [whatsappMsg, setWhatsappMsg] = useState<string | null>(null);

  const approve = async () => {
    setApproving(true);
    try {
      const res = await fetch(`${BASE}/api/agents/proposals/${proposal.id}/approve`, {
        method: 'POST',
        headers: { ...authHeaders(), 'Content-Type': 'application/json' },
        body: JSON.stringify({ approved_by: 'Senior RM' }),
      });
      if (res.ok) {
        const updated: ProposalItem = await res.json();
        onUpdate(updated);
        if (updated.client_message_preview) setWhatsappMsg(updated.client_message_preview);
      }
    } finally {
      setApproving(false);
    }
  };

  const reject = async () => {
    setRejecting(true);
    try {
      const res = await fetch(`${BASE}/api/agents/proposals/${proposal.id}/reject`, {
        method: 'POST',
        headers: { ...authHeaders(), 'Content-Type': 'application/json' },
        body: JSON.stringify({ reason: 'Rejected by RM' }),
      });
      if (res.ok) onUpdate(await res.json());
    } finally {
      setRejecting(false);
    }
  };

  return (
    <>
      {whatsappMsg && <WhatsAppModal message={whatsappMsg} onClose={() => setWhatsappMsg(null)} />}

      <div
        className="rounded-xl p-5 space-y-4"
        style={{ background: 'var(--bg-card)', border: '1px solid var(--border)' }}
      >
        {/* Header row */}
        <div className="flex items-start justify-between gap-3">
          <div className="flex-1 min-w-0">
            <div className="flex items-center gap-2 flex-wrap mb-1.5">
              <StatusBadge status={proposal.status} />
              <span
                className="text-[10px] px-1.5 py-0.5 rounded font-medium"
                style={{ background: 'rgba(59,130,246,0.1)', color: '#3b82f6' }}
              >
                {proposal.agent_name}
              </span>
              <span className="text-[10px]" style={{ color: 'var(--text-muted)' }}>
                {proposal.family_name}
              </span>
              <span className="text-[10px] capitalize" style={{ color: 'var(--text-muted)' }}>
                · {proposal.proposal_type.replace(/_/g, ' ')}
              </span>
            </div>
            <h3 className="text-sm font-semibold" style={{ color: 'var(--text-primary)' }}>
              {proposal.title}
            </h3>
          </div>
        </div>

        {/* Allocation bars */}
        <div className="grid grid-cols-2 gap-5">
          <AllocationBar allocation={proposal.before_allocation} label="Before" />
          <AllocationBar allocation={proposal.after_allocation} label="After" />
        </div>

        {/* Rationale */}
        <p className="text-xs leading-relaxed" style={{ color: 'var(--text-secondary)' }}>
          {proposal.rationale}
        </p>

        {/* Estimated impact */}
        <div
          className="rounded-lg px-3 py-2.5"
          style={{ background: 'rgba(240,180,41,0.06)', border: '1px solid rgba(240,180,41,0.15)' }}
        >
          <p className="text-[10px] font-semibold uppercase tracking-wider mb-0.5" style={{ color: 'var(--gold)' }}>
            Estimated Impact
          </p>
          <p className="text-xs" style={{ color: 'var(--text-primary)' }}>{proposal.estimated_impact}</p>
        </div>

        {/* Evidence */}
        {proposal.evidence.length > 0 && (
          <div className="space-y-1">
            <p
              className="text-[10px] font-semibold uppercase tracking-wider"
              style={{ color: 'var(--text-muted)' }}
            >
              Evidence
            </p>
            {proposal.evidence.map((e, i) => (
              <div key={i} className="flex items-start gap-2 text-xs">
                <span className="font-semibold flex-shrink-0" style={{ color: 'var(--gold)' }}>
                  {e.ref}:
                </span>
                <span style={{ color: 'var(--text-secondary)' }}>{e.detail}</span>
              </div>
            ))}
          </div>
        )}

        {/* Suitability gate */}
        <div>
          <button
            onClick={() => setShowChecks(v => !v)}
            className="flex items-center gap-2 w-full text-left"
          >
            <div
              className="flex items-center gap-2 flex-1 rounded-lg px-3 py-2"
              style={{
                background: proposal.suitability_passed
                  ? 'rgba(34,197,94,0.08)'
                  : 'rgba(239,68,68,0.08)',
                border: `1px solid ${proposal.suitability_passed
                  ? 'rgba(34,197,94,0.25)'
                  : 'rgba(239,68,68,0.25)'}`,
              }}
            >
              {proposal.suitability_passed
                ? <CheckCircle2 size={13} style={{ color: '#22c55e' }} />
                : <XCircle size={13} style={{ color: '#ef4444' }} />}
              <span
                className="text-xs font-semibold"
                style={{ color: proposal.suitability_passed ? '#22c55e' : '#ef4444' }}
              >
                Suitability: {proposal.suitability_passed ? 'PASS' : 'FAIL'} ({proposal.suitability_score} checks)
              </span>
            </div>
            {showChecks
              ? <ChevronUp size={14} style={{ color: 'var(--text-muted)' }} />
              : <ChevronDown size={14} style={{ color: 'var(--text-muted)' }} />}
          </button>

          {showChecks && proposal.suitability_checks.length > 0 && (
            <div className="mt-2 space-y-1 pl-3">
              {proposal.suitability_checks.map(check => (
                <div key={check.id} className="flex items-start gap-2 text-xs py-0.5">
                  {check.passed
                    ? <CheckCircle2 size={11} style={{ color: '#22c55e', marginTop: 1 }} />
                    : <XCircle size={11} style={{ color: '#ef4444', marginTop: 1 }} />}
                  <div>
                    <span className="font-medium" style={{ color: 'var(--text-primary)' }}>
                      {check.check_name}
                    </span>
                    <span className="ml-2" style={{ color: 'var(--text-secondary)' }}>
                      {check.detail}
                    </span>
                  </div>
                </div>
              ))}
            </div>
          )}
        </div>

        {/* Actions / status */}
        {proposal.status === 'pending' && (
          <div className="flex items-center gap-2 pt-1 border-t" style={{ borderColor: 'var(--border)' }}>
            <button
              onClick={approve}
              disabled={approving}
              className="flex items-center gap-1.5 px-4 py-2 rounded-lg text-xs font-semibold transition-opacity hover:opacity-80 disabled:opacity-50"
              style={{
                background: 'rgba(34,197,94,0.15)',
                color: '#22c55e',
                border: '1px solid rgba(34,197,94,0.35)',
              }}
            >
              <CheckCircle2 size={12} />
              {approving ? 'Approving…' : 'Approve'}
            </button>
            <button
              onClick={reject}
              disabled={rejecting}
              className="flex items-center gap-1.5 px-4 py-2 rounded-lg text-xs font-semibold transition-opacity hover:opacity-80 disabled:opacity-50"
              style={{
                background: 'rgba(239,68,68,0.1)',
                color: '#ef4444',
                border: '1px solid rgba(239,68,68,0.25)',
              }}
            >
              <XCircle size={12} />
              {rejecting ? 'Rejecting…' : 'Reject'}
            </button>
          </div>
        )}

        {proposal.status === 'approved' && (
          <p className="text-xs pt-1 border-t" style={{ borderColor: 'var(--border)', color: 'var(--text-muted)' }}>
            Approved by {proposal.approved_by} · Execution simulated · Client notification sent
          </p>
        )}

        {proposal.status === 'rejected' && (
          <p className="text-xs pt-1 border-t" style={{ borderColor: 'var(--border)', color: '#ef4444' }}>
            Rejected
          </p>
        )}
      </div>
    </>
  );
}

export default function ApprovalsPage() {
  const { scenario } = useScenario();
  const [proposals, setProposals] = useState<ProposalItem[]>([]);
  const [loading, setLoading] = useState(true);

  const fetchProposals = useCallback(async () => {
    try {
      const res = await fetch(`${BASE}/api/agents/proposals?scenario=${scenario}`, {
        headers: authHeaders(),
      });
      if (res.ok) setProposals(await res.json());
    } finally {
      setLoading(false);
    }
  }, [scenario]);

  useEffect(() => {
    setLoading(true);
    fetchProposals();
  }, [fetchProposals]);

  const updateProposal = (updated: ProposalItem) => {
    setProposals(prev => prev.map(p => (p.id === updated.id ? updated : p)));
  };

  const pending = proposals.filter(p => p.status === 'pending').length;
  const approved = proposals.filter(p => p.status === 'approved').length;

  return (
    <div className="max-w-[900px] mx-auto space-y-6">
      {/* Stats */}
      <div className="grid grid-cols-3 gap-4">
        {[
          { label: 'Pending Review', value: pending, color: '#f59e0b' },
          { label: 'Approved', value: approved, color: '#22c55e' },
          { label: 'Total Proposals', value: proposals.length, color: 'var(--text-primary)' },
        ].map(stat => (
          <div
            key={stat.label}
            className="rounded-xl p-4"
            style={{ background: 'var(--bg-card)', border: '1px solid var(--border)' }}
          >
            <p className="text-xs mb-1" style={{ color: 'var(--text-secondary)' }}>{stat.label}</p>
            <p className="text-2xl font-bold" style={{ color: stat.color }}>{stat.value}</p>
          </div>
        ))}
      </div>

      {/* Proposals */}
      {loading ? (
        <div className="text-center py-12 text-sm" style={{ color: 'var(--text-muted)' }}>
          Loading proposals…
        </div>
      ) : proposals.length === 0 ? (
        <div
          className="rounded-xl p-12 text-center"
          style={{ background: 'var(--bg-card)', border: '1px solid var(--border)' }}
        >
          <p className="text-sm" style={{ color: 'var(--text-muted)' }}>
            No proposals for this scenario yet.
          </p>
          <p className="text-xs mt-1" style={{ color: 'var(--text-muted)' }}>
            The Advisory Agent generates proposals when drift or opportunities are detected.
          </p>
        </div>
      ) : (
        <div className="space-y-4">
          {proposals.map(p => (
            <ProposalCard key={p.id} proposal={p} onUpdate={updateProposal} />
          ))}
        </div>
      )}
    </div>
  );
}
