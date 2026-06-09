export interface MonthlyMetric {
  month: string;
  aum: number;      // ₹ Cr
  netFlows: number; // ₹ Cr (positive = net inflow)
  revenue: number;  // ₹ Cr (advisory fees)
  newClients: number;
}

// 12-month trailing data: Jul-25 through Jun-26
export const MONTHLY_METRICS: MonthlyMetric[] = [
  { month: 'Jul-25', aum: 465.2, netFlows: 8.5,  revenue: 1.94, newClients: 0 },
  { month: 'Aug-25', aum: 479.8, netFlows: 12.3, revenue: 2.00, newClients: 1 },
  { month: 'Sep-25', aum: 494.1, netFlows: 6.8,  revenue: 2.06, newClients: 0 },
  { month: 'Oct-25', aum: 500.3, netFlows: 9.2,  revenue: 2.08, newClients: 0 },
  { month: 'Nov-25', aum: 513.7, netFlows: 11.5, revenue: 2.14, newClients: 1 },
  { month: 'Dec-25', aum: 521.4, netFlows: 8.1,  revenue: 2.18, newClients: 0 },
  { month: 'Jan-26', aum: 509.8, netFlows: -2.4, revenue: 2.13, newClients: 0 },
  { month: 'Feb-26', aum: 519.4, netFlows: 7.6,  revenue: 2.16, newClients: 0 },
  { month: 'Mar-26', aum: 528.6, netFlows: 9.4,  revenue: 2.20, newClients: 1 },
  { month: 'Apr-26', aum: 516.2, netFlows: -1.8, revenue: 2.15, newClients: 0 },
  { month: 'May-26', aum: 524.9, netFlows: 8.7,  revenue: 2.19, newClients: 0 },
  { month: 'Jun-26', aum: 524.1, netFlows: 6.4,  revenue: 2.22, newClients: 0 },
];

export const CURRENT_MONTH = MONTHLY_METRICS[MONTHLY_METRICS.length - 1];
export const PREV_MONTH = MONTHLY_METRICS[MONTHLY_METRICS.length - 2];

export const TOTAL_AUM = 524.1;
export const TOTAL_CLIENTS = 10;
export const TOTAL_MEMBERS = 28;
export const MONTHLY_REVENUE = 2.22;
export const ANNUAL_REVENUE_RUN_RATE = MONTHLY_REVENUE * 12;
