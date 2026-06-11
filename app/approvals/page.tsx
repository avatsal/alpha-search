'use client';

import { CheckSquare } from 'lucide-react';

export default function ApprovalsPage() {
  return (
    <div className="max-w-[1200px] mx-auto flex flex-col items-center justify-center" style={{ minHeight: 400 }}>
      <div
        className="w-14 h-14 rounded-2xl flex items-center justify-center mb-4"
        style={{ background: 'var(--gold-dim)', border: '1px solid rgba(240,180,41,0.25)' }}
      >
        <CheckSquare size={26} style={{ color: 'var(--gold)' }} />
      </div>
      <h1 className="text-xl font-bold mb-2" style={{ color: 'var(--text-primary)' }}>Approvals</h1>
      <p className="text-sm" style={{ color: 'var(--text-muted)' }}>Coming in Phase C</p>
    </div>
  );
}
