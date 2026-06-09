export interface Holding {
  id: string;
  familyId: string;
  memberId: string;
  schemeId: string;
  folioNumber: string;
  units: number;
  avgCostNav: number;
  investedAmount: number; // in Cr
  currentValue: number; // in Cr
  xirr: number; // %
  sipAmount?: number; // monthly SIP in ₹ (0 if lump sum only)
  since: string; // ISO date
}

// Helper: compute units from currentValue and NAV
const u = (cv: number, nav: number) => Math.round((cv * 1e7) / nav);

export const HOLDINGS: Holding[] = [
  // ─── MEHTA FAMILY (₹48.5 Cr, aggressive) ───
  { id: 'h001', familyId: 'mehta', memberId: 'mehta-rajesh', schemeId: 'hdfc-flexi-cap', folioNumber: '1234567890', units: u(8.5, 1845.20), avgCostNav: 1180, investedAmount: 5.44, currentValue: 8.5, xirr: 18.4, sipAmount: 200000, since: '2020-04-01' },
  { id: 'h002', familyId: 'mehta', memberId: 'mehta-rajesh', schemeId: 'mirae-emerging-bluechip', folioNumber: '2345678901', units: u(7.2, 145.80), avgCostNav: 88, investedAmount: 4.36, currentValue: 7.2, xirr: 21.2, sipAmount: 150000, since: '2019-10-01' },
  { id: 'h003', familyId: 'mehta', memberId: 'mehta-priya', schemeId: 'axis-midcap', folioNumber: '3456789012', units: u(6.8, 98.45), avgCostNav: 58, investedAmount: 4.02, currentValue: 6.8, xirr: 24.4, sipAmount: 100000, since: '2020-07-01' },
  { id: 'h004', familyId: 'mehta', memberId: 'mehta-rajesh', schemeId: 'parag-parikh-flexi-cap', folioNumber: '4567890123', units: u(5.4, 89.25), avgCostNav: 55, investedAmount: 3.33, currentValue: 5.4, xirr: 19.8, sipAmount: 100000, since: '2021-01-01' },
  { id: 'h005', familyId: 'mehta', memberId: 'mehta-rajesh', schemeId: 'icici-value-discovery', folioNumber: '5678901234', units: u(4.8, 428.50), avgCostNav: 262, investedAmount: 2.94, currentValue: 4.8, xirr: 23.6, sipAmount: 0, since: '2019-06-01' },
  { id: 'h006', familyId: 'mehta', memberId: 'mehta-priya', schemeId: 'axis-small-cap', folioNumber: '6789012345', units: u(4.2, 112.30), avgCostNav: 64, investedAmount: 2.39, currentValue: 4.2, xirr: 28.4, sipAmount: 75000, since: '2021-06-01' },
  { id: 'h007', familyId: 'mehta', memberId: 'mehta-arjun', schemeId: 'nippon-growth', folioNumber: '7890123456', units: u(3.8, 4275.80), avgCostNav: 2580, investedAmount: 2.29, currentValue: 3.8, xirr: 26.2, sipAmount: 50000, since: '2022-01-01' },
  { id: 'h008', familyId: 'mehta', memberId: 'mehta-rajesh', schemeId: 'quant-active', folioNumber: '8901234567', units: u(3.2, 562.80), avgCostNav: 312, investedAmount: 1.78, currentValue: 3.2, xirr: 32.4, sipAmount: 0, since: '2022-06-01' },
  { id: 'h009', familyId: 'mehta', memberId: 'mehta-rajesh', schemeId: 'kotak-corporate-bond', folioNumber: '9012345678', units: u(2.8, 3548.20), avgCostNav: 3210, investedAmount: 2.54, currentValue: 2.8, xirr: 7.8, sipAmount: 0, since: '2020-01-01' },
  { id: 'h010', familyId: 'mehta', memberId: 'mehta-priya', schemeId: 'sbi-liquid', folioNumber: '0123456789', units: u(1.8, 3892.10), avgCostNav: 3750, investedAmount: 1.73, currentValue: 1.8, xirr: 7.1, sipAmount: 0, since: '2023-01-01' },

  // ─── KAPOOR FAMILY (₹72.3 Cr, moderate) ───
  { id: 'h011', familyId: 'kapoor', memberId: 'kapoor-sunil', schemeId: 'hdfc-nifty50-index', folioNumber: '1122334455', units: u(12.4, 52.40), avgCostNav: 32, investedAmount: 7.57, currentValue: 12.4, xirr: 17.2, sipAmount: 300000, since: '2018-08-01' },
  { id: 'h012', familyId: 'kapoor', memberId: 'kapoor-sunil', schemeId: 'sbi-bluechip', folioNumber: '2233445566', units: u(10.8, 78.35), avgCostNav: 48, investedAmount: 6.62, currentValue: 10.8, xirr: 18.6, sipAmount: 200000, since: '2018-09-01' },
  { id: 'h013', familyId: 'kapoor', memberId: 'kapoor-meena', schemeId: 'mirae-large-cap', folioNumber: '3344556677', units: u(9.6, 128.70), avgCostNav: 78, investedAmount: 5.84, currentValue: 9.6, xirr: 20.4, sipAmount: 150000, since: '2019-02-01' },
  { id: 'h014', familyId: 'kapoor', memberId: 'kapoor-sunil', schemeId: 'icici-balanced-advantage', folioNumber: '4455667788', units: u(8.4, 68.90), avgCostNav: 46, investedAmount: 5.61, currentValue: 8.4, xirr: 13.8, sipAmount: 200000, since: '2018-10-01' },
  { id: 'h015', familyId: 'kapoor', memberId: 'kapoor-meena', schemeId: 'sbi-equity-hybrid', folioNumber: '5566778899', units: u(7.2, 258.90), avgCostNav: 162, investedAmount: 4.51, currentValue: 7.2, xirr: 15.6, sipAmount: 150000, since: '2019-04-01' },
  { id: 'h016', familyId: 'kapoor', memberId: 'kapoor-sunil', schemeId: 'hdfc-flexi-cap', folioNumber: '6677889900', units: u(6.8, 1845.20), avgCostNav: 1150, investedAmount: 4.24, currentValue: 6.8, xirr: 17.8, sipAmount: 100000, since: '2019-01-01' },
  { id: 'h017', familyId: 'kapoor', memberId: 'kapoor-sunil', schemeId: 'hdfc-corporate-bond', folioNumber: '7788990011', units: u(5.4, 32.15), avgCostNav: 28, investedAmount: 4.71, currentValue: 5.4, xirr: 8.0, sipAmount: 0, since: '2018-11-01' },
  { id: 'h018', familyId: 'kapoor', memberId: 'kapoor-ananya', schemeId: 'axis-esg', folioNumber: '8899001122', units: u(4.2, 24.50), avgCostNav: 15, investedAmount: 2.57, currentValue: 4.2, xirr: 17.4, sipAmount: 75000, since: '2021-06-01' },
  { id: 'h019', familyId: 'kapoor', memberId: 'kapoor-vikash', schemeId: 'mirae-tax-saver', folioNumber: '9900112233', units: u(3.8, 38.90), avgCostNav: 24, investedAmount: 2.34, currentValue: 3.8, xirr: 20.6, sipAmount: 50000, since: '2022-04-01' },
  { id: 'h020', familyId: 'kapoor', memberId: 'kapoor-sunil', schemeId: 'uti-nifty50-index', folioNumber: '0011223344', units: u(3.7, 145.30), avgCostNav: 90, investedAmount: 2.29, currentValue: 3.7, xirr: 17.4, sipAmount: 75000, since: '2020-01-01' },

  // ─── SHARMA FAMILY (₹38.2 Cr, moderate) ───
  { id: 'h021', familyId: 'sharma', memberId: 'sharma-vikram', schemeId: 'mirae-large-cap', folioNumber: '1357924680', units: u(8.2, 128.70), avgCostNav: 85, investedAmount: 5.41, currentValue: 8.2, xirr: 19.2, sipAmount: 200000, since: '2020-02-01' },
  { id: 'h022', familyId: 'sharma', memberId: 'sharma-vikram', schemeId: 'icici-balanced-advantage', folioNumber: '2468013579', units: u(7.4, 68.90), avgCostNav: 48, investedAmount: 5.15, currentValue: 7.4, xirr: 13.2, sipAmount: 150000, since: '2020-01-01' },
  { id: 'h023', familyId: 'sharma', memberId: 'sharma-neha', schemeId: 'parag-parikh-flexi-cap', folioNumber: '3579124680', units: u(6.8, 89.25), avgCostNav: 58, investedAmount: 4.42, currentValue: 6.8, xirr: 18.4, sipAmount: 100000, since: '2020-06-01' },
  { id: 'h024', familyId: 'sharma', memberId: 'sharma-vikram', schemeId: 'sbi-bluechip', folioNumber: '4680235791', units: u(5.6, 78.35), avgCostNav: 52, investedAmount: 3.74, currentValue: 5.6, xirr: 17.4, sipAmount: 100000, since: '2020-04-01' },
  { id: 'h025', familyId: 'sharma', memberId: 'sharma-vikram', schemeId: 'hdfc-short-term-debt', folioNumber: '5791346802', units: u(4.8, 28.40), avgCostNav: 24, investedAmount: 4.06, currentValue: 4.8, xirr: 7.2, sipAmount: 0, since: '2020-01-01' },
  { id: 'h026', familyId: 'sharma', memberId: 'sharma-neha', schemeId: 'kotak-corporate-bond', folioNumber: '6802457913', units: u(3.4, 3548.20), avgCostNav: 3180, investedAmount: 3.05, currentValue: 3.4, xirr: 7.6, sipAmount: 0, since: '2021-01-01' },
  { id: 'h027', familyId: 'sharma', memberId: 'sharma-vikram', schemeId: 'sbi-liquid', folioNumber: '7913568024', units: u(2.0, 3892.10), avgCostNav: 3750, investedAmount: 1.92, currentValue: 2.0, xirr: 7.1, sipAmount: 0, since: '2022-06-01' },

  // ─── AGARWAL FAMILY (₹86.7 Cr, aggressive) ───
  { id: 'h028', familyId: 'agarwal', memberId: 'agarwal-ramesh', schemeId: 'axis-midcap', folioNumber: '1234509876', units: u(15.4, 98.45), avgCostNav: 52, investedAmount: 8.11, currentValue: 15.4, xirr: 27.4, sipAmount: 300000, since: '2017-10-01' },
  { id: 'h029', familyId: 'agarwal', memberId: 'agarwal-ramesh', schemeId: 'dsp-midcap', folioNumber: '2345610987', units: u(12.8, 192.40), avgCostNav: 108, investedAmount: 7.19, currentValue: 12.8, xirr: 25.2, sipAmount: 250000, since: '2018-01-01' },
  { id: 'h030', familyId: 'agarwal', memberId: 'agarwal-sunita', schemeId: 'hdfc-flexi-cap', folioNumber: '3456721098', units: u(11.2, 1845.20), avgCostNav: 1060, investedAmount: 6.43, currentValue: 11.2, xirr: 20.2, sipAmount: 200000, since: '2018-03-01' },
  { id: 'h031', familyId: 'agarwal', memberId: 'agarwal-ramesh', schemeId: 'nippon-growth', folioNumber: '4567832109', units: u(10.4, 4275.80), avgCostNav: 2340, investedAmount: 5.68, currentValue: 10.4, xirr: 28.4, sipAmount: 200000, since: '2018-06-01' },
  { id: 'h032', familyId: 'agarwal', memberId: 'agarwal-rohit', schemeId: 'pgim-midcap', folioNumber: '5678943210', units: u(8.6, 55.80), avgCostNav: 30, investedAmount: 4.62, currentValue: 8.6, xirr: 31.4, sipAmount: 150000, since: '2021-01-01' },
  { id: 'h033', familyId: 'agarwal', memberId: 'agarwal-rohit', schemeId: 'franklin-prima', folioNumber: '6789054321', units: u(7.8, 2485.30), avgCostNav: 1480, investedAmount: 4.64, currentValue: 7.8, xirr: 26.4, sipAmount: 100000, since: '2020-06-01' },
  { id: 'h034', familyId: 'agarwal', memberId: 'agarwal-pooja', schemeId: 'axis-small-cap', folioNumber: '7890165432', units: u(6.4, 112.30), avgCostNav: 58, investedAmount: 3.31, currentValue: 6.4, xirr: 30.8, sipAmount: 100000, since: '2021-06-01' },
  { id: 'h035', familyId: 'agarwal', memberId: 'agarwal-sunita', schemeId: 'icici-value-discovery', folioNumber: '8901276543', units: u(5.6, 428.50), avgCostNav: 254, investedAmount: 3.32, currentValue: 5.6, xirr: 24.8, sipAmount: 0, since: '2019-01-01' },
  { id: 'h036', familyId: 'agarwal', memberId: 'agarwal-ramesh', schemeId: 'hdfc-corporate-bond', folioNumber: '9012387654', units: u(4.8, 32.15), avgCostNav: 27.2, investedAmount: 4.06, currentValue: 4.8, xirr: 7.8, sipAmount: 0, since: '2018-01-01' },
  { id: 'h037', familyId: 'agarwal', memberId: 'agarwal-ramesh', schemeId: 'sbi-liquid', folioNumber: '0123498765', units: u(3.7, 3892.10), avgCostNav: 3750, investedAmount: 3.56, currentValue: 3.7, xirr: 7.1, sipAmount: 0, since: '2022-01-01' },

  // ─── SINGHANIA FAMILY (₹61.4 Cr, moderate) ───
  { id: 'h038', familyId: 'singhania', memberId: 'singhania-harish', schemeId: 'hdfc-nifty50-index', folioNumber: '1011121314', units: u(10.8, 52.40), avgCostNav: 34, investedAmount: 7.02, currentValue: 10.8, xirr: 16.4, sipAmount: 250000, since: '2019-12-01' },
  { id: 'h039', familyId: 'singhania', memberId: 'singhania-harish', schemeId: 'mirae-large-cap', folioNumber: '2021222324', units: u(9.4, 128.70), avgCostNav: 86, investedAmount: 6.28, currentValue: 9.4, xirr: 18.6, sipAmount: 200000, since: '2020-01-01' },
  { id: 'h040', familyId: 'singhania', memberId: 'singhania-rekha', schemeId: 'sbi-equity-hybrid', folioNumber: '3031323334', units: u(8.6, 258.90), avgCostNav: 168, investedAmount: 5.59, currentValue: 8.6, xirr: 15.2, sipAmount: 150000, since: '2020-02-01' },
  { id: 'h041', familyId: 'singhania', memberId: 'singhania-harish', schemeId: 'icici-balanced-advantage', folioNumber: '4041424344', units: u(7.8, 68.90), avgCostNav: 47, investedAmount: 5.32, currentValue: 7.8, xirr: 13.6, sipAmount: 150000, since: '2019-11-01' },
  { id: 'h042', familyId: 'singhania', memberId: 'singhania-siddharth', schemeId: 'kotak-emerging-equity', folioNumber: '5051525354', units: u(6.4, 168.90), avgCostNav: 96, investedAmount: 3.63, currentValue: 6.4, xirr: 25.8, sipAmount: 100000, since: '2021-03-01' },
  { id: 'h043', familyId: 'singhania', memberId: 'singhania-harish', schemeId: 'hdfc-flexi-cap', folioNumber: '6061626364', units: u(5.4, 1845.20), avgCostNav: 1120, investedAmount: 3.28, currentValue: 5.4, xirr: 18.4, sipAmount: 100000, since: '2020-06-01' },
  { id: 'h044', familyId: 'singhania', memberId: 'singhania-harish', schemeId: 'icici-nifty-next50', folioNumber: '7071727374', units: u(4.8, 58.70), avgCostNav: 38, investedAmount: 3.12, currentValue: 4.8, xirr: 24.6, sipAmount: 0, since: '2021-01-01' },
  { id: 'h045', familyId: 'singhania', memberId: 'singhania-rekha', schemeId: 'kotak-corporate-bond', folioNumber: '8081828384', units: u(4.2, 3548.20), avgCostNav: 3220, investedAmount: 3.81, currentValue: 4.2, xirr: 7.4, sipAmount: 0, since: '2020-01-01' },
  { id: 'h046', familyId: 'singhania', memberId: 'singhania-harish', schemeId: 'hdfc-short-term-debt', folioNumber: '9091929394', units: u(4.0, 28.40), avgCostNav: 24, investedAmount: 3.38, currentValue: 4.0, xirr: 7.2, sipAmount: 0, since: '2019-12-01' },

  // ─── MALHOTRA FAMILY (₹42.8 Cr, aggressive) ───
  { id: 'h047', familyId: 'malhotra', memberId: 'malhotra-deepak', schemeId: 'parag-parikh-flexi-cap', folioNumber: '1112131415', units: u(9.2, 89.25), avgCostNav: 52, investedAmount: 5.35, currentValue: 9.2, xirr: 20.8, sipAmount: 200000, since: '2021-04-01' },
  { id: 'h048', familyId: 'malhotra', memberId: 'malhotra-deepak', schemeId: 'axis-midcap', folioNumber: '2223242526', units: u(8.4, 98.45), avgCostNav: 62, investedAmount: 5.29, currentValue: 8.4, xirr: 23.8, sipAmount: 150000, since: '2021-03-01' },
  { id: 'h049', familyId: 'malhotra', memberId: 'malhotra-kavita', schemeId: 'mirae-emerging-bluechip', folioNumber: '3334353637', units: u(7.6, 145.80), avgCostNav: 90, investedAmount: 4.69, currentValue: 7.6, xirr: 22.0, sipAmount: 150000, since: '2021-06-01' },
  { id: 'h050', familyId: 'malhotra', memberId: 'malhotra-deepak', schemeId: 'icici-value-discovery', folioNumber: '4445464748', units: u(6.2, 428.50), avgCostNav: 274, investedAmount: 3.96, currentValue: 6.2, xirr: 22.8, sipAmount: 100000, since: '2021-03-01' },
  { id: 'h051', familyId: 'malhotra', memberId: 'malhotra-deepak', schemeId: 'quant-active', folioNumber: '5556575859', units: u(5.4, 562.80), avgCostNav: 328, investedAmount: 3.14, currentValue: 5.4, xirr: 31.4, sipAmount: 75000, since: '2022-01-01' },
  { id: 'h052', familyId: 'malhotra', memberId: 'malhotra-kavita', schemeId: 'axis-esg', folioNumber: '6667686970', units: u(3.8, 24.50), avgCostNav: 15.5, investedAmount: 2.40, currentValue: 3.8, xirr: 16.8, sipAmount: 50000, since: '2022-04-01' },
  { id: 'h053', familyId: 'malhotra', memberId: 'malhotra-deepak', schemeId: 'hdfc-corporate-bond', folioNumber: '7778798081', units: u(2.2, 32.15), avgCostNav: 28.5, investedAmount: 1.95, currentValue: 2.2, xirr: 8.2, sipAmount: 0, since: '2021-03-01' },

  // ─── PATEL FAMILY (₹55.1 Cr, moderate) ───
  { id: 'h054', familyId: 'patel', memberId: 'patel-nitin', schemeId: 'sbi-bluechip', folioNumber: '1213141516', units: u(10.4, 78.35), avgCostNav: 50, investedAmount: 6.63, currentValue: 10.4, xirr: 18.4, sipAmount: 250000, since: '2020-07-01' },
  { id: 'h055', familyId: 'patel', memberId: 'patel-nitin', schemeId: 'hdfc-flexi-cap', folioNumber: '2324252627', units: u(9.2, 1845.20), avgCostNav: 1180, investedAmount: 5.88, currentValue: 9.2, xirr: 17.8, sipAmount: 200000, since: '2020-08-01' },
  { id: 'h056', familyId: 'patel', memberId: 'patel-shilpa', schemeId: 'mirae-large-cap', folioNumber: '3435363738', units: u(8.6, 128.70), avgCostNav: 84, investedAmount: 5.61, currentValue: 8.6, xirr: 19.4, sipAmount: 150000, since: '2020-09-01' },
  { id: 'h057', familyId: 'patel', memberId: 'patel-shilpa', schemeId: 'sbi-equity-hybrid', folioNumber: '4546474849', units: u(7.4, 258.90), avgCostNav: 168, investedAmount: 4.81, currentValue: 7.4, xirr: 15.4, sipAmount: 150000, since: '2020-10-01' },
  { id: 'h058', familyId: 'patel', memberId: 'patel-nitin', schemeId: 'uti-nifty50-index', folioNumber: '5657585960', units: u(6.8, 145.30), avgCostNav: 90, investedAmount: 4.21, currentValue: 6.8, xirr: 17.2, sipAmount: 150000, since: '2020-07-01' },
  { id: 'h059', familyId: 'patel', memberId: 'patel-nitin', schemeId: 'hdfc-short-term-debt', folioNumber: '6768697071', units: u(5.4, 28.40), avgCostNav: 24, investedAmount: 4.57, currentValue: 5.4, xirr: 7.2, sipAmount: 0, since: '2020-07-01' },
  { id: 'h060', familyId: 'patel', memberId: 'patel-shilpa', schemeId: 'kotak-corporate-bond', folioNumber: '7879808182', units: u(4.2, 3548.20), avgCostNav: 3200, investedAmount: 3.79, currentValue: 4.2, xirr: 7.6, sipAmount: 0, since: '2021-01-01' },
  { id: 'h061', familyId: 'patel', memberId: 'patel-ravi', schemeId: 'sbi-liquid', folioNumber: '8990919293', units: u(3.1, 3892.10), avgCostNav: 3740, investedAmount: 2.98, currentValue: 3.1, xirr: 7.1, sipAmount: 0, since: '2023-06-01' },

  // ─── GUPTA FAMILY (₹29.4 Cr, conservative) ───
  { id: 'h062', familyId: 'gupta', memberId: 'gupta-anil', schemeId: 'hdfc-nifty50-index', folioNumber: '1314151617', units: u(6.4, 52.40), avgCostNav: 36, investedAmount: 4.41, currentValue: 6.4, xirr: 14.6, sipAmount: 150000, since: '2022-03-01' },
  { id: 'h063', familyId: 'gupta', memberId: 'gupta-anil', schemeId: 'sbi-bluechip', folioNumber: '2425262728', units: u(5.8, 78.35), avgCostNav: 56, investedAmount: 4.14, currentValue: 5.8, xirr: 16.2, sipAmount: 100000, since: '2022-03-01' },
  { id: 'h064', familyId: 'gupta', memberId: 'gupta-anita', schemeId: 'icici-balanced-advantage', folioNumber: '3536373839', units: u(4.6, 68.90), avgCostNav: 52, investedAmount: 3.47, currentValue: 4.6, xirr: 12.4, sipAmount: 100000, since: '2022-02-01' },
  { id: 'h065', familyId: 'gupta', memberId: 'gupta-anil', schemeId: 'kotak-corporate-bond', folioNumber: '4647484950', units: u(4.2, 3548.20), avgCostNav: 3280, investedAmount: 3.87, currentValue: 4.2, xirr: 7.6, sipAmount: 0, since: '2022-03-01' },
  { id: 'h066', familyId: 'gupta', memberId: 'gupta-anita', schemeId: 'hdfc-short-term-debt', folioNumber: '5758596061', units: u(3.8, 28.40), avgCostNav: 24.8, investedAmount: 3.32, currentValue: 3.8, xirr: 7.0, sipAmount: 0, since: '2022-02-01' },
  { id: 'h067', familyId: 'gupta', memberId: 'gupta-anil', schemeId: 'hdfc-corporate-bond', folioNumber: '6869707172', units: u(2.8, 32.15), avgCostNav: 28.4, investedAmount: 2.48, currentValue: 2.8, xirr: 8.1, sipAmount: 0, since: '2022-03-01' },
  { id: 'h068', familyId: 'gupta', memberId: 'gupta-anil', schemeId: 'sbi-liquid', folioNumber: '7980818283', units: u(1.8, 3892.10), avgCostNav: 3760, investedAmount: 1.74, currentValue: 1.8, xirr: 7.1, sipAmount: 0, since: '2023-01-01' },

  // ─── JOSHI FAMILY (₹36.8 Cr, moderate) ───
  { id: 'h069', familyId: 'joshi', memberId: 'joshi-mahesh', schemeId: 'mirae-large-cap', folioNumber: '1415161718', units: u(7.8, 128.70), avgCostNav: 84, investedAmount: 5.09, currentValue: 7.8, xirr: 19.4, sipAmount: 200000, since: '2021-09-01' },
  { id: 'h070', familyId: 'joshi', memberId: 'joshi-mahesh', schemeId: 'hdfc-flexi-cap', folioNumber: '2526272829', units: u(6.4, 1845.20), avgCostNav: 1240, investedAmount: 4.30, currentValue: 6.4, xirr: 17.2, sipAmount: 150000, since: '2021-09-01' },
  { id: 'h071', familyId: 'joshi', memberId: 'joshi-sneha', schemeId: 'parag-parikh-flexi-cap', folioNumber: '3637383940', units: u(5.8, 89.25), avgCostNav: 60, investedAmount: 3.89, currentValue: 5.8, xirr: 18.6, sipAmount: 100000, since: '2021-10-01' },
  { id: 'h072', familyId: 'joshi', memberId: 'joshi-mahesh', schemeId: 'sbi-equity-hybrid', folioNumber: '4748495051', units: u(4.8, 258.90), avgCostNav: 178, investedAmount: 3.31, currentValue: 4.8, xirr: 14.8, sipAmount: 100000, since: '2021-09-01' },
  { id: 'h073', familyId: 'joshi', memberId: 'joshi-sneha', schemeId: 'kotak-emerging-equity', folioNumber: '5859606162', units: u(4.2, 168.90), avgCostNav: 110, investedAmount: 2.73, currentValue: 4.2, xirr: 24.4, sipAmount: 75000, since: '2022-01-01' },
  { id: 'h074', familyId: 'joshi', memberId: 'joshi-mahesh', schemeId: 'hdfc-short-term-debt', folioNumber: '6970717273', units: u(3.8, 28.40), avgCostNav: 24.5, investedAmount: 3.28, currentValue: 3.8, xirr: 7.2, sipAmount: 0, since: '2021-09-01' },
  { id: 'h075', familyId: 'joshi', memberId: 'joshi-mahesh', schemeId: 'sbi-liquid', folioNumber: '7081828384', units: u(2.0, 3892.10), avgCostNav: 3760, investedAmount: 1.93, currentValue: 2.0, xirr: 7.1, sipAmount: 0, since: '2023-06-01' },
  { id: 'h076', familyId: 'joshi', memberId: 'joshi-sneha', schemeId: 'mirae-tax-saver', folioNumber: '8192939495', units: u(2.0, 38.90), avgCostNav: 25, investedAmount: 1.29, currentValue: 2.0, xirr: 21.4, sipAmount: 50000, since: '2022-04-01' },

  // ─── BHATIA FAMILY (₹52.9 Cr, aggressive) ───
  { id: 'h077', familyId: 'bhatia', memberId: 'bhatia-sanjeev', schemeId: 'hdfc-flexi-cap', folioNumber: '1516171819', units: u(10.4, 1845.20), avgCostNav: 1140, investedAmount: 6.43, currentValue: 10.4, xirr: 19.2, sipAmount: 250000, since: '2019-01-01' },
  { id: 'h078', familyId: 'bhatia', memberId: 'bhatia-sanjeev', schemeId: 'mirae-emerging-bluechip', folioNumber: '2627282930', units: u(9.2, 145.80), avgCostNav: 88, investedAmount: 5.55, currentValue: 9.2, xirr: 22.4, sipAmount: 200000, since: '2019-02-01' },
  { id: 'h079', familyId: 'bhatia', memberId: 'bhatia-ritu', schemeId: 'axis-midcap', folioNumber: '3738394041', units: u(8.4, 98.45), avgCostNav: 56, investedAmount: 4.79, currentValue: 8.4, xirr: 25.4, sipAmount: 150000, since: '2019-06-01' },
  { id: 'h080', familyId: 'bhatia', memberId: 'bhatia-sanjeev', schemeId: 'dsp-midcap', folioNumber: '4849505152', units: u(7.2, 192.40), avgCostNav: 112, investedAmount: 4.19, currentValue: 7.2, xirr: 24.2, sipAmount: 150000, since: '2020-01-01' },
  { id: 'h081', familyId: 'bhatia', memberId: 'bhatia-rahul', schemeId: 'icici-value-discovery', folioNumber: '5960616263', units: u(6.4, 428.50), avgCostNav: 268, investedAmount: 4.00, currentValue: 6.4, xirr: 24.0, sipAmount: 100000, since: '2021-01-01' },
  { id: 'h082', familyId: 'bhatia', memberId: 'bhatia-ritu', schemeId: 'sbi-equity-hybrid', folioNumber: '6071727374', units: u(5.4, 258.90), avgCostNav: 170, investedAmount: 3.55, currentValue: 5.4, xirr: 15.8, sipAmount: 100000, since: '2020-06-01' },
  { id: 'h083', familyId: 'bhatia', memberId: 'bhatia-sanjeev', schemeId: 'kotak-corporate-bond', folioNumber: '7182838485', units: u(3.8, 3548.20), avgCostNav: 3190, investedAmount: 3.42, currentValue: 3.8, xirr: 7.6, sipAmount: 0, since: '2019-01-01' },
  { id: 'h084', familyId: 'bhatia', memberId: 'bhatia-sanjeev', schemeId: 'sbi-liquid', folioNumber: '8293949596', units: u(2.1, 3892.10), avgCostNav: 3740, investedAmount: 2.02, currentValue: 2.1, xirr: 7.1, sipAmount: 0, since: '2023-03-01' },
];

export const getHoldingsByFamily = (familyId: string) =>
  HOLDINGS.filter(h => h.familyId === familyId);

export const getHoldingsByScheme = (schemeId: string) =>
  HOLDINGS.filter(h => h.schemeId === schemeId);
