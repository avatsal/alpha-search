'use client';

import { useEffect, useState } from 'react';
import Link from 'next/link';
import { usePathname, useRouter } from 'next/navigation';
import {
  LayoutDashboard,
  Sparkles,
  Users,
  BarChart3,
  ChevronRight,
  TrendingUp,
  LogOut,
  Shield,
  Bot,
  CheckSquare,
} from 'lucide-react';
import { ScenarioProvider, useScenario } from '@/lib/context/ScenarioContext';
import { useAuth } from '@/lib/context/AuthContext';
import ScenarioSwitcher from './ScenarioSwitcher';

const NAV = [
  { href: '/dashboard', label: 'Dashboard', icon: LayoutDashboard },
  { href: '/assistant', label: 'AI Assistant', icon: Sparkles },
  { href: '/clients', label: 'Clients & Families', icon: Users },
  { href: '/analytics', label: 'Portfolio Analytics', icon: BarChart3, soon: true },
  { href: '/audit', label: 'Audit Log', icon: Shield },
  { href: '/agents', label: 'Agents', icon: Bot },
  { href: '/approvals', label: 'Approvals', icon: CheckSquare },
];

const AUTH_ENABLED = Boolean(process.env.NEXT_PUBLIC_GOOGLE_CLIENT_ID);
const BASE = process.env.NEXT_PUBLIC_API_URL ?? 'http://localhost:8000';

interface LiveEvent {
  agent_name: string;
  title: string;
  severity: string;
}

const SEV_COLORS: Record<string, string> = { critical: '#ef4444', warning: '#f59e0b', info: '#22c55e' };

function LiveTicker({ scenario }: { scenario: string }) {
  const [event, setEvent] = useState<LiveEvent | null>(null);

  useEffect(() => {
    const token = typeof window !== 'undefined' ? localStorage.getItem('alpha_token') : null;
    const headers: HeadersInit = token ? { Authorization: `Bearer ${token}` } : {};
    fetch(`${BASE}/api/agents/events?scenario=${scenario}&limit=1`, { headers })
      .then(r => (r.ok ? r.json() : null))
      .then(data => { if (Array.isArray(data) && data[0]) setEvent(data[0]); })
      .catch(() => {});
  }, [scenario]);

  if (!event) return null;

  const dotColor = SEV_COLORS[event.severity] ?? '#22c55e';
  const truncated = event.title.length > 38 ? event.title.slice(0, 38) + '…' : event.title;

  return (
    <Link
      href="/agents"
      className="block px-3 py-2 mx-3 mb-2 rounded-lg hover:opacity-80 transition-opacity"
      style={{ background: 'var(--bg-card)', border: '1px solid var(--border)' }}
    >
      <p
        className="text-[9px] font-semibold uppercase tracking-wider mb-0.5"
        style={{ color: 'var(--text-muted)' }}
      >
        Live Activity
      </p>
      <div className="flex items-center gap-1.5">
        <span className="w-1.5 h-1.5 rounded-full flex-shrink-0" style={{ background: dotColor }} />
        <span className="text-[10px] leading-tight" style={{ color: 'var(--text-secondary)' }}>
          {truncated}
        </span>
      </div>
    </Link>
  );
}

function Shell({ children }: { children: React.ReactNode }) {
  const pathname = usePathname();
  const router = useRouter();
  const { user, loading, logout } = useAuth();
  const { scenario } = useScenario();

  const isLoginPage = pathname === '/login' || pathname === '/login/';

  useEffect(() => {
    if (!AUTH_ENABLED) return;
    if (!loading && !user && !isLoginPage) {
      router.replace('/login');
    }
  }, [user, loading, isLoginPage, router]);

  // Render login page without shell wrapper
  if (isLoginPage) return <>{children}</>;

  // If auth is not configured, or user is authenticated, render app
  if (AUTH_ENABLED && (loading || !user)) return null;

  return (
    <div className="flex h-screen overflow-hidden" style={{ background: 'var(--bg-base)' }}>
      {/* ── Sidebar ── */}
      <aside
        className="flex flex-col w-64 flex-shrink-0 border-r"
        style={{ background: 'var(--bg-surface)', borderColor: 'var(--border)' }}
      >
        {/* Logo */}
        <div className="flex items-center gap-3 px-6 h-16 border-b" style={{ borderColor: 'var(--border)' }}>
          <div
            className="w-8 h-8 rounded-lg flex items-center justify-center"
            style={{ background: 'var(--gold-dim)', border: '1px solid rgba(240,180,41,0.3)' }}
          >
            <TrendingUp size={16} style={{ color: 'var(--gold)' }} />
          </div>
          <div>
            <div className="text-sm font-bold tracking-wider" style={{ color: 'var(--text-primary)' }}>
              ALPHA<span style={{ color: 'var(--gold)' }}>SEARCH</span>
            </div>
            <div className="text-[10px] tracking-widest uppercase" style={{ color: 'var(--text-secondary)' }}>
              Wealth Intelligence
            </div>
          </div>
        </div>

        {/* Navigation */}
        <nav className="flex-1 px-3 py-4 space-y-1">
          <div className="text-[10px] font-semibold uppercase tracking-widest px-3 mb-2" style={{ color: 'var(--text-muted)' }}>
            Platform
          </div>
          {NAV.map(item => {
            const active = pathname.startsWith(item.href);
            return (
              <Link
                key={item.href}
                href={item.soon ? '#' : item.href}
                className="flex items-center gap-3 px-3 py-2.5 rounded-lg text-sm font-medium transition-all duration-150 group relative"
                style={{
                  background: active ? 'var(--gold-dim)' : 'transparent',
                  color: active ? 'var(--gold)' : 'var(--text-secondary)',
                }}
              >
                <item.icon
                  size={16}
                  className="flex-shrink-0"
                  style={{ color: active ? 'var(--gold)' : 'var(--text-secondary)' }}
                />
                <span>{item.label}</span>
                {item.soon && (
                  <span
                    className="ml-auto text-[9px] font-semibold uppercase tracking-wider px-1.5 py-0.5 rounded"
                    style={{ background: 'rgba(240,180,41,0.1)', color: 'var(--gold-muted)' }}
                  >
                    Soon
                  </span>
                )}
                {active && (
                  <ChevronRight size={12} className="ml-auto" style={{ color: 'var(--gold)' }} />
                )}
              </Link>
            );
          })}
        </nav>

        {/* Live agent ticker */}
        <LiveTicker scenario={scenario} />

        {/* Bottom user card */}
        {user && (
          <div className="px-3 py-4 border-t" style={{ borderColor: 'var(--border)' }}>
            <div
              className="px-3 py-3 rounded-lg"
              style={{ background: 'var(--bg-card)', border: '1px solid var(--border)' }}
            >
              <div className="flex items-center gap-2.5">
                {user.picture ? (
                  <img
                    src={user.picture}
                    alt={user.name}
                    className="w-7 h-7 rounded-full flex-shrink-0"
                    referrerPolicy="no-referrer"
                  />
                ) : (
                  <div
                    className="w-7 h-7 rounded-full flex items-center justify-center text-xs font-bold flex-shrink-0"
                    style={{ background: 'linear-gradient(135deg,#1e3a5f,#2a4a72)', color: 'var(--gold)' }}
                  >
                    {user.name?.[0] ?? '?'}
                  </div>
                )}
                <div className="min-w-0 flex-1">
                  <div className="text-xs font-medium truncate" style={{ color: 'var(--text-primary)' }}>
                    {user.name}
                  </div>
                  <div className="text-[10px] truncate" style={{ color: 'var(--text-muted)' }}>
                    {user.email}
                  </div>
                </div>
              </div>
              <button
                onClick={() => { logout(); router.replace('/login'); }}
                className="mt-2.5 w-full flex items-center justify-center gap-1.5 px-3 py-1.5 rounded-lg text-xs font-medium transition-all duration-150 hover:opacity-80"
                style={{ background: 'rgba(255,255,255,0.04)', border: '1px solid var(--border)', color: 'var(--text-muted)' }}
              >
                <LogOut size={12} />
                Sign out
              </button>
            </div>
          </div>
        )}
      </aside>

      {/* ── Main Content ── */}
      <div className="flex flex-col flex-1 overflow-hidden">
        {/* Top bar */}
        <header
          className="flex items-center justify-between px-6 h-16 flex-shrink-0 border-b"
          style={{ background: 'var(--bg-surface)', borderColor: 'var(--border)' }}
        >
          <div>
            <h1 className="text-sm font-semibold" style={{ color: 'var(--text-primary)' }}>
              {NAV.find(n => pathname.startsWith(n.href))?.label ?? 'Alpha Search'}
            </h1>
            <p className="text-xs" style={{ color: 'var(--text-muted)' }}>
              Family Office Intelligence Platform
            </p>
          </div>
          <div className="flex items-center gap-3">
            <ScenarioSwitcher />
            <div
              className="flex items-center gap-2 px-3 py-1.5 rounded-lg text-xs"
              style={{ background: 'var(--bg-card)', border: '1px solid var(--border)', color: 'var(--text-secondary)' }}
            >
              <span
                className="w-1.5 h-1.5 rounded-full animate-pulse"
                style={{ background: 'var(--success)' }}
              />
              Live — Jun 2026
            </div>
          </div>
        </header>

        {/* Page content */}
        <main className="flex-1 overflow-y-auto p-6">
          {children}
        </main>
      </div>
    </div>
  );
}

export default function AppShell({ children }: { children: React.ReactNode }) {
  return (
    <ScenarioProvider>
      <Shell>{children}</Shell>
    </ScenarioProvider>
  );
}
