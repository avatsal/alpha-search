'use client';

import { ResponsiveContainer, LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip } from 'recharts';

interface RevPoint { month: string; revenue: number }

function CustomTooltip({ active, payload, label }: { active?: boolean; payload?: { value: number }[]; label?: string }) {
  if (!active || !payload?.length) return null;
  return (
    <div className="px-3 py-2 rounded-lg text-sm shadow-xl"
         style={{ background: 'var(--bg-card)', border: '1px solid var(--border)' }}>
      <div className="font-medium mb-1" style={{ color: 'var(--text-secondary)' }}>{label}</div>
      <div className="font-semibold" style={{ color: '#22c55e' }}>₹{payload[0].value.toFixed(2)} Cr</div>
    </div>
  );
}

export default function RevenueChart({ data }: { data: RevPoint[] }) {
  return (
    <ResponsiveContainer width="100%" height={180}>
      <LineChart data={data} margin={{ top: 4, right: 4, left: -12, bottom: 0 }}>
        <CartesianGrid strokeDasharray="3 3" stroke="rgba(255,255,255,0.04)" vertical={false} />
        <XAxis dataKey="month" tick={{ fill: '#4a5568', fontSize: 11 }} tickLine={false} axisLine={false} />
        <YAxis tick={{ fill: '#4a5568', fontSize: 11 }} tickLine={false} axisLine={false} tickFormatter={v => v.toFixed(1)} domain={['auto', 'auto']} />
        <Tooltip content={<CustomTooltip />} />
        <Line type="monotone" dataKey="revenue" stroke="#22c55e" strokeWidth={2} dot={false}
              activeDot={{ r: 4, fill: '#22c55e', stroke: '#0d1526', strokeWidth: 2 }} />
      </LineChart>
    </ResponsiveContainer>
  );
}
