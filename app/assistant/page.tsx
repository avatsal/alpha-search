'use client';

import { useState, useRef, useEffect } from 'react';
import { Send, Sparkles, Bot, User, Loader2, AlertCircle, ChevronRight } from 'lucide-react';
import { useScenario } from '@/lib/context/ScenarioContext';

interface Message {
  role: 'user' | 'assistant';
  content: string;
  toolsUsed?: string[];
  loading?: boolean;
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

function MessageBubble({ msg }: { msg: Message }) {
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
            {msg.content}
          </div>
        )}
        {msg.toolsUsed && msg.toolsUsed.length > 0 && !msg.loading && (
          <div className="flex flex-wrap gap-1 px-1">
            {msg.toolsUsed.map(t => (
              <span
                key={t}
                className="text-[10px] px-2 py-0.5 rounded-full"
                style={{ background: 'var(--gold-dim)', color: 'var(--gold-muted)', border: '1px solid rgba(240,180,41,0.15)' }}
              >
                {t.replace(/_/g, ' ')}
              </span>
            ))}
          </div>
        )}
      </div>
    </div>
  );
}

export default function AssistantPage() {
  const { scenario } = useScenario();
  const [messages, setMessages] = useState<Message[]>([
    {
      role: 'assistant',
      content: `Hello! I'm your Alpha Search Intelligence Agent — your AI-powered window into the firm's wealth data.\n\nI can answer questions about:\n• AUM, revenue, and net flows\n• Client and family portfolio insights\n• Scheme-level analytics and comparisons\n• Trend analysis and business intelligence\n\nWhat would you like to know?`,
    },
  ]);
  const [input, setInput] = useState('');
  const [loading, setLoading] = useState(false);
  const [noKey, setNoKey] = useState(false);
  const bottomRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages]);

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
        body: JSON.stringify({ messages: apiMessages, scenario }),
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
            const event = JSON.parse(raw) as { type: string; text?: string; toolName?: string; message?: string };
            if (event.type === 'text' && event.text) {
              accumulated += event.text;
            } else if (event.type === 'tool_start' && event.toolName) {
              if (!toolsUsed.includes(event.toolName)) toolsUsed.push(event.toolName);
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
      // Force-clear the assistant bubble's loading state if stream ended
      // without a 'done' event (network error, early close, missing API key, etc.)
      setMessages(prev => {
        const copy = [...prev];
        const last = copy[copy.length - 1];
        if (last?.role === 'assistant' && last.loading) {
          copy[copy.length - 1] = {
            ...last,
            loading: false,
            content: last.content || 'No response. Check that XAI_API_KEY is set on the server.',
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
              Add <code className="font-mono text-xs px-1.5 py-0.5 rounded" style={{ background: 'rgba(239,68,68,0.15)' }}>XAI_API_KEY</code> to <code className="font-mono text-xs px-1.5 py-0.5 rounded" style={{ background: 'rgba(239,68,68,0.15)' }}>.env.local</code> to enable live Grok AI responses.
            </span>
          </div>
        )}

        {/* Messages */}
        <div className="flex-1 overflow-y-auto px-5 py-4 space-y-4">
          {messages.map((msg, i) => (
            <MessageBubble key={i} msg={msg} />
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
    </div>
  );
}
