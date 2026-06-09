'use client';

import { ResponsiveContainer, AreaChart, Area, XAxis, YAxis, CartesianGrid, Tooltip } from 'recharts';

interface Point { month: string; aum: number }

function CustomTooltip({ active, payload, label }: { active?: boolean; payload?: { value: number }[]; label?: string }) {
  if (!active || !payload?.length) return null;
  return (
    <div className="px-3 py-2 rounded-lg text-sm shadow-xl"
         style={{ background: 'var(--bg-card)', border: '1px solid var(--border)', color: 'var(--text-primary)' }}>
      <div className="font-medium mb-1" style={{ color: 'var(--text-secondary)' }}>{label}</div>
      <div className="font-semibold" style={{ color: 'var(--gold)' }}>₹{payload[0].value.toFixed(1)} Cr AUM</div>
    </div>
  );
}

export default function AumTrendChart({ data }: { data: Point[] }) {
  return (
    <ResponsiveContainer width="100%" height={220}>
      <AreaChart data={data} margin={{ top: 4, right: 4, left: -12, bottom: 0 }}>
        <defs>
          <linearGradient id="aumGrad" x1="0" y1="0" x2="0" y2="1">
            <stop offset="0%" stopColor="#f0b429" stopOpacity={0.25} />
            <stop offset="100%" stopColor="#f0b429" stopOpacity={0.01} />
          </linearGradient>
        </defs>
        <CartesianGrid strokeDasharray="3 3" stroke="rgba(255,255,255,0.04)" vertical={false} />
        <XAxis dataKey="month" tick={{ fill: '#4a5568', fontSize: 11 }} tickLine={false} axisLine={false} />
        <YAxis tick={{ fill: '#4a5568', fontSize: 11 }} tickLine={false} axisLine={false} tickFormatter={v => `${v}`} domain={['auto', 'auto']} />
        <Tooltip content={<CustomTooltip />} />
        <Area type="monotone" dataKey="aum" stroke="#f0b429" strokeWidth={2} fill="url(#aumGrad)" dot={false}
              activeDot={{ r: 4, fill: '#f0b429', stroke: '#0d1526', strokeWidth: 2 }} />
      </AreaChart>
    </ResponsiveContainer>
  );
}
