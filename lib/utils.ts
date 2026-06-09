import { type ClassValue, clsx } from 'clsx';
import { twMerge } from 'tailwind-merge';

export function cn(...inputs: ClassValue[]) {
  return twMerge(clsx(inputs));
}

export function formatCr(value: number, decimals = 1): string {
  return `₹${value.toFixed(decimals)} Cr`;
}

export function formatLakh(value: number): string {
  const inLakh = value * 100; // Cr to Lakh
  if (inLakh >= 100) return formatCr(value);
  return `₹${inLakh.toFixed(1)}L`;
}

export function formatPercent(value: number, decimals = 1): string {
  const sign = value > 0 ? '+' : '';
  return `${sign}${value.toFixed(decimals)}%`;
}

export function formatNumber(value: number): string {
  if (value >= 1e7) return `${(value / 1e7).toFixed(2)} Cr`;
  if (value >= 1e5) return `${(value / 1e5).toFixed(2)}L`;
  if (value >= 1e3) return `${(value / 1e3).toFixed(1)}K`;
  return value.toFixed(0);
}

export function formatINR(value: number): string {
  return new Intl.NumberFormat('en-IN', {
    style: 'currency',
    currency: 'INR',
    maximumFractionDigits: 0,
  }).format(value);
}

export function formatDate(isoDate: string): string {
  return new Date(isoDate).toLocaleDateString('en-IN', {
    day: 'numeric',
    month: 'short',
    year: 'numeric',
  });
}

export function colorForReturn(value: number): string {
  if (value >= 20) return 'text-emerald-400';
  if (value >= 10) return 'text-green-400';
  if (value >= 0) return 'text-slate-300';
  return 'text-red-400';
}

export function colorForChange(value: number): string {
  return value >= 0 ? 'text-emerald-400' : 'text-red-400';
}

export function badgeForRisk(risk: string): string {
  switch (risk) {
    case 'conservative': return 'bg-blue-500/10 text-blue-400 border-blue-500/20';
    case 'moderate': return 'bg-amber-500/10 text-amber-400 border-amber-500/20';
    case 'aggressive': return 'bg-red-500/10 text-red-400 border-red-500/20';
    default: return 'bg-slate-500/10 text-slate-400 border-slate-500/20';
  }
}

export function badgeForCategory(category: string): string {
  switch (category) {
    case 'equity': return 'bg-violet-500/10 text-violet-400 border-violet-500/20';
    case 'debt': return 'bg-blue-500/10 text-blue-400 border-blue-500/20';
    case 'hybrid': return 'bg-teal-500/10 text-teal-400 border-teal-500/20';
    case 'index': return 'bg-amber-500/10 text-amber-400 border-amber-500/20';
    case 'elss': return 'bg-green-500/10 text-green-400 border-green-500/20';
    case 'liquid': return 'bg-slate-500/10 text-slate-400 border-slate-500/20';
    default: return 'bg-slate-500/10 text-slate-400 border-slate-500/20';
  }
}
