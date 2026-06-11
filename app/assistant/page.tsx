'use client';

import { useState, useRef, useEffect, useCallback } from 'react';
import { Send, Sparkles, Bot, User, Loader2, AlertCircle, ChevronRight, X, Shield } from 'lucide-react';
import { useScenario } from '@/lib/context/ScenarioContext';

// ─── Types ───────────────────────────────────────────────────────────────────

interface SourceRef {
  ref: number;
  id: string;
  type: string;
  label: string;
}

interface Message {
  role: 'user' | 'assistant';
  content: string;
  toolsUsed?: string[];
  loading?: boolean;
  sources?: SourceRef[];
  groundingScore?: number | null;
  groundingChecked?: number;
  governedRefusal?: { message: string; route_to: string } | null;
}

const SUGGESTED = [
  'What is our total AUM and how has it trended this year?',
  'Which family has the highest equity allocation?',
  'Show me revenue breakdown by advisor',
  'What are the top 5 schemes by AUM across all families?',
  'How are net flows looking — any redemption risk?',
  'Give me a complete portfolio summary for the Agarwal family',
  'Which families have aggressive risk profiles?',
  'What is the average XIRR across all client portfolios?',
];

// ─── Source chip + drawer ────────────────────────────────────────────────────

function SourceChip({ refNum, onClick }: { refNum: number; onClick: () => void }) {
  return (
    <button
      onClick={onClick}
      className="inline-flex items-center justify-center align-middle mx-0.5 rounded px-1 text-[10px] font-bold leading-none transition-all hover:opacity-80 cursor-pointer"
      style={{
        border: '1px solid var(--gold)',
        color: 'var(--gold)',
        background: 'var(--gold-dim)',
        minWidth: 20,
        height: 16,
        verticalAlign: 'middle',
      }}
      title={`Source ref ${refNum}`}
    >
      {refNum}
    </button>
  );
}

function renderWithSources(text: string, sources: SourceRef[], onSourceClick: (ref: number) => void) {
  if (!sources.length) return <span>{text}</span>;
  const parts = text.split(/(\[S:\d+\])/g);
  return (
    <>
      {parts.map((part, i) => {
        const match = part.match(/\[S:(\d+)\]/);
        if (match) {
          const refNum = parseInt(match[1], 10);
          return (
            <SourceChip
              key={i}
              refNum={refNum}
              onClick={() => onSourceClick(refNum)}
            />
          );
        }
        return <span key={i}>{part}</span>;
      })}
    </>
  );
}

interface DrawerProps {
  sources: SourceRef[];
  highlightRef?: number | null;
  onClose: () => void;
}

function SourceDrawer({ sources, highlightRef, onClose }: DrawerProps) {
  if (!sources.length) return null;
  return (
    <div
      className="fixed inset-y-0 right-0 w-80 z-50 flex flex-col shadow-2xl"
      style={{ background: 'var(--bg-surface)', borderLeft: '1px solid var(--border)' }}
    >
      {/* Header */}
      <div
        className="flex items-center justify-between px-4 py-3 border-b flex-shrink-0"
        style={{ borderColor: 'var(--border)' }}
      >
        <div className="text-sm font-semibold" style={{ color: 'var(--text-primary)' }}>
          Source References
        </div>
        <button
          onClick={onClose}
          className="w-7 h-7 rounded-lg flex items-center justify-center hover:opacity-80"
          style={{ background: 'var(--bg-card)', color: 'var(--text-muted)' }}
        >
          <X size={13} />
        </button>
      </div>
      {/* Source list */}
      <div className="flex-1 overflow-y-auto p-3 space-y-2">
        {sources.map(src => (
          <div
            key={src.ref}
            className="rounded-lg px-3 py-2.5 transition-all"
            style={{
              background: src.ref === highlightRef ? 'rgba(240,180,41,0.1)' : 'var(--bg-card)',
              border: `1px solid ${src.ref === highlightRef ? 'rgba(240,180,41,0.35)' : 'var(--border)'}`,
            }}
          >
            <div className="flex items-start gap-2">
              <span
                className="flex-shrink-0 w-5 h-5 rounded flex items-center justify-center text-[10px] font-bold mt-0.5"
                style={{ background: 'var(--gold-dim)', color: 'var(--gold)', border: '1px solid rgba(240,180,41,0.25)' }}
              >
                {src.ref}
              </span>
              <div className="min-w-0">
                <div className="text-xs font-medium leading-snug" style={{ color: 'var(--text-primary)' }}>
                  {src.label}
                </div>
                <div className="text-[10px] mt-0.5 flex items-center gap-1" style={{ color: 'var(--text-muted)' }}>
                  <span
                    className="px-1.5 py-0.5 rounded text-[9px] uppercase tracking-wide font-semibold"
                    style={{ background: 'var(--bg-surface)', border: '1px solid var(--border)' }}
                  >
                    {src.type}
                  </span>
                  <span className="truncate font-mono opacity-60">{src.id}</span>
                </div>
              </div>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}

// ─── Governed refusal banner ─────────────────────────────────────────────────

function GovernedRefusalBanner({ message, route_to }: { message: string; route_to: string }) {
  return (
    <div
      className="flex items-start gap-3 rounded-lg px-4 py-3 mb-2 text-sm"
      style={{
        background: 'rgba(245,158,11,0.08)',
        border: '1px solid rgba(245,158,11,0.3)',
        color: '#fde68a',
      }}
    >
      <Shield size={15} className="flex-shrink-0 mt-0.5" style={{ color: '#f59e0b' }} />
      <div>
        <div className="font-semibold text-xs mb-0.5" style={{ color: '#f59e0b' }}>
          Governance Notice
        </div>
        <div className="text-xs leading-relaxed">{message}</div>
        <div className="text-[10px] mt-1.5 font-medium" style={{ color: '#f59e0b' }}>
          Route to: {route_to}
        </div>
      </div>
    </div>
  );
}

// ─── Grounding badge ──────────────────────────────────────────────────────────

function GroundingBadge({ score, checked }: { score: number; checked: number }) {
  if (checked === 0) return null;
  const pct = Math.round(score * 100);
  const color = pct >= 95 ? 'var(--success)' : pct >= 80 ? 'var(--gold)' : 'var(--danger)';
  return (
    <span
      className="inline-flex items-center gap-1 px-2 py-0.5 rounded-full text-[10px] font-semibold"
      style={{ background: 'rgba(0,0,0,0.3)', border: `1px solid ${color}`, color }}
      title={`${checked} figures checked`}
    >
      <span
        className="w-1.5 h-1.5 rounded-full"
        style={{ background: color }}
      />
      Grounding {pct}%
    </span>
  );
}

// ─── MessageBubble ────────────────────────────────────────────────────────────

interface MessageBubbleProps {
  msg: Message;
  onSourceClick: (ref: number) => void;
}

function MessageBubble({ msg, onSourceClick }: MessageBubbleProps) {
  const isUser = msg.role === 'user';

  return (
    <div className={`flex gap-3 ${isUser ? 'flex-row-reverse' : 'flex-row'}`}>
      {/* Avatar */}
      <div
        className="w-8 h-8 rounded-full flex items-center justify-center flex-shrink-0 mt-0.5"
        style={{
          background: isUser
            ? 'linear-gradient(135deg,#1e3a5f,#2a4a72)'
            : 'linear-gradient(135deg,rgba(240,180,41,0.15),rgba(240,180,41,0.08))',
          border: `1px solid ${isUser ? '#2a4a72' : 'rgba(240,180,41,0.25)'}`,
        }}
      >
        {isUser
          ? <User size={14} style={{ color: '#94a3b8' }} />
          : <Bot size={14} style={{ color: 'var(--gold)' }} />
        }
      </div>

      {/* Bubble */}
      <div className={`max-w-[78%] ${isUser ? 'items-end' : 'items-start'} flex flex-col gap-1`}>
        {/* Governed refusal banner (only for assistant) */}
        {!isUser && msg.governedRefusal && (
          <GovernedRefusalBanner
            message={msg.governedRefusal.message}
            route_to={msg.governedRefusal.route_to}
          />
        )}

        {msg.loading ? (
          <div
            className="px-4 py-3 rounded-xl rounded-tl-sm flex items-center gap-2"
            style={{ background: 'var(--bg-card)', border: '1px solid var(--border)' }}
          >
            <Loader2 size={14} className="animate-spin" style={{ color: 'var(--gold)' }} />
            <span className="text-sm" style={{ color: 'var(--text-muted)' }}>
              {msg.toolsUsed?.length
                ? `Querying ${msg.toolsUsed.join(', ')}…`
                : 'Thinking…'}
            </span>
          </div>
        ) : (
          <div
            className={`px-4 py-3 rounded-xl text-sm leading-relaxed whitespace-pre-wrap ${isUser ? 'rounded-tr-sm' : 'rounded-tl-sm'}`}
            style={{
              background: isUser ? 'rgba(240,180,41,0.08)' : 'var(--bg-card)',
              border: `1px solid ${isUser ? 'rgba(240,180,41,0.15)' : 'var(--border)'}`,
              color: 'var(--text-primary)',
            }}
          >
            {!isUser && (msg.sources?.length ?? 0) > 0
              ? renderWithSources(msg.content, msg.sources!, onSourceClick)
              : msg.content
            }
          </div>
        )}

        {/* Footer: tools used + grounding badge */}
        <div className="flex flex-wrap items-center gap-1.5 px-1">
          {msg.toolsUsed && msg.toolsUsed.length > 0 && !msg.loading && (
            <>
              {msg.toolsUsed.map(t => (
                <span
                  key={t}
                  className="text-[10px] px-2 py-0.5 rounded-full"
                  style={{ background: 'var(--gold-dim)', color: 'var(--gold-muted)', border: '1px solid rgba(240,180,41,0.15)' }}
                >
                  {t.replace(/_/g, ' ')}
                </span>
              ))}
            </>
          )}
          {!isUser && !msg.loading && msg.groundingScore != null && msg.groundingChecked != null && (
            <GroundingBadge score={msg.groundingScore} checked={msg.groundingChecked} />
          )}
        </div>
      </div>
    </div>
  );
}

// ─── Main page ────────────────────────────────────────────────────────────────

export default function AssistantPage() {
  const { scenario } = useScenario();
  const [sessionId, setSessionId] = useState<string>('default');
  const [messages, setMessages] = useState<Message[]>([
    {
      role: 'assistant',
      content: `Hello! I'm your Alpha Search Intelligence Agent — your AI-powered window into the firm's wealth data.\n\nI can answer questions about:\n• AUM, revenue, and net flows\n• Client and family portfolio insights\n• Scheme-level analytics and comparisons\n• Trend analysis and business intelligence\n\nWhat would you like to know?`,
    },
  ]);
  const [input, setInput] = useState('');
  const [loading, setLoading] = useState(false);
  const [noKey, setNoKey] = useState(false);

  // Source drawer state
  const [drawerOpen, setDrawerOpen] = useState(false);
  const [drawerSources, setDrawerSources] = useState<SourceRef[]>([]);
  const [drawerHighlight, setDrawerHighlight] = useState<number | null>(null);

  const bottomRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    setSessionId(crypto.randomUUID());
  }, []);

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages]);

  const handleSourceClick = useCallback((ref: number, sources: SourceRef[]) => {
    setDrawerSources(sources);
    setDrawerHighlight(ref);
    setDrawerOpen(true);
  }, []);

  const send = async (text: string) => {
    if (!text.trim() || loading) return;

    const userMsg: Message = { role: 'user', content: text };
    const pendingMsg: Message = { role: 'assistant', content: '', loading: true, toolsUsed: [] };

    setMessages(prev => [...prev, userMsg, pendingMsg]);
    setInput('');
    setLoading(true);

    const apiMessages = [...messages, userMsg].map(m => ({
      role: m.role,
      content: m.content,
    }));

    try {
      const API = process.env.NEXT_PUBLIC_API_URL ?? 'http://localhost:8000';
      const token = typeof window !== 'undefined' ? localStorage.getItem('alpha_token') : null;
      const res = await fetch(`${API}/api/chat`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          ...(token ? { Authorization: `Bearer ${token}` } : {}),
        },
        body: JSON.stringify({ messages: apiMessages, scenario, session_id: sessionId }),
      });

      if (res.status === 503) {
        const data = await res.json();
        setNoKey(true);
        setMessages(prev => {
          const copy = [...prev];
          copy[copy.length - 1] = {
            role: 'assistant',
            content: data.error ?? 'API key not configured.',
            loading: false,
          };
          return copy;
        });
        setLoading(false);
        return;
      }

      const reader = res.body?.getReader();
      const decoder = new TextDecoder();
      let accumulated = '';
      const toolsUsed: string[] = [];
      let latestSources: SourceRef[] = [];
      let groundingScore: number | null = null;
      let groundingChecked = 0;
      let governedRefusal: Message['governedRefusal'] = null;

      while (reader) {
        const { done, value } = await reader.read();
        if (done) break;
        const chunk = decoder.decode(value);
        const lines = chunk.split('\n');
        for (const line of lines) {
          if (!line.startsWith('data: ')) continue;
          const raw = line.slice(6).trim();
          if (!raw) continue;
          try {
            const event = JSON.parse(raw) as {
              type: string;
              text?: string;
              toolName?: string;
              message?: string;
              sources?: SourceRef[];
              score?: number;
              checked?: number;
              matched?: number;
              governed_refusal?: boolean;
              route_to?: string;
            };

            if (event.type === 'text' && event.text) {
              accumulated += event.text;
            } else if (event.type === 'tool_start' && event.toolName) {
              if (!toolsUsed.includes(event.toolName)) toolsUsed.push(event.toolName);
            } else if (event.type === 'sources' && event.sources) {
              latestSources = event.sources;
            } else if (event.type === 'grounding' && event.score != null) {
              groundingScore = event.score;
              groundingChecked = event.checked ?? 0;
            } else if (event.type === 'governed_refusal' && event.governed_refusal) {
              governedRefusal = {
                message: event.message ?? '',
                route_to: event.route_to ?? '',
              };
            } else if (event.type === 'error') {
              accumulated = `Error: ${event.message}`;
            }

            setMessages(prev => {
              const copy = [...prev];
              copy[copy.length - 1] = {
                role: 'assistant',
                content: accumulated,
                loading: event.type !== 'done',
                toolsUsed: [...toolsUsed],
                sources: latestSources,
                groundingScore,
                groundingChecked,
                governedRefusal,
              };
              return copy;
            });
          } catch { /* ignore parse errors */ }
        }
      }
    } catch (err) {
      setMessages(prev => {
        const copy = [...prev];
        copy[copy.length - 1] = {
          role: 'assistant',
          content: `Something went wrong. ${err instanceof Error ? err.message : ''}`,
          loading: false,
        };
        return copy;
      });
    } finally {
      setLoading(false);
      setMessages(prev => {
        const copy = [...prev];
        const last = copy[copy.length - 1];
        if (last?.role === 'assistant' && last.loading) {
          copy[copy.length - 1] = {
            ...last,
            loading: false,
            content: last.content || 'No response. Check that GROQ_API_KEY is set on the server.',
          };
        }
        return copy;
      });
    }
  };

  return (
    <div className="flex gap-5 h-[calc(100vh-112px)] max-w-[1200px] mx-auto">
      {/* ── Main Chat ── */}
      <div
        className="flex flex-col flex-1 rounded-xl overflow-hidden"
        style={{ background: 'var(--bg-card)', border: '1px solid var(--border)' }}
      >
        {/* Header */}
        <div
          className="flex items-center gap-3 px-5 py-3.5 border-b flex-shrink-0"
          style={{ borderColor: 'var(--border)' }}
        >
          <div
            className="w-8 h-8 rounded-lg flex items-center justify-center"
            style={{ background: 'var(--gold-dim)', border: '1px solid rgba(240,180,41,0.2)' }}
          >
            <Sparkles size={15} style={{ color: 'var(--gold)' }} />
          </div>
          <div>
            <div className="text-sm font-semibold" style={{ color: 'var(--text-primary)' }}>
              Intelligence Agent
            </div>
            <div className="text-xs" style={{ color: 'var(--text-muted)' }}>
              Powered by Llama 3.3 · 9 tools · Live data
            </div>
          </div>
          <div className="ml-auto flex items-center gap-2">
            {loading && (
              <div className="flex items-center gap-1.5 text-xs" style={{ color: 'var(--gold-muted)' }}>
                <Loader2 size={12} className="animate-spin" />
                Processing
              </div>
            )}
            <span
              className="w-2 h-2 rounded-full"
              style={{ background: loading ? 'var(--gold)' : 'var(--success)' }}
            />
          </div>
        </div>

        {/* API Key Banner */}
        {noKey && (
          <div
            className="flex items-center gap-3 px-5 py-3 mx-4 mt-3 rounded-lg text-sm"
            style={{ background: 'rgba(239,68,68,0.08)', border: '1px solid rgba(239,68,68,0.2)', color: '#fca5a5' }}
          >
            <AlertCircle size={15} />
            <span>
              Add <code className="font-mono text-xs px-1.5 py-0.5 rounded" style={{ background: 'rgba(239,68,68,0.15)' }}>GROQ_API_KEY</code> to <code className="font-mono text-xs px-1.5 py-0.5 rounded" style={{ background: 'rgba(239,68,68,0.15)' }}>.env.local</code> to enable live AI responses.
            </span>
          </div>
        )}

        {/* Messages */}
        <div className="flex-1 overflow-y-auto px-5 py-4 space-y-4">
          {messages.map((msg, i) => (
            <MessageBubble
              key={i}
              msg={msg}
              onSourceClick={(ref) => handleSourceClick(ref, msg.sources ?? [])}
            />
          ))}
          <div ref={bottomRef} />
        </div>

        {/* Input */}
        <div className="px-4 pb-4 flex-shrink-0">
          <div
            className="flex items-end gap-3 rounded-xl px-4 py-3"
            style={{ background: 'var(--bg-surface)', border: '1px solid var(--border)' }}
          >
            <textarea
              className="flex-1 bg-transparent resize-none text-sm outline-none leading-relaxed"
              style={{ color: 'var(--text-primary)', maxHeight: 120, minHeight: 24 }}
              placeholder="Ask about AUM, revenue, clients, portfolios…"
              value={input}
              rows={1}
              onChange={e => {
                setInput(e.target.value);
                e.target.style.height = 'auto';
                e.target.style.height = `${e.target.scrollHeight}px`;
              }}
              onKeyDown={e => {
                if (e.key === 'Enter' && !e.shiftKey) {
                  e.preventDefault();
                  send(input);
                }
              }}
            />
            <button
              onClick={() => send(input)}
              disabled={!input.trim() || loading}
              className="flex-shrink-0 w-8 h-8 rounded-lg flex items-center justify-center transition-all"
              style={{
                background: input.trim() && !loading ? 'var(--gold)' : 'var(--border)',
                color: input.trim() && !loading ? '#0a0f1e' : 'var(--text-muted)',
              }}
            >
              <Send size={14} />
            </button>
          </div>
          <p className="text-[10px] text-center mt-2" style={{ color: 'var(--text-muted)' }}>
            Press Enter to send · Shift+Enter for new line
          </p>
        </div>
      </div>

      {/* ── Sidebar: Suggested Questions ── */}
      <div className="w-72 flex-shrink-0 flex flex-col gap-4">
        <div
          className="rounded-xl p-4 flex-1"
          style={{ background: 'var(--bg-card)', border: '1px solid var(--border)' }}
        >
          <div className="text-xs font-semibold uppercase tracking-wider mb-3" style={{ color: 'var(--text-muted)' }}>
            Suggested Questions
          </div>
          <div className="space-y-2">
            {SUGGESTED.map((q, i) => (
              <button
                key={i}
                onClick={() => send(q)}
                disabled={loading}
                className="w-full text-left px-3 py-2.5 rounded-lg text-xs leading-snug transition-all group flex items-start gap-2"
                style={{
                  background: 'var(--bg-surface)',
                  border: '1px solid var(--border)',
                  color: 'var(--text-secondary)',
                }}
              >
                <ChevronRight size={10} className="flex-shrink-0 mt-0.5 group-hover:translate-x-0.5 transition-transform" style={{ color: 'var(--gold)' }} />
                {q}
              </button>
            ))}
          </div>
        </div>

        {/* Capabilities */}
        <div
          className="rounded-xl p-4"
          style={{ background: 'var(--bg-card)', border: '1px solid var(--border)' }}
        >
          <div className="text-xs font-semibold uppercase tracking-wider mb-3" style={{ color: 'var(--text-muted)' }}>
            Agent Capabilities
          </div>
          <div className="space-y-1.5 text-[11px]" style={{ color: 'var(--text-secondary)' }}>
            {[
              '9 live data tools',
              '10 families · ₹524 Cr AUM',
              '84 holdings · 25 schemes',
              'AUM, revenue & flow data',
              'Family-level drill-down',
              'Scheme & AMC analytics',
            ].map((cap, i) => (
              <div key={i} className="flex items-center gap-2">
                <span className="w-1 h-1 rounded-full flex-shrink-0" style={{ background: 'var(--gold)' }} />
                {cap}
              </div>
            ))}
          </div>
        </div>
      </div>

      {/* ── Source Drawer ── */}
      {drawerOpen && (
        <>
          {/* Overlay */}
          <div
            className="fixed inset-0 z-40"
            style={{ background: 'rgba(0,0,0,0.4)' }}
            onClick={() => setDrawerOpen(false)}
          />
          <SourceDrawer
            sources={drawerSources}
            highlightRef={drawerHighlight}
            onClose={() => setDrawerOpen(false)}
          />
        </>
      )}
    </div>
  );
}
