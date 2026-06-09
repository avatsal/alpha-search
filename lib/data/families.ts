export interface Member {
  id: string;
  familyId: string;
  name: string;
  relation: string;
  pan: string;
  age: number;
  email: string;
}

export interface Family {
  id: string;
  name: string;
  primaryContact: string;
  advisor: string;
  riskProfile: 'conservative' | 'moderate' | 'aggressive';
  onboardedAt: string;
  city: string;
  industry: string;
  members: Member[];
  totalAum: number; // in Cr
}

export const FAMILIES: Family[] = [
  {
    id: 'mehta',
    name: 'Mehta Family',
    primaryContact: 'Rajesh Mehta',
    advisor: 'Aryan Kapoor',
    riskProfile: 'aggressive',
    onboardedAt: '2019-04-15',
    city: 'Mumbai',
    industry: 'Manufacturing',
    totalAum: 48.5,
    members: [
      { id: 'mehta-rajesh', familyId: 'mehta', name: 'Rajesh Mehta', relation: 'Primary', pan: 'ABCPM1234R', age: 52, email: 'rajesh.mehta@mehtagroup.in' },
      { id: 'mehta-priya', familyId: 'mehta', name: 'Priya Mehta', relation: 'Spouse', pan: 'ABCPM5678S', age: 48, email: 'priya.mehta@gmail.com' },
      { id: 'mehta-arjun', familyId: 'mehta', name: 'Arjun Mehta', relation: 'Son', pan: 'ABCPM9012T', age: 24, email: 'arjun.mehta@gmail.com' },
    ],
  },
  {
    id: 'kapoor',
    name: 'Kapoor Family',
    primaryContact: 'Sunil Kapoor',
    advisor: 'Priyanka Singh',
    riskProfile: 'moderate',
    onboardedAt: '2018-07-22',
    city: 'Delhi',
    industry: 'Pharmaceuticals',
    totalAum: 72.3,
    members: [
      { id: 'kapoor-sunil', familyId: 'kapoor', name: 'Sunil Kapoor', relation: 'Primary', pan: 'ADFPK4521L', age: 58, email: 'sunil.kapoor@kapoorpharma.com' },
      { id: 'kapoor-meena', familyId: 'kapoor', name: 'Meena Kapoor', relation: 'Spouse', pan: 'ADFPK7823M', age: 54, email: 'meena.kapoor@gmail.com' },
      { id: 'kapoor-ananya', familyId: 'kapoor', name: 'Ananya Kapoor', relation: 'Daughter', pan: 'ADFPK1156N', age: 28, email: 'ananya.kapoor@gmail.com' },
      { id: 'kapoor-vikash', familyId: 'kapoor', name: 'Vikash Kapoor', relation: 'Son', pan: 'ADFPK3389P', age: 26, email: 'vikash.kapoor@gmail.com' },
    ],
  },
  {
    id: 'sharma',
    name: 'Sharma Family',
    primaryContact: 'Vikram Sharma',
    advisor: 'Rohan Verma',
    riskProfile: 'moderate',
    onboardedAt: '2020-01-10',
    city: 'Pune',
    industry: 'Real Estate',
    totalAum: 38.2,
    members: [
      { id: 'sharma-vikram', familyId: 'sharma', name: 'Vikram Sharma', relation: 'Primary', pan: 'BGJPS8821K', age: 45, email: 'vikram.sharma@sharmarealty.com' },
      { id: 'sharma-neha', familyId: 'sharma', name: 'Neha Sharma', relation: 'Spouse', pan: 'BGJPS2234L', age: 42, email: 'neha.sharma@gmail.com' },
    ],
  },
  {
    id: 'agarwal',
    name: 'Agarwal Family',
    primaryContact: 'Ramesh Agarwal',
    advisor: 'Aryan Kapoor',
    riskProfile: 'aggressive',
    onboardedAt: '2017-09-05',
    city: 'Ahmedabad',
    industry: 'Textiles',
    totalAum: 86.7,
    members: [
      { id: 'agarwal-ramesh', familyId: 'agarwal', name: 'Ramesh Agarwal', relation: 'Primary', pan: 'CHLRA7734Q', age: 62, email: 'ramesh@agco.in' },
      { id: 'agarwal-sunita', familyId: 'agarwal', name: 'Sunita Agarwal', relation: 'Spouse', pan: 'CHLRA1128R', age: 58, email: 'sunita.agarwal@gmail.com' },
      { id: 'agarwal-rohit', familyId: 'agarwal', name: 'Rohit Agarwal', relation: 'Son', pan: 'CHLRA5521S', age: 34, email: 'rohit.agarwal@agco.in' },
      { id: 'agarwal-pooja', familyId: 'agarwal', name: 'Pooja Agarwal', relation: 'Daughter', pan: 'CHLRA8873T', age: 30, email: 'pooja.agarwal@gmail.com' },
    ],
  },
  {
    id: 'singhania',
    name: 'Singhania Family',
    primaryContact: 'Harish Singhania',
    advisor: 'Priyanka Singh',
    riskProfile: 'moderate',
    onboardedAt: '2019-11-18',
    city: 'Kolkata',
    industry: 'Textile & Retail',
    totalAum: 61.4,
    members: [
      { id: 'singhania-harish', familyId: 'singhania', name: 'Harish Singhania', relation: 'Primary', pan: 'DJKSH4412U', age: 56, email: 'harish@singhaniatex.com' },
      { id: 'singhania-rekha', familyId: 'singhania', name: 'Rekha Singhania', relation: 'Spouse', pan: 'DJKSH7765V', age: 52, email: 'rekha.singhania@gmail.com' },
      { id: 'singhania-siddharth', familyId: 'singhania', name: 'Siddharth Singhania', relation: 'Son', pan: 'DJKSH0019W', age: 29, email: 'siddharth.singhania@singhaniatex.com' },
    ],
  },
  {
    id: 'malhotra',
    name: 'Malhotra Family',
    primaryContact: 'Deepak Malhotra',
    advisor: 'Rohan Verma',
    riskProfile: 'aggressive',
    onboardedAt: '2021-03-08',
    city: 'Bangalore',
    industry: 'Technology',
    totalAum: 42.8,
    members: [
      { id: 'malhotra-deepak', familyId: 'malhotra', name: 'Deepak Malhotra', relation: 'Primary', pan: 'EFKDM3356X', age: 42, email: 'deepak@techstart.io' },
      { id: 'malhotra-kavita', familyId: 'malhotra', name: 'Kavita Malhotra', relation: 'Spouse', pan: 'EFKDM6689Y', age: 39, email: 'kavita.malhotra@gmail.com' },
    ],
  },
  {
    id: 'patel',
    name: 'Patel Family',
    primaryContact: 'Nitin Patel',
    advisor: 'Aryan Kapoor',
    riskProfile: 'moderate',
    onboardedAt: '2020-06-25',
    city: 'Surat',
    industry: 'Hospitality',
    totalAum: 55.1,
    members: [
      { id: 'patel-nitin', familyId: 'patel', name: 'Nitin Patel', relation: 'Primary', pan: 'FGHPN9921Z', age: 50, email: 'nitin@patelhotels.com' },
      { id: 'patel-shilpa', familyId: 'patel', name: 'Shilpa Patel', relation: 'Spouse', pan: 'FGHPN2274A', age: 46, email: 'shilpa.patel@gmail.com' },
      { id: 'patel-ravi', familyId: 'patel', name: 'Ravi Patel', relation: 'Son', pan: 'FGHPN5527B', age: 22, email: 'ravi.patel@gmail.com' },
    ],
  },
  {
    id: 'gupta',
    name: 'Gupta Family',
    primaryContact: 'Anil Gupta',
    advisor: 'Priyanka Singh',
    riskProfile: 'conservative',
    onboardedAt: '2022-02-14',
    city: 'Jaipur',
    industry: 'Finance & CA',
    totalAum: 29.4,
    members: [
      { id: 'gupta-anil', familyId: 'gupta', name: 'Anil Gupta', relation: 'Primary', pan: 'GHLAG1178C', age: 55, email: 'anil@guptaca.in' },
      { id: 'gupta-anita', familyId: 'gupta', name: 'Anita Gupta', relation: 'Spouse', pan: 'GHLAG4431D', age: 51, email: 'anita.gupta@gmail.com' },
    ],
  },
  {
    id: 'joshi',
    name: 'Joshi Family',
    primaryContact: 'Mahesh Joshi',
    advisor: 'Rohan Verma',
    riskProfile: 'moderate',
    onboardedAt: '2021-08-30',
    city: 'Chennai',
    industry: 'Healthcare',
    totalAum: 36.8,
    members: [
      { id: 'joshi-mahesh', familyId: 'joshi', name: 'Mahesh Joshi', relation: 'Primary', pan: 'HIKJM7784E', age: 48, email: 'dr.mahesh@healthclinic.in' },
      { id: 'joshi-sneha', familyId: 'joshi', name: 'Sneha Joshi', relation: 'Spouse', pan: 'HIKJM1137F', age: 44, email: 'sneha.joshi@gmail.com' },
    ],
  },
  {
    id: 'bhatia',
    name: 'Bhatia Family',
    primaryContact: 'Sanjeev Bhatia',
    advisor: 'Aryan Kapoor',
    riskProfile: 'aggressive',
    onboardedAt: '2018-12-03',
    city: 'Mumbai',
    industry: 'Commodities Trading',
    totalAum: 52.9,
    members: [
      { id: 'bhatia-sanjeev', familyId: 'bhatia', name: 'Sanjeev Bhatia', relation: 'Primary', pan: 'IJLSB5538G', age: 54, email: 'sanjeev@bhatiaglobal.com' },
      { id: 'bhatia-ritu', familyId: 'bhatia', name: 'Ritu Bhatia', relation: 'Spouse', pan: 'IJLSB8891H', age: 50, email: 'ritu.bhatia@gmail.com' },
      { id: 'bhatia-rahul', familyId: 'bhatia', name: 'Rahul Bhatia', relation: 'Son', pan: 'IJLSB2244I', age: 26, email: 'rahul.bhatia@bhatiaglobal.com' },
    ],
  },
];

export const getFamilyById = (id: string) => FAMILIES.find(f => f.id === id);

export const ADVISORS = ['Aryan Kapoor', 'Priyanka Singh', 'Rohan Verma'];
