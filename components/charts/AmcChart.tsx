'use client';

import { ResponsiveContainer, BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip } from 'recharts';

interface AmcPoint { amc: string; value: number }

function CustomTooltip({ active, payload, label }: { active?: boolean; payload?: { value: number }[]; label?: string }) {
  if (!active || !payload?.length) return null;
  return (
    <div className="px-3 py-2 rounded-lg text-sm shadow-xl"
         style={{ background: 'var(--bg-card)', border: '1px solid var(--border)' }}>
      <div className="font-medium mb-1" style={{ color: 'var(--text-secondary)' }}>{label}</div>
      <div className="font-semibold" style={{ color: 'var(--gold)' }}>₹{payload[0].value.toFixed(1)} Cr</div>
    </div>
  );
}

export default function AmcChart({ data }: { data: AmcPoint[] }) {
  const display = data.map(d => ({
    ...d,
    amc: d.amc.replace(' AMC', '').replace(' Mutual Fund', '').replace(' Templeton', ''),
  }));

  return (
    <ResponsiveContainer width="100%" height={220}>
      <BarChart data={display} layout="vertical" margin={{ top: 4, right: 24, left: 8, bottom: 0 }} barSize={12}>
        <defs>
          <linearGradient id="amcGrad" x1="0" y1="0" x2="1" y2="0">
            <stop offset="0%" stopColor="#1e3a5f" />
            <stop offset="100%" stopColor="#f0b429" stopOpacity={0.8} />
          </linearGradient>
        </defs>
        <CartesianGrid strokeDasharray="3 3" stroke="rgba(255,255,255,0.04)" horizontal={false} />
        <XAxis type="number" tick={{ fill: '#4a5568', fontSize: 11 }} tickLine={false} axisLine={false} tickFormatter={v => `${v}`} />
        <YAxis type="category" dataKey="amc" tick={{ fill: '#8892a8', fontSize: 11 }} tickLine={false} axisLine={false} width={90} />
        <Tooltip content={<CustomTooltip />} cursor={{ fill: 'rgba(255,255,255,0.03)' }} />
        <Bar dataKey="value" radius={[0, 4, 4, 0]} fill="url(#amcGrad)" />
      </BarChart>
    </ResponsiveContainer>
  );
}
