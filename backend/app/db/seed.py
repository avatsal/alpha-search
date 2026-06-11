"""
Seed data for all 4 demo scenarios.
Run once on startup; skips if data already exists.
"""
import json
from sqlmodel import Session, select
from app.models.nodes import MFScheme, Family, Individual, LegalEntity, Holding
from app.models.edges import Relationship
from app.models.metrics import MonthlyMetric, ScenarioMeta
from app.models.assets import (
    DirectEquity, PMS, AIF, FixedDeposit, Insurance, SchemeHolding, Goal
)
from app.models.graph import GraphNode, GraphEdge


# ─────────────────────────────────────────────────────────────────────────────
# HELPERS
# ─────────────────────────────────────────────────────────────────────────────

def u(cv_cr: float, nav: float) -> float:
    """Units from current value (₹ Cr) and NAV (₹)."""
    return round((cv_cr * 1e7) / nav, 2)


MONTHS = ["Jul-25", "Aug-25", "Sep-25", "Oct-25", "Nov-25", "Dec-25",
          "Jan-26", "Feb-26", "Mar-26", "Apr-26", "May-26", "Jun-26"]


# ─────────────────────────────────────────────────────────────────────────────
# SCHEME MASTER  (shared across all scenarios)
# ─────────────────────────────────────────────────────────────────────────────

SCHEMES = [
    MFScheme(id="hdfc-flexi-cap", name="HDFC Flexi Cap Fund Direct Growth", short_name="HDFC Flexi Cap",
             amc="HDFC AMC", category="equity", subcategory="Flexi Cap", nav=1845.20,
             advisory_fee_rate=0.65, benchmark_index="NIFTY 500 TRI",
             one_year_return=22.4, three_year_return=18.6, five_year_return=21.2, risk_level="very-high",
             market_cap_focus="multi", sector_focus="diversified"),
    MFScheme(id="hdfc-nifty50-index", name="HDFC Nifty 50 Index Fund Direct Growth", short_name="HDFC Nifty 50 Index",
             amc="HDFC AMC", category="index", subcategory="Large Cap Index", nav=52.40,
             advisory_fee_rate=0.10, benchmark_index="NIFTY 50 TRI",
             one_year_return=18.2, three_year_return=15.4, five_year_return=17.8, risk_level="high",
             market_cap_focus="large", sector_focus="diversified"),
    MFScheme(id="hdfc-short-term-debt", name="HDFC Short Term Debt Fund Direct Growth", short_name="HDFC Short Term Debt",
             amc="HDFC AMC", category="debt", subcategory="Short Duration", nav=28.40,
             advisory_fee_rate=0.25, benchmark_index="NIFTY Short Duration Debt Index",
             one_year_return=7.4, three_year_return=6.8, five_year_return=7.2, risk_level="low",
             market_cap_focus="", sector_focus=""),
    MFScheme(id="hdfc-corporate-bond", name="HDFC Corporate Bond Fund Direct Growth", short_name="HDFC Corporate Bond",
             amc="HDFC AMC", category="debt", subcategory="Corporate Bond", nav=32.15,
             advisory_fee_rate=0.25, benchmark_index="NIFTY Corporate Bond Index",
             one_year_return=8.1, three_year_return=7.2, five_year_return=7.8, risk_level="low",
             market_cap_focus="", sector_focus=""),
    MFScheme(id="sbi-bluechip", name="SBI Bluechip Fund Direct Growth", short_name="SBI Bluechip",
             amc="SBI Mutual Fund", category="equity", subcategory="Large Cap", nav=78.35,
             advisory_fee_rate=0.65, benchmark_index="S&P BSE 100 TRI",
             one_year_return=19.8, three_year_return=16.4, five_year_return=18.9, risk_level="high",
             market_cap_focus="large", sector_focus="diversified"),
    MFScheme(id="sbi-equity-hybrid", name="SBI Equity Hybrid Fund Direct Growth", short_name="SBI Equity Hybrid",
             amc="SBI Mutual Fund", category="hybrid", subcategory="Equity Hybrid", nav=258.90,
             advisory_fee_rate=0.50, benchmark_index="CRISIL Hybrid 35+65 Aggressive Index",
             one_year_return=16.4, three_year_return=14.2, five_year_return=16.8, risk_level="high",
             market_cap_focus="multi", sector_focus="diversified"),
    MFScheme(id="sbi-liquid", name="SBI Liquid Fund Direct Growth", short_name="SBI Liquid",
             amc="SBI Mutual Fund", category="liquid", subcategory="Liquid", nav=3892.10,
             advisory_fee_rate=0.05, benchmark_index="NIFTY Liquid Index",
             one_year_return=7.1, three_year_return=6.4, five_year_return=6.2, risk_level="low",
             market_cap_focus="", sector_focus=""),
    MFScheme(id="mirae-large-cap", name="Mirae Asset Large Cap Fund Direct Growth", short_name="Mirae Asset Large Cap",
             amc="Mirae Asset", category="equity", subcategory="Large Cap", nav=128.70,
             advisory_fee_rate=0.65, benchmark_index="NIFTY 100 TRI",
             one_year_return=21.2, three_year_return=17.8, five_year_return=20.4, risk_level="high",
             market_cap_focus="large", sector_focus="diversified"),
    MFScheme(id="mirae-emerging-bluechip", name="Mirae Asset Emerging Bluechip Direct Growth", short_name="Mirae Emerging Bluechip",
             amc="Mirae Asset", category="equity", subcategory="Large & Mid Cap", nav=145.80,
             advisory_fee_rate=0.65, benchmark_index="NIFTY Large Midcap 250 TRI",
             one_year_return=24.6, three_year_return=20.4, five_year_return=22.8, risk_level="very-high",
             market_cap_focus="multi", sector_focus="diversified"),
    MFScheme(id="mirae-tax-saver", name="Mirae Asset Tax Saver Fund Direct Growth", short_name="Mirae Asset ELSS",
             amc="Mirae Asset", category="elss", subcategory="ELSS", nav=38.90,
             advisory_fee_rate=0.60, benchmark_index="NIFTY 500 TRI",
             one_year_return=22.1, three_year_return=18.2, five_year_return=20.8, risk_level="very-high",
             market_cap_focus="multi", sector_focus="diversified"),
    MFScheme(id="axis-midcap", name="Axis Midcap Fund Direct Growth", short_name="Axis Midcap",
             amc="Axis AMC", category="equity", subcategory="Mid Cap", nav=98.45,
             advisory_fee_rate=0.65, benchmark_index="NIFTY Midcap 150 TRI",
             one_year_return=28.4, three_year_return=22.6, five_year_return=25.4, risk_level="very-high",
             market_cap_focus="mid", sector_focus="diversified"),
    MFScheme(id="axis-small-cap", name="Axis Small Cap Fund Direct Growth", short_name="Axis Small Cap",
             amc="Axis AMC", category="equity", subcategory="Small Cap", nav=112.30,
             advisory_fee_rate=0.65, benchmark_index="NIFTY Smallcap 250 TRI",
             one_year_return=32.8, three_year_return=26.4, five_year_return=29.2, risk_level="very-high",
             market_cap_focus="small", sector_focus="diversified"),
    MFScheme(id="axis-esg", name="Axis ESG Equity Fund Direct Growth", short_name="Axis ESG Equity",
             amc="Axis AMC", category="equity", subcategory="Thematic / ESG", nav=24.50,
             advisory_fee_rate=0.60, benchmark_index="NIFTY 100 ESG TRI",
             one_year_return=18.6, three_year_return=15.8, five_year_return=17.4, risk_level="high",
             market_cap_focus="large", sector_focus="diversified"),
    MFScheme(id="kotak-emerging-equity", name="Kotak Emerging Equity Fund Direct Growth", short_name="Kotak Emerging Equity",
             amc="Kotak AMC", category="equity", subcategory="Mid Cap", nav=168.90,
             advisory_fee_rate=0.65, benchmark_index="NIFTY Midcap 150 TRI",
             one_year_return=27.2, three_year_return=22.0, five_year_return=24.8, risk_level="very-high",
             market_cap_focus="mid", sector_focus="diversified"),
    MFScheme(id="kotak-corporate-bond", name="Kotak Corporate Bond Fund Direct Growth", short_name="Kotak Corporate Bond",
             amc="Kotak AMC", category="debt", subcategory="Corporate Bond", nav=3548.20,
             advisory_fee_rate=0.25, benchmark_index="NIFTY Corporate Bond Index",
             one_year_return=8.4, three_year_return=7.4, five_year_return=7.9, risk_level="low",
             market_cap_focus="", sector_focus=""),
    MFScheme(id="icici-balanced-advantage", name="ICICI Pru Balanced Advantage Direct Growth", short_name="ICICI BAF",
             amc="ICICI Prudential", category="hybrid", subcategory="Balanced Advantage", nav=68.90,
             advisory_fee_rate=0.50, benchmark_index="CRISIL Hybrid 50+50 Moderate Index",
             one_year_return=14.8, three_year_return=12.6, five_year_return=14.4, risk_level="moderate",
             market_cap_focus="multi", sector_focus="diversified"),
    MFScheme(id="icici-value-discovery", name="ICICI Pru Value Discovery Direct Growth", short_name="ICICI Value Discovery",
             amc="ICICI Prudential", category="equity", subcategory="Value", nav=428.50,
             advisory_fee_rate=0.65, benchmark_index="NIFTY 500 Value 50 TRI",
             one_year_return=25.4, three_year_return=20.8, five_year_return=23.6, risk_level="very-high",
             market_cap_focus="multi", sector_focus="diversified"),
    MFScheme(id="icici-nifty-next50", name="ICICI Pru Nifty Next 50 Index Direct Growth", short_name="ICICI Nifty Next 50",
             amc="ICICI Prudential", category="index", subcategory="Large Cap Index", nav=58.70,
             advisory_fee_rate=0.10, benchmark_index="NIFTY Next 50 TRI",
             one_year_return=26.2, three_year_return=18.4, five_year_return=20.6, risk_level="high",
             market_cap_focus="large", sector_focus="diversified"),
    MFScheme(id="parag-parikh-flexi-cap", name="Parag Parikh Flexi Cap Direct Growth", short_name="PPFAS Flexi Cap",
             amc="PPFAS AMC", category="equity", subcategory="Flexi Cap", nav=89.25,
             advisory_fee_rate=0.65, benchmark_index="NIFTY 500 TRI",
             one_year_return=20.8, three_year_return=17.4, five_year_return=19.8, risk_level="very-high",
             market_cap_focus="multi", sector_focus="diversified"),
    MFScheme(id="nippon-growth", name="Nippon India Growth Direct Growth", short_name="Nippon India Growth",
             amc="Nippon India", category="equity", subcategory="Mid Cap", nav=4275.80,
             advisory_fee_rate=0.65, benchmark_index="NIFTY Midcap 150 TRI",
             one_year_return=29.6, three_year_return=24.2, five_year_return=26.8, risk_level="very-high",
             market_cap_focus="mid", sector_focus="diversified"),
    MFScheme(id="uti-nifty50-index", name="UTI Nifty 50 Index Direct Growth", short_name="UTI Nifty 50 Index",
             amc="UTI AMC", category="index", subcategory="Large Cap Index", nav=145.30,
             advisory_fee_rate=0.10, benchmark_index="NIFTY 50 TRI",
             one_year_return=18.4, three_year_return=15.6, five_year_return=18.0, risk_level="high",
             market_cap_focus="large", sector_focus="diversified"),
    MFScheme(id="dsp-midcap", name="DSP Midcap Direct Growth", short_name="DSP Midcap",
             amc="DSP Mutual Fund", category="equity", subcategory="Mid Cap", nav=192.40,
             advisory_fee_rate=0.65, benchmark_index="NIFTY Midcap 150 TRI",
             one_year_return=26.8, three_year_return=21.4, five_year_return=23.8, risk_level="very-high",
             market_cap_focus="mid", sector_focus="diversified"),
    MFScheme(id="franklin-prima", name="Franklin India Prima Direct Growth", short_name="Franklin India Prima",
             amc="Franklin Templeton", category="equity", subcategory="Mid Cap", nav=2485.30,
             advisory_fee_rate=0.65, benchmark_index="NIFTY Midcap 150 TRI",
             one_year_return=28.0, three_year_return=22.8, five_year_return=25.2, risk_level="very-high",
             market_cap_focus="mid", sector_focus="diversified"),
    MFScheme(id="pgim-midcap", name="PGIM India Midcap Opportunities Direct Growth", short_name="PGIM Midcap",
             amc="PGIM India", category="equity", subcategory="Mid Cap", nav=55.80,
             advisory_fee_rate=0.65, benchmark_index="NIFTY Midcap 150 TRI",
             one_year_return=30.4, three_year_return=24.6, five_year_return=27.4, risk_level="very-high",
             market_cap_focus="mid", sector_focus="diversified"),
    MFScheme(id="quant-active", name="Quant Active Fund Direct Growth", short_name="Quant Active",
             amc="Quant AMC", category="equity", subcategory="Multi Cap", nav=562.80,
             advisory_fee_rate=0.65, benchmark_index="NIFTY 500 Multicap 50:25:25 TRI",
             one_year_return=34.2, three_year_return=28.6, five_year_return=31.4, risk_level="very-high",
             market_cap_focus="multi", sector_focus="diversified"),
    # Additional MF schemes needed for Sharma HUF mid-cap holdings
    MFScheme(id="mirae-mid-cap", name="Mirae Asset Mid Cap Fund Direct Growth", short_name="Mirae Asset Mid Cap",
             amc="Mirae Asset", category="equity", subcategory="Mid Cap", nav=68.00,
             advisory_fee_rate=0.65, benchmark_index="NIFTY Midcap 150 TRI",
             one_year_return=26.4, three_year_return=21.8, five_year_return=24.2, risk_level="very-high",
             market_cap_focus="mid", sector_focus="diversified"),
    MFScheme(id="sbi-magnum-mid-cap", name="SBI Magnum Mid Cap Direct Growth", short_name="SBI Magnum Mid Cap",
             amc="SBI Mutual Fund", category="equity", subcategory="Mid Cap", nav=62.00,
             advisory_fee_rate=0.65, benchmark_index="NIFTY Midcap 150 TRI",
             one_year_return=25.8, three_year_return=20.4, five_year_return=23.6, risk_level="very-high",
             market_cap_focus="mid", sector_focus="diversified"),
]


# ─────────────────────────────────────────────────────────────────────────────
# SCENARIO 1: BOUTIQUE FIRM
# ─────────────────────────────────────────────────────────────────────────────

def _boutique_families():
    S = "boutique"
    return [
        Family(id=f"{S}_mehta", scenario=S, slug="mehta", name="Mehta Family", primary_contact="Rajesh Mehta",
               advisor="Aryan Kapoor", risk_profile="aggressive", onboarded_at="2019-04-15",
               city="Mumbai", industry="Manufacturing", total_aum=48.5),
        Family(id=f"{S}_kapoor", scenario=S, slug="kapoor", name="Kapoor Family", primary_contact="Sunil Kapoor",
               advisor="Priyanka Singh", risk_profile="moderate", onboarded_at="2018-07-22",
               city="Delhi", industry="Pharmaceuticals", total_aum=72.3),
        Family(id=f"{S}_sharma", scenario=S, slug="sharma", name="Sharma Family", primary_contact="Vikram Sharma",
               advisor="Rohan Verma", risk_profile="moderate", onboarded_at="2020-01-10",
               city="Pune", industry="Real Estate", total_aum=38.2),
        Family(id=f"{S}_agarwal", scenario=S, slug="agarwal", name="Agarwal Family", primary_contact="Ramesh Agarwal",
               advisor="Aryan Kapoor", risk_profile="aggressive", onboarded_at="2017-09-05",
               city="Ahmedabad", industry="Textiles", total_aum=86.7),
        Family(id=f"{S}_singhania", scenario=S, slug="singhania", name="Singhania Family", primary_contact="Harish Singhania",
               advisor="Priyanka Singh", risk_profile="moderate", onboarded_at="2019-11-18",
               city="Kolkata", industry="Textile & Retail", total_aum=61.4),
        Family(id=f"{S}_malhotra", scenario=S, slug="malhotra", name="Malhotra Family", primary_contact="Deepak Malhotra",
               advisor="Rohan Verma", risk_profile="aggressive", onboarded_at="2021-03-08",
               city="Bangalore", industry="Technology", total_aum=42.8),
        Family(id=f"{S}_patel", scenario=S, slug="patel", name="Patel Family", primary_contact="Nitin Patel",
               advisor="Aryan Kapoor", risk_profile="moderate", onboarded_at="2020-06-25",
               city="Surat", industry="Hospitality", total_aum=55.1),
        Family(id=f"{S}_gupta", scenario=S, slug="gupta", name="Gupta Family", primary_contact="Anil Gupta",
               advisor="Priyanka Singh", risk_profile="conservative", onboarded_at="2022-02-14",
               city="Jaipur", industry="Finance & CA", total_aum=29.4),
        Family(id=f"{S}_joshi", scenario=S, slug="joshi", name="Joshi Family", primary_contact="Mahesh Joshi",
               advisor="Rohan Verma", risk_profile="moderate", onboarded_at="2021-08-30",
               city="Chennai", industry="Healthcare", total_aum=36.8),
        Family(id=f"{S}_bhatia", scenario=S, slug="bhatia", name="Bhatia Family", primary_contact="Sanjeev Bhatia",
               advisor="Aryan Kapoor", risk_profile="aggressive", onboarded_at="2018-12-03",
               city="Mumbai", industry="Commodities Trading", total_aum=52.9),
    ]


def _boutique_individuals():
    S = "boutique"
    return [
        Individual(id=f"{S}_mehta_rajesh", scenario=S, family_id=f"{S}_mehta", name="Rajesh Mehta", relation="Primary", pan="ABCPM1234R", age=52, email="rajesh.mehta@mehtagroup.in"),
        Individual(id=f"{S}_mehta_priya", scenario=S, family_id=f"{S}_mehta", name="Priya Mehta", relation="Spouse", pan="ABCPM5678S", age=48, email="priya.mehta@gmail.com"),
        Individual(id=f"{S}_mehta_arjun", scenario=S, family_id=f"{S}_mehta", name="Arjun Mehta", relation="Son", pan="ABCPM9012T", age=24, email="arjun.mehta@gmail.com"),
        Individual(id=f"{S}_kapoor_sunil", scenario=S, family_id=f"{S}_kapoor", name="Sunil Kapoor", relation="Primary", pan="ADFPK4521L", age=58, email="sunil.kapoor@kapoorpharma.com"),
        Individual(id=f"{S}_kapoor_meena", scenario=S, family_id=f"{S}_kapoor", name="Meena Kapoor", relation="Spouse", pan="ADFPK7823M", age=54, email="meena.kapoor@gmail.com"),
        Individual(id=f"{S}_kapoor_ananya", scenario=S, family_id=f"{S}_kapoor", name="Ananya Kapoor", relation="Daughter", pan="ADFPK1156N", age=28, email="ananya.kapoor@gmail.com"),
        Individual(id=f"{S}_kapoor_vikash", scenario=S, family_id=f"{S}_kapoor", name="Vikash Kapoor", relation="Son", pan="ADFPK3389P", age=26, email="vikash.kapoor@gmail.com"),
        Individual(id=f"{S}_sharma_vikram", scenario=S, family_id=f"{S}_sharma", name="Vikram Sharma", relation="Primary", pan="BGJPS8821K", age=45, email="vikram.sharma@sharmarealty.com"),
        Individual(id=f"{S}_sharma_neha", scenario=S, family_id=f"{S}_sharma", name="Neha Sharma", relation="Spouse", pan="BGJPS2234L", age=42, email="neha.sharma@gmail.com"),
        Individual(id=f"{S}_agarwal_ramesh", scenario=S, family_id=f"{S}_agarwal", name="Ramesh Agarwal", relation="Primary", pan="CHLRA7734Q", age=62, email="ramesh@agco.in"),
        Individual(id=f"{S}_agarwal_sunita", scenario=S, family_id=f"{S}_agarwal", name="Sunita Agarwal", relation="Spouse", pan="CHLRA1128R", age=58, email="sunita.agarwal@gmail.com"),
        Individual(id=f"{S}_agarwal_rohit", scenario=S, family_id=f"{S}_agarwal", name="Rohit Agarwal", relation="Son", pan="CHLRA5521S", age=34, email="rohit.agarwal@agco.in"),
        Individual(id=f"{S}_agarwal_pooja", scenario=S, family_id=f"{S}_agarwal", name="Pooja Agarwal", relation="Daughter", pan="CHLRA8873T", age=30, email="pooja.agarwal@gmail.com"),
        Individual(id=f"{S}_singhania_harish", scenario=S, family_id=f"{S}_singhania", name="Harish Singhania", relation="Primary", pan="DJKSH4412U", age=56, email="harish@singhaniatex.com"),
        Individual(id=f"{S}_singhania_rekha", scenario=S, family_id=f"{S}_singhania", name="Rekha Singhania", relation="Spouse", pan="DJKSH7765V", age=52, email="rekha.singhania@gmail.com"),
        Individual(id=f"{S}_singhania_siddharth", scenario=S, family_id=f"{S}_singhania", name="Siddharth Singhania", relation="Son", pan="DJKSH0019W", age=29, email="siddharth.singhania@singhaniatex.com"),
        Individual(id=f"{S}_malhotra_deepak", scenario=S, family_id=f"{S}_malhotra", name="Deepak Malhotra", relation="Primary", pan="EFKDM3356X", age=42, email="deepak@techstart.io"),
        Individual(id=f"{S}_malhotra_kavita", scenario=S, family_id=f"{S}_malhotra", name="Kavita Malhotra", relation="Spouse", pan="EFKDM6689Y", age=39, email="kavita.malhotra@gmail.com"),
        Individual(id=f"{S}_patel_nitin", scenario=S, family_id=f"{S}_patel", name="Nitin Patel", relation="Primary", pan="FGHPN9921Z", age=50, email="nitin@patelhotels.com"),
        Individual(id=f"{S}_patel_shilpa", scenario=S, family_id=f"{S}_patel", name="Shilpa Patel", relation="Spouse", pan="FGHPN2274A", age=46, email="shilpa.patel@gmail.com"),
        Individual(id=f"{S}_patel_ravi", scenario=S, family_id=f"{S}_patel", name="Ravi Patel", relation="Son", pan="FGHPN5527B", age=22, email="ravi.patel@gmail.com"),
        Individual(id=f"{S}_gupta_anil", scenario=S, family_id=f"{S}_gupta", name="Anil Gupta", relation="Primary", pan="GHLAG1178C", age=55, email="anil@guptaca.in"),
        Individual(id=f"{S}_gupta_anita", scenario=S, family_id=f"{S}_gupta", name="Anita Gupta", relation="Spouse", pan="GHLAG4431D", age=51, email="anita.gupta@gmail.com"),
        Individual(id=f"{S}_joshi_mahesh", scenario=S, family_id=f"{S}_joshi", name="Mahesh Joshi", relation="Primary", pan="HIKJM7784E", age=48, email="dr.mahesh@healthclinic.in"),
        Individual(id=f"{S}_joshi_sneha", scenario=S, family_id=f"{S}_joshi", name="Sneha Joshi", relation="Spouse", pan="HIKJM1137F", age=44, email="sneha.joshi@gmail.com"),
        Individual(id=f"{S}_bhatia_sanjeev", scenario=S, family_id=f"{S}_bhatia", name="Sanjeev Bhatia", relation="Primary", pan="IJLSB5538G", age=54, email="sanjeev@bhatiaglobal.com"),
        Individual(id=f"{S}_bhatia_ritu", scenario=S, family_id=f"{S}_bhatia", name="Ritu Bhatia", relation="Spouse", pan="IJLSB8891H", age=50, email="ritu.bhatia@gmail.com"),
        Individual(id=f"{S}_bhatia_rahul", scenario=S, family_id=f"{S}_bhatia", name="Rahul Bhatia", relation="Son", pan="IJLSB2244I", age=26, email="rahul.bhatia@bhatiaglobal.com"),
    ]


def _boutique_holdings():
    S = "boutique"
    def h(hid, fslug, holder, hname, sid, folio, cv, acnav, inv, xirr, sip, since):
        return Holding(id=f"b{hid:03d}", scenario=S, family_id=f"{S}_{fslug}",
                       holder_id=f"{S}_{fslug}_{holder}", holder_type="individual", holder_name=hname,
                       scheme_id=sid, folio_number=folio, units=u(cv, _nav(sid)),
                       avg_cost_nav=acnav, invested_amount=inv, current_value=cv,
                       xirr=xirr, sip_amount=sip, since=since)

    nav = {s.id: s.nav for s in SCHEMES}
    def _nav(sid): return nav[sid]

    return [
        # MEHTA
        h(1,  "mehta","rajesh","Rajesh Mehta","hdfc-flexi-cap","1234567890",8.5,1180,5.44,18.4,200000,"2020-04-01"),
        h(2,  "mehta","rajesh","Rajesh Mehta","mirae-emerging-bluechip","2345678901",7.2,88,4.36,21.2,150000,"2019-10-01"),
        h(3,  "mehta","priya","Priya Mehta","axis-midcap","3456789012",6.8,58,4.02,24.4,100000,"2020-07-01"),
        h(4,  "mehta","rajesh","Rajesh Mehta","parag-parikh-flexi-cap","4567890123",5.4,55,3.33,19.8,100000,"2021-01-01"),
        h(5,  "mehta","rajesh","Rajesh Mehta","icici-value-discovery","5678901234",4.8,262,2.94,23.6,0,"2019-06-01"),
        h(6,  "mehta","priya","Priya Mehta","axis-small-cap","6789012345",4.2,64,2.39,28.4,75000,"2021-06-01"),
        h(7,  "mehta","arjun","Arjun Mehta","nippon-growth","7890123456",3.8,2580,2.29,26.2,50000,"2022-01-01"),
        h(8,  "mehta","rajesh","Rajesh Mehta","quant-active","8901234567",3.2,312,1.78,32.4,0,"2022-06-01"),
        h(9,  "mehta","rajesh","Rajesh Mehta","kotak-corporate-bond","9012345678",2.8,3210,2.54,7.8,0,"2020-01-01"),
        h(10, "mehta","priya","Priya Mehta","sbi-liquid","0123456789",1.8,3750,1.73,7.1,0,"2023-01-01"),
        # KAPOOR
        h(11, "kapoor","sunil","Sunil Kapoor","hdfc-nifty50-index","1122334455",12.4,32,7.57,17.2,300000,"2018-08-01"),
        h(12, "kapoor","sunil","Sunil Kapoor","sbi-bluechip","2233445566",10.8,48,6.62,18.6,200000,"2018-09-01"),
        h(13, "kapoor","meena","Meena Kapoor","mirae-large-cap","3344556677",9.6,78,5.84,20.4,150000,"2019-02-01"),
        h(14, "kapoor","sunil","Sunil Kapoor","icici-balanced-advantage","4455667788",8.4,46,5.61,13.8,200000,"2018-10-01"),
        h(15, "kapoor","meena","Meena Kapoor","sbi-equity-hybrid","5566778899",7.2,162,4.51,15.6,150000,"2019-04-01"),
        h(16, "kapoor","sunil","Sunil Kapoor","hdfc-flexi-cap","6677889900",6.8,1150,4.24,17.8,100000,"2019-01-01"),
        h(17, "kapoor","sunil","Sunil Kapoor","hdfc-corporate-bond","7788990011",5.4,28,4.71,8.0,0,"2018-11-01"),
        h(18, "kapoor","ananya","Ananya Kapoor","axis-esg","8899001122",4.2,15,2.57,17.4,75000,"2021-06-01"),
        h(19, "kapoor","vikash","Vikash Kapoor","mirae-tax-saver","9900112233",3.8,24,2.34,20.6,50000,"2022-04-01"),
        h(20, "kapoor","sunil","Sunil Kapoor","uti-nifty50-index","0011223344",3.7,90,2.29,17.4,75000,"2020-01-01"),
        # SHARMA
        h(21, "sharma","vikram","Vikram Sharma","mirae-large-cap","1357924680",8.2,85,5.41,19.2,200000,"2020-02-01"),
        h(22, "sharma","vikram","Vikram Sharma","icici-balanced-advantage","2468013579",7.4,48,5.15,13.2,150000,"2020-01-01"),
        h(23, "sharma","neha","Neha Sharma","parag-parikh-flexi-cap","3579124680",6.8,58,4.42,18.4,100000,"2020-06-01"),
        h(24, "sharma","vikram","Vikram Sharma","sbi-bluechip","4680235791",5.6,52,3.74,17.4,100000,"2020-04-01"),
        h(25, "sharma","vikram","Vikram Sharma","hdfc-short-term-debt","5791346802",4.8,24,4.06,7.2,0,"2020-01-01"),
        h(26, "sharma","neha","Neha Sharma","kotak-corporate-bond","6802457913",3.4,3180,3.05,7.6,0,"2021-01-01"),
        h(27, "sharma","vikram","Vikram Sharma","sbi-liquid","7913568024",2.0,3750,1.92,7.1,0,"2022-06-01"),
        # AGARWAL
        h(28, "agarwal","ramesh","Ramesh Agarwal","axis-midcap","1234509876",15.4,52,8.11,27.4,300000,"2017-10-01"),
        h(29, "agarwal","ramesh","Ramesh Agarwal","dsp-midcap","2345610987",12.8,108,7.19,25.2,250000,"2018-01-01"),
        h(30, "agarwal","sunita","Sunita Agarwal","hdfc-flexi-cap","3456721098",11.2,1060,6.43,20.2,200000,"2018-03-01"),
        h(31, "agarwal","ramesh","Ramesh Agarwal","nippon-growth","4567832109",10.4,2340,5.68,28.4,200000,"2018-06-01"),
        h(32, "agarwal","rohit","Rohit Agarwal","pgim-midcap","5678943210",8.6,30,4.62,31.4,150000,"2021-01-01"),
        h(33, "agarwal","rohit","Rohit Agarwal","franklin-prima","6789054321",7.8,1480,4.64,26.4,100000,"2020-06-01"),
        h(34, "agarwal","pooja","Pooja Agarwal","axis-small-cap","7890165432",6.4,58,3.31,30.8,100000,"2021-06-01"),
        h(35, "agarwal","sunita","Sunita Agarwal","icici-value-discovery","8901276543",5.6,254,3.32,24.8,0,"2019-01-01"),
        h(36, "agarwal","ramesh","Ramesh Agarwal","hdfc-corporate-bond","9012387654",4.8,27.2,4.06,7.8,0,"2018-01-01"),
        h(37, "agarwal","ramesh","Ramesh Agarwal","sbi-liquid","0123498765",3.7,3750,3.56,7.1,0,"2022-01-01"),
        # SINGHANIA
        h(38, "singhania","harish","Harish Singhania","hdfc-nifty50-index","1011121314",10.8,34,7.02,16.4,250000,"2019-12-01"),
        h(39, "singhania","harish","Harish Singhania","mirae-large-cap","2021222324",9.4,86,6.28,18.6,200000,"2020-01-01"),
        h(40, "singhania","rekha","Rekha Singhania","sbi-equity-hybrid","3031323334",8.6,168,5.59,15.2,150000,"2020-02-01"),
        h(41, "singhania","harish","Harish Singhania","icici-balanced-advantage","4041424344",7.8,47,5.32,13.6,150000,"2019-11-01"),
        h(42, "singhania","siddharth","Siddharth Singhania","kotak-emerging-equity","5051525354",6.4,96,3.63,25.8,100000,"2021-03-01"),
        h(43, "singhania","harish","Harish Singhania","hdfc-flexi-cap","6061626364",5.4,1120,3.28,18.4,100000,"2020-06-01"),
        h(44, "singhania","harish","Harish Singhania","icici-nifty-next50","7071727374",4.8,38,3.12,24.6,0,"2021-01-01"),
        h(45, "singhania","rekha","Rekha Singhania","kotak-corporate-bond","8081828384",4.2,3220,3.81,7.4,0,"2020-01-01"),
        h(46, "singhania","harish","Harish Singhania","hdfc-short-term-debt","9091929394",4.0,24,3.38,7.2,0,"2019-12-01"),
        # MALHOTRA
        h(47, "malhotra","deepak","Deepak Malhotra","parag-parikh-flexi-cap","1112131415",9.2,52,5.35,20.8,200000,"2021-04-01"),
        h(48, "malhotra","deepak","Deepak Malhotra","axis-midcap","2223242526",8.4,62,5.29,23.8,150000,"2021-03-01"),
        h(49, "malhotra","kavita","Kavita Malhotra","mirae-emerging-bluechip","3334353637",7.6,90,4.69,22.0,150000,"2021-06-01"),
        h(50, "malhotra","deepak","Deepak Malhotra","icici-value-discovery","4445464748",6.2,274,3.96,22.8,100000,"2021-03-01"),
        h(51, "malhotra","deepak","Deepak Malhotra","quant-active","5556575859",5.4,328,3.14,31.4,75000,"2022-01-01"),
        h(52, "malhotra","kavita","Kavita Malhotra","axis-esg","6667686970",3.8,15.5,2.40,16.8,50000,"2022-04-01"),
        h(53, "malhotra","deepak","Deepak Malhotra","hdfc-corporate-bond","7778798081",2.2,28.5,1.95,8.2,0,"2021-03-01"),
        # PATEL
        h(54, "patel","nitin","Nitin Patel","sbi-bluechip","1213141516",10.4,50,6.63,18.4,250000,"2020-07-01"),
        h(55, "patel","nitin","Nitin Patel","hdfc-flexi-cap","2324252627",9.2,1180,5.88,17.8,200000,"2020-08-01"),
        h(56, "patel","shilpa","Shilpa Patel","mirae-large-cap","3435363738",8.6,84,5.61,19.4,150000,"2020-09-01"),
        h(57, "patel","shilpa","Shilpa Patel","sbi-equity-hybrid","4546474849",7.4,168,4.81,15.4,150000,"2020-10-01"),
        h(58, "patel","nitin","Nitin Patel","uti-nifty50-index","5657585960",6.8,90,4.21,17.2,150000,"2020-07-01"),
        h(59, "patel","nitin","Nitin Patel","hdfc-short-term-debt","6768697071",5.4,24,4.57,7.2,0,"2020-07-01"),
        h(60, "patel","shilpa","Shilpa Patel","kotak-corporate-bond","7879808182",4.2,3200,3.79,7.6,0,"2021-01-01"),
        h(61, "patel","ravi","Ravi Patel","sbi-liquid","8990919293",3.1,3740,2.98,7.1,0,"2023-06-01"),
        # GUPTA
        h(62, "gupta","anil","Anil Gupta","hdfc-nifty50-index","1314151617",6.4,36,4.41,14.6,150000,"2022-03-01"),
        h(63, "gupta","anil","Anil Gupta","sbi-bluechip","2425262728",5.8,56,4.14,16.2,100000,"2022-03-01"),
        h(64, "gupta","anita","Anita Gupta","icici-balanced-advantage","3536373839",4.6,52,3.47,12.4,100000,"2022-02-01"),
        h(65, "gupta","anil","Anil Gupta","kotak-corporate-bond","4647484950",4.2,3280,3.87,7.6,0,"2022-03-01"),
        h(66, "gupta","anita","Anita Gupta","hdfc-short-term-debt","5758596061",3.8,24.8,3.32,7.0,0,"2022-02-01"),
        h(67, "gupta","anil","Anil Gupta","hdfc-corporate-bond","6869707172",2.8,28.4,2.48,8.1,0,"2022-03-01"),
        h(68, "gupta","anil","Anil Gupta","sbi-liquid","7980818283",1.8,3760,1.74,7.1,0,"2023-01-01"),
        # JOSHI
        h(69, "joshi","mahesh","Mahesh Joshi","mirae-large-cap","1415161718",7.8,84,5.09,19.4,200000,"2021-09-01"),
        h(70, "joshi","mahesh","Mahesh Joshi","hdfc-flexi-cap","2526272829",6.4,1240,4.30,17.2,150000,"2021-09-01"),
        h(71, "joshi","sneha","Sneha Joshi","parag-parikh-flexi-cap","3637383940",5.8,60,3.89,18.6,100000,"2021-10-01"),
        h(72, "joshi","mahesh","Mahesh Joshi","sbi-equity-hybrid","4748495051",4.8,178,3.31,14.8,100000,"2021-09-01"),
        h(73, "joshi","sneha","Sneha Joshi","kotak-emerging-equity","5859606162",4.2,110,2.73,24.4,75000,"2022-01-01"),
        h(74, "joshi","mahesh","Mahesh Joshi","hdfc-short-term-debt","6970717273",3.8,24.5,3.28,7.2,0,"2021-09-01"),
        h(75, "joshi","mahesh","Mahesh Joshi","sbi-liquid","7081828384",2.0,3760,1.93,7.1,0,"2023-06-01"),
        h(76, "joshi","sneha","Sneha Joshi","mirae-tax-saver","8192939495",2.0,25,1.29,21.4,50000,"2022-04-01"),
        # BHATIA
        h(77, "bhatia","sanjeev","Sanjeev Bhatia","hdfc-flexi-cap","1516171819",10.4,1140,6.43,19.2,250000,"2019-01-01"),
        h(78, "bhatia","sanjeev","Sanjeev Bhatia","mirae-emerging-bluechip","2627282930",9.2,88,5.55,22.4,200000,"2019-02-01"),
        h(79, "bhatia","ritu","Ritu Bhatia","axis-midcap","3738394041",8.4,56,4.79,25.4,150000,"2019-06-01"),
        h(80, "bhatia","sanjeev","Sanjeev Bhatia","dsp-midcap","4849505152",7.2,112,4.19,24.2,150000,"2020-01-01"),
        h(81, "bhatia","rahul","Rahul Bhatia","icici-value-discovery","5960616263",6.4,268,4.00,24.0,100000,"2021-01-01"),
        h(82, "bhatia","ritu","Ritu Bhatia","sbi-equity-hybrid","6071727374",5.4,170,3.55,15.8,100000,"2020-06-01"),
        h(83, "bhatia","sanjeev","Sanjeev Bhatia","kotak-corporate-bond","7182838485",3.8,3190,3.42,7.6,0,"2019-01-01"),
        h(84, "bhatia","sanjeev","Sanjeev Bhatia","sbi-liquid","8293949596",2.1,3740,2.02,7.1,0,"2023-03-01"),
    ]


def _boutique_metrics():
    S = "boutique"
    aum    = [465.2,479.8,494.1,500.3,513.7,521.4,509.8,519.4,528.6,516.2,524.9,524.1]
    flows  = [8.5,12.3,6.8,9.2,11.5,8.1,-2.4,7.6,9.4,-1.8,8.7,6.4]
    rev    = [1.94,2.00,2.06,2.08,2.14,2.18,2.13,2.16,2.20,2.15,2.19,2.22]
    new_cl = [0,1,0,0,1,0,0,0,1,0,0,0]
    return [MonthlyMetric(scenario=S, month=MONTHS[i], month_order=i+1,
                          aum=aum[i], net_flows=flows[i], revenue=rev[i], new_clients=new_cl[i])
            for i in range(12)]


# ─────────────────────────────────────────────────────────────────────────────
# SCENARIO 2: ULTRA HNI  (1 family + 3 legal entities, ₹2,200 Cr)
# ─────────────────────────────────────────────────────────────────────────────

def _ultra_families():
    S = "ultra_hni"
    return [Family(id=f"{S}_oberoi", scenario=S, slug="oberoi", name="Oberoi Family",
                   primary_contact="Jai Oberoi", advisor="Aryan Kapoor",
                   risk_profile="aggressive", onboarded_at="2015-03-10",
                   city="Mumbai", industry="Conglomerate", total_aum=2200.0)]


def _ultra_individuals():
    S = "ultra_hni"
    fid = f"{S}_oberoi"
    return [
        Individual(id=f"{S}_jai", scenario=S, family_id=fid, name="Jai Oberoi", relation="Patriarch", pan="AAOPO1111A", age=68, email="jai@oberoi.in"),
        Individual(id=f"{S}_priti", scenario=S, family_id=fid, name="Priti Oberoi", relation="Spouse", pan="AAOPO2222B", age=64, email="priti@oberoi.in"),
        Individual(id=f"{S}_rohan", scenario=S, family_id=fid, name="Rohan Oberoi", relation="Son / MD", pan="AAOPO3333C", age=38, email="rohan@oberoi.in"),
        Individual(id=f"{S}_nisha", scenario=S, family_id=fid, name="Nisha Oberoi-Kapoor", relation="Daughter", pan="AAOPO4444D", age=35, email="nisha@oberoi.in"),
    ]


def _ultra_entities():
    S = "ultra_hni"
    fid = f"{S}_oberoi"
    return [
        LegalEntity(id=f"{S}_huf", scenario=S, family_id=fid, name="Oberoi Family HUF",
                    entity_type="HUF", pan="AAOPH5555E", description="Joint Hindu family corpus — Jai as Karta",
                    will_registered=True, poa_holder="Rohan Oberoi"),
        LegalEntity(id=f"{S}_trust", scenario=S, family_id=fid, name="Oberoi Welfare Trust",
                    entity_type="Trust", pan="AAOPT6666F", description="Family trust — Jai & Priti as trustees, children as beneficiaries",
                    will_registered=True, poa_holder="Rohan Oberoi"),
        LegalEntity(id=f"{S}_pvt", scenario=S, family_id=fid, name="Oberoi Investments Pvt Ltd",
                    entity_type="Company", pan="AAOPI7777G", description="Investment holding company — 100% family owned",
                    will_registered=False, poa_holder=""),
    ]


def _ultra_relationships():
    S = "ultra_hni"
    fid = f"{S}_oberoi"
    return [
        Relationship(scenario=S, from_node_id=f"{S}_jai", from_node_type="individual", to_node_id=fid, to_node_type="family", edge_type="MEMBER_OF"),
        Relationship(scenario=S, from_node_id=f"{S}_priti", from_node_type="individual", to_node_id=fid, to_node_type="family", edge_type="MEMBER_OF"),
        Relationship(scenario=S, from_node_id=f"{S}_rohan", from_node_type="individual", to_node_id=fid, to_node_type="family", edge_type="MEMBER_OF"),
        Relationship(scenario=S, from_node_id=f"{S}_nisha", from_node_type="individual", to_node_id=fid, to_node_type="family", edge_type="MEMBER_OF"),
        Relationship(scenario=S, from_node_id=f"{S}_jai", from_node_type="individual", to_node_id=f"{S}_huf", to_node_type="legal_entity", edge_type="KARTA_OF"),
        Relationship(scenario=S, from_node_id=f"{S}_jai", from_node_type="individual", to_node_id=f"{S}_trust", to_node_type="legal_entity", edge_type="TRUSTEE_OF"),
        Relationship(scenario=S, from_node_id=f"{S}_priti", from_node_type="individual", to_node_id=f"{S}_trust", to_node_type="legal_entity", edge_type="TRUSTEE_OF"),
        Relationship(scenario=S, from_node_id=f"{S}_rohan", from_node_type="individual", to_node_id=f"{S}_trust", to_node_type="legal_entity", edge_type="BENEFICIARY_OF"),
        Relationship(scenario=S, from_node_id=f"{S}_nisha", from_node_type="individual", to_node_id=f"{S}_trust", to_node_type="legal_entity", edge_type="BENEFICIARY_OF"),
        Relationship(scenario=S, from_node_id=f"{S}_huf", from_node_type="legal_entity", to_node_id=fid, to_node_type="family", edge_type="ASSOCIATED_WITH"),
        Relationship(scenario=S, from_node_id=f"{S}_trust", from_node_type="legal_entity", to_node_id=fid, to_node_type="family", edge_type="ASSOCIATED_WITH"),
        Relationship(scenario=S, from_node_id=f"{S}_pvt", from_node_type="legal_entity", to_node_id=fid, to_node_type="family", edge_type="ASSOCIATED_WITH"),
    ]


def _ultra_holdings():
    S = "ultra_hni"
    fid = f"{S}_oberoi"
    nav = {s.id: s.nav for s in SCHEMES}

    def hi(n, holder_sfx, hname, htype, sid, cv, acnav, inv, xirr, sip, since):
        return Holding(id=f"u{n:03d}", scenario=S, family_id=fid,
                       holder_id=f"{S}_{holder_sfx}", holder_type=htype, holder_name=hname,
                       scheme_id=sid, folio_number=f"U{n:06d}",
                       units=u(cv, nav[sid]), avg_cost_nav=acnav,
                       invested_amount=inv, current_value=cv, xirr=xirr, sip_amount=sip, since=since)

    return [
        # JAI — ₹400 Cr equity-heavy
        hi(1,"jai","Jai Oberoi","individual","hdfc-flexi-cap",85,1050,50.6,20.4,0,"2015-04-01"),
        hi(2,"jai","Jai Oberoi","individual","mirae-emerging-bluechip",72,72,40.1,24.8,0,"2016-01-01"),
        hi(3,"jai","Jai Oberoi","individual","axis-midcap",68,44,33.8,28.2,0,"2017-06-01"),
        hi(4,"jai","Jai Oberoi","individual","icici-value-discovery",55,210,30.2,26.4,0,"2016-08-01"),
        hi(5,"jai","Jai Oberoi","individual","parag-parikh-flexi-cap",48,44,25.8,22.0,0,"2018-01-01"),
        hi(6,"jai","Jai Oberoi","individual","hdfc-corporate-bond",42,26.4,37.2,8.4,0,"2015-04-01"),
        hi(7,"jai","Jai Oberoi","individual","kotak-corporate-bond",30,3050,26.6,8.2,0,"2016-01-01"),
        # PRITI — ₹200 Cr balanced
        hi(8,"priti","Priti Oberoi","individual","sbi-equity-hybrid",52,148,33.5,17.2,0,"2016-06-01"),
        hi(9,"priti","Priti Oberoi","individual","icici-balanced-advantage",48,42,32.4,15.8,0,"2016-08-01"),
        hi(10,"priti","Priti Oberoi","individual","mirae-large-cap",42,68,25.6,22.4,0,"2017-01-01"),
        hi(11,"priti","Priti Oberoi","individual","hdfc-nifty50-index",38,24,23.8,18.2,0,"2017-06-01"),
        hi(12,"priti","Priti Oberoi","individual","hdfc-short-term-debt",20,22,18.4,7.4,0,"2016-06-01"),
        # ROHAN — ₹300 Cr aggressive
        hi(13,"rohan","Rohan Oberoi","individual","quant-active",65,288,34.8,36.4,0,"2019-01-01"),
        hi(14,"rohan","Rohan Oberoi","individual","axis-small-cap",58,52,28.2,32.8,0,"2019-06-01"),
        hi(15,"rohan","Rohan Oberoi","individual","nippon-growth",54,2250,28.8,30.2,0,"2019-01-01"),
        hi(16,"rohan","Rohan Oberoi","individual","dsp-midcap",48,98,25.4,27.6,0,"2020-01-01"),
        hi(17,"rohan","Rohan Oberoi","individual","pgim-midcap",42,26,20.8,33.4,0,"2020-06-01"),
        hi(18,"rohan","Rohan Oberoi","individual","franklin-prima",33,1380,17.4,29.2,0,"2020-06-01"),
        # NISHA — ₹150 Cr moderate-aggressive
        hi(19,"nisha","Nisha Oberoi-Kapoor","individual","parag-parikh-flexi-cap",38,46,21.2,21.4,0,"2020-01-01"),
        hi(20,"nisha","Nisha Oberoi-Kapoor","individual","mirae-tax-saver",32,22,16.8,23.6,0,"2020-04-01"),
        hi(21,"nisha","Nisha Oberoi-Kapoor","individual","axis-esg",28,14.2,16.4,19.2,0,"2021-01-01"),
        hi(22,"nisha","Nisha Oberoi-Kapoor","individual","sbi-equity-hybrid",30,168,20.2,16.4,0,"2020-04-01"),
        hi(23,"nisha","Nisha Oberoi-Kapoor","individual","hdfc-short-term-debt",22,23.4,19.8,7.2,0,"2020-01-01"),
        # OBEROI HUF — ₹450 Cr index + large cap
        hi(24,"huf","Oberoi Family HUF","legal_entity","hdfc-nifty50-index",90,22,52.8,18.4,0,"2015-04-01"),
        hi(25,"huf","Oberoi Family HUF","legal_entity","uti-nifty50-index",80,72,48.2,18.2,0,"2016-01-01"),
        hi(26,"huf","Oberoi Family HUF","legal_entity","icici-nifty-next50",70,32,40.6,26.8,0,"2017-06-01"),
        hi(27,"huf","Oberoi Family HUF","legal_entity","sbi-bluechip",60,38,36.8,20.4,0,"2016-08-01"),
        hi(28,"huf","Oberoi Family HUF","legal_entity","mirae-large-cap",55,62,32.4,22.2,0,"2017-01-01"),
        hi(29,"huf","Oberoi Family HUF","legal_entity","hdfc-corporate-bond",45,24.8,39.4,8.4,0,"2015-04-01"),
        hi(30,"huf","Oberoi Family HUF","legal_entity","kotak-corporate-bond",50,2980,44.2,8.6,0,"2015-04-01"),
        # OBEROI TRUST — ₹400 Cr
        hi(31,"trust","Oberoi Welfare Trust","legal_entity","hdfc-flexi-cap",80,980,46.4,21.8,0,"2016-01-01"),
        hi(32,"trust","Oberoi Welfare Trust","legal_entity","axis-midcap",72,40,34.8,30.2,0,"2017-06-01"),
        hi(33,"trust","Oberoi Welfare Trust","legal_entity","icici-value-discovery",65,188,36.4,27.4,0,"2016-08-01"),
        hi(34,"trust","Oberoi Welfare Trust","legal_entity","dsp-midcap",55,92,29.2,27.8,0,"2018-01-01"),
        hi(35,"trust","Oberoi Welfare Trust","legal_entity","hdfc-short-term-debt",48,21.2,42.6,7.4,0,"2016-01-01"),
        hi(36,"trust","Oberoi Welfare Trust","legal_entity","sbi-liquid",80,3580,76.4,7.2,0,"2016-01-01"),
        # OBEROI INVESTMENTS PVT LTD — ₹300 Cr
        hi(37,"pvt","Oberoi Investments Pvt Ltd","legal_entity","hdfc-flexi-cap",75,1020,44.2,21.2,0,"2017-01-01"),
        hi(38,"pvt","Oberoi Investments Pvt Ltd","legal_entity","kotak-emerging-equity",65,88,34.8,28.4,0,"2018-01-01"),
        hi(39,"pvt","Oberoi Investments Pvt Ltd","legal_entity","mirae-emerging-bluechip",60,74,32.6,25.2,0,"2018-06-01"),
        hi(40,"pvt","Oberoi Investments Pvt Ltd","legal_entity","hdfc-corporate-bond",55,25.6,48.2,8.4,0,"2017-01-01"),
        hi(41,"pvt","Oberoi Investments Pvt Ltd","legal_entity","sbi-liquid",45,3480,42.8,7.2,0,"2017-01-01"),
    ]


def _ultra_metrics():
    S = "ultra_hni"
    aum   = [1820,1875,1940,1980,2020,2065,2015,2048,2095,2050,2120,2200]
    flows = [35,40,28,32,38,25,-15,28,35,-20,38,42]
    rev   = [7.58,7.81,8.08,8.25,8.42,8.60,8.40,8.53,8.73,8.54,8.83,9.17]
    return [MonthlyMetric(scenario=S, month=MONTHS[i], month_order=i+1,
                          aum=aum[i], net_flows=flows[i], revenue=rev[i], new_clients=0)
            for i in range(12)]


# ─────────────────────────────────────────────────────────────────────────────
# SCENARIO 3: GROWTH STORY  (6 families, ₹380 Cr → ₹680 Cr)
# ─────────────────────────────────────────────────────────────────────────────

def _growth_families():
    S = "growth_story"
    return [
        Family(id=f"{S}_nair", scenario=S, slug="nair", name="Nair Family", primary_contact="Suresh Nair",
               advisor="Priyanka Singh", risk_profile="aggressive", onboarded_at="2022-01-15",
               city="Kochi", industry="IT Services", total_aum=85.0),
        Family(id=f"{S}_reddy", scenario=S, slug="reddy", name="Reddy Family", primary_contact="Venkat Reddy",
               advisor="Aryan Kapoor", risk_profile="aggressive", onboarded_at="2021-06-20",
               city="Hyderabad", industry="Pharmaceuticals", total_aum=120.0),
        Family(id=f"{S}_iyer", scenario=S, slug="iyer", name="Iyer Family", primary_contact="Krishnamurthy Iyer",
               advisor="Rohan Verma", risk_profile="moderate", onboarded_at="2022-03-08",
               city="Chennai", industry="Fintech", total_aum=95.0),
        Family(id=f"{S}_bhattacharya", scenario=S, slug="bhattacharya", name="Bhattacharya Family",
               primary_contact="Debashish Bhattacharya",
               advisor="Aryan Kapoor", risk_profile="aggressive", onboarded_at="2021-09-12",
               city="Kolkata", industry="Commodities", total_aum=110.0),
        Family(id=f"{S}_menon", scenario=S, slug="menon", name="Menon Family", primary_contact="Rajeev Menon",
               advisor="Priyanka Singh", risk_profile="moderate", onboarded_at="2021-04-05",
               city="Mumbai", industry="Shipping & Logistics", total_aum=145.0),
        Family(id=f"{S}_rao", scenario=S, slug="rao", name="Rao Family", primary_contact="Anand Rao",
               advisor="Rohan Verma", risk_profile="aggressive", onboarded_at="2022-07-18",
               city="Bangalore", industry="Startup Investments", total_aum=125.0),
    ]


def _growth_individuals():
    S = "growth_story"
    raw = [
        ("nair","suresh","Suresh Nair","Primary","AAKPN1001A",48,"suresh@nairtech.in"),
        ("nair","rekha","Rekha Nair","Spouse","AAKPN1002B",44,"rekha.nair@gmail.com"),
        ("reddy","venkat","Venkat Reddy","Primary","BBKRV2001C",52,"venkat@reddypharma.com"),
        ("reddy","padma","Padma Reddy","Spouse","BBKRV2002D",48,"padma.reddy@gmail.com"),
        ("iyer","krishna","Krishnamurthy Iyer","Primary","CCKRI3001E",45,"krishna@fintech.io"),
        ("iyer","savitha","Savitha Iyer","Spouse","CCKRI3002F",42,"savitha.iyer@gmail.com"),
        ("bhattacharya","debashish","Debashish Bhattacharya","Primary","DDKDB4001G",55,"deba@bhatrade.com"),
        ("bhattacharya","priyanka","Priyanka Bhattacharya","Spouse","DDKDB4002H",51,"priyanka.bha@gmail.com"),
        ("menon","rajeev","Rajeev Menon","Primary","EEKRM5001I",50,"rajeev@menonship.com"),
        ("menon","anitha","Anitha Menon","Spouse","EEKRM5002J",46,"anitha.menon@gmail.com"),
        ("rao","anand","Anand Rao","Primary","FFKAR6001K",42,"anand@startupvc.in"),
        ("rao","deepa","Deepa Rao","Spouse","FFKAR6002L",38,"deepa.rao@gmail.com"),
    ]
    return [Individual(id=f"{S}_{fslug}_{islug}", scenario=S, family_id=f"{S}_{fslug}",
                       name=name, relation=rel, pan=pan, age=age, email=email)
            for fslug,islug,name,rel,pan,age,email in raw]


def _growth_holdings():
    S = "growth_story"
    nav = {s.id: s.nav for s in SCHEMES}

    def g(n, fslug, islug, iname, sid, cv, acnav, inv, xirr, sip, since):
        return Holding(id=f"g{n:03d}", scenario=S, family_id=f"{S}_{fslug}",
                       holder_id=f"{S}_{fslug}_{islug}", holder_type="individual", holder_name=iname,
                       scheme_id=sid, folio_number=f"G{n:06d}",
                       units=u(cv, nav[sid]), avg_cost_nav=acnav,
                       invested_amount=inv, current_value=cv, xirr=xirr, sip_amount=sip, since=since)

    return [
        # NAIR ₹85 Cr aggressive
        g(1,"nair","suresh","Suresh Nair","quant-active",22,380,10.8,36.2,500000,"2022-02-01"),
        g(2,"nair","suresh","Suresh Nair","axis-small-cap",18,64,7.8,34.4,400000,"2022-02-01"),
        g(3,"nair","suresh","Suresh Nair","nippon-growth",16,3200,7.2,31.8,300000,"2022-03-01"),
        g(4,"nair","rekha","Rekha Nair","mirae-emerging-bluechip",15,88,6.4,26.4,300000,"2022-04-01"),
        g(5,"nair","rekha","Rekha Nair","axis-midcap",14,58,5.8,29.4,250000,"2022-04-01"),
        # REDDY ₹120 Cr aggressive
        g(6,"reddy","venkat","Venkat Reddy","pgim-midcap",28,28,12.2,34.8,600000,"2021-07-01"),
        g(7,"reddy","venkat","Venkat Reddy","dsp-midcap",24,110,11.4,28.4,500000,"2021-07-01"),
        g(8,"reddy","venkat","Venkat Reddy","hdfc-flexi-cap",22,1200,12.8,20.2,400000,"2021-08-01"),
        g(9,"reddy","padma","Padma Reddy","mirae-emerging-bluechip",20,86,9.2,25.8,400000,"2021-08-01"),
        g(10,"reddy","padma","Padma Reddy","icici-value-discovery",16,262,8.4,26.4,350000,"2021-09-01"),
        g(11,"reddy","venkat","Venkat Reddy","quant-active",10,340,4.8,35.2,0,"2022-01-01"),
        # IYER ₹95 Cr moderate
        g(12,"iyer","krishna","Krishnamurthy Iyer","mirae-large-cap",22,84,13.4,21.8,400000,"2022-04-01"),
        g(13,"iyer","krishna","Krishnamurthy Iyer","sbi-bluechip",18,52,10.8,20.4,350000,"2022-04-01"),
        g(14,"iyer","krishna","Krishnamurthy Iyer","icici-balanced-advantage",16,48,11.2,14.8,300000,"2022-04-01"),
        g(15,"iyer","savitha","Savitha Iyer","sbi-equity-hybrid",14,180,9.4,16.8,300000,"2022-05-01"),
        g(16,"iyer","savitha","Savitha Iyer","parag-parikh-flexi-cap",12,58,7.4,20.8,250000,"2022-05-01"),
        g(17,"iyer","krishna","Krishnamurthy Iyer","hdfc-short-term-debt",13,23.8,11.8,7.4,0,"2022-04-01"),
        # BHATTACHARYA ₹110 Cr aggressive
        g(18,"bhattacharya","debashish","Debashish Bhattacharya","axis-midcap",28,55,13.8,30.2,500000,"2021-10-01"),
        g(19,"bhattacharya","debashish","Debashish Bhattacharya","nippon-growth",25,2600,12.8,31.4,400000,"2021-10-01"),
        g(20,"bhattacharya","debashish","Debashish Bhattacharya","kotak-emerging-equity",22,104,11.2,28.8,400000,"2021-11-01"),
        g(21,"bhattacharya","priyanka","Priyanka Bhattacharya","mirae-emerging-bluechip",20,84,9.6,25.4,350000,"2021-11-01"),
        g(22,"bhattacharya","priyanka","Priyanka Bhattacharya","franklin-prima",15,1580,7.8,28.2,300000,"2022-01-01"),
        # MENON ₹145 Cr moderate
        g(23,"menon","rajeev","Rajeev Menon","hdfc-nifty50-index",30,28,18.4,18.4,600000,"2021-05-01"),
        g(24,"menon","rajeev","Rajeev Menon","mirae-large-cap",28,76,16.8,21.4,500000,"2021-05-01"),
        g(25,"menon","rajeev","Rajeev Menon","sbi-equity-hybrid",25,172,16.4,17.2,500000,"2021-06-01"),
        g(26,"menon","anitha","Anitha Menon","icici-balanced-advantage",22,44,14.8,15.4,400000,"2021-06-01"),
        g(27,"menon","anitha","Anitha Menon","parag-parikh-flexi-cap",18,56,10.8,21.2,400000,"2021-07-01"),
        g(28,"menon","rajeev","Rajeev Menon","hdfc-corporate-bond",12,27.2,10.6,8.2,0,"2021-05-01"),
        g(29,"menon","rajeev","Rajeev Menon","kotak-corporate-bond",10,3200,9.0,8.4,0,"2021-05-01"),
        # RAO ₹125 Cr aggressive
        g(30,"rao","anand","Anand Rao","quant-active",32,320,15.8,38.2,700000,"2022-08-01"),
        g(31,"rao","anand","Anand Rao","axis-small-cap",28,58,12.8,36.4,600000,"2022-08-01"),
        g(32,"rao","anand","Anand Rao","pgim-midcap",25,26,11.4,35.8,500000,"2022-09-01"),
        g(33,"rao","deepa","Deepa Rao","mirae-emerging-bluechip",22,82,10.2,27.4,400000,"2022-09-01"),
        g(34,"rao","deepa","Deepa Rao","icici-value-discovery",18,254,9.4,26.8,350000,"2022-10-01"),
    ]


def _growth_metrics():
    S = "growth_story"
    aum   = [380,415,450,468,505,530,518,554,590,580,625,680]
    flows = [28,30,25,15,28,22,18,22,28,32,35,38]
    rev   = [1.58,1.73,1.88,1.95,2.10,2.21,2.16,2.31,2.46,2.42,2.60,2.83]
    new_c = [0,1,0,0,0,1,0,0,0,0,0,1]
    return [MonthlyMetric(scenario=S, month=MONTHS[i], month_order=i+1,
                          aum=aum[i], net_flows=flows[i], revenue=rev[i], new_clients=new_c[i])
            for i in range(12)]


# ─────────────────────────────────────────────────────────────────────────────
# SCENARIO 4: STRESSED PORTFOLIO  (6 families, declining ₹450 Cr → ₹380 Cr)
# ─────────────────────────────────────────────────────────────────────────────

def _stressed_families():
    S = "stressed"
    return [
        Family(id=f"{S}_varma", scenario=S, slug="varma", name="Varma Family",
               primary_contact="Rajiv Varma", advisor="Aryan Kapoor", risk_profile="moderate",
               onboarded_at="2019-08-14", city="Mumbai", industry="Real Estate", total_aum=65.0),
        Family(id=f"{S}_khanna", scenario=S, slug="khanna", name="Khanna Family",
               primary_contact="Vikram Khanna", advisor="Priyanka Singh", risk_profile="aggressive",
               onboarded_at="2018-05-22", city="Delhi", industry="Construction", total_aum=55.0),
        Family(id=f"{S}_pillai", scenario=S, slug="pillai", name="Pillai Family",
               primary_contact="Rajan Pillai", advisor="Rohan Verma", risk_profile="moderate",
               onboarded_at="2020-02-10", city="Trivandrum", industry="Ayurveda & FMCG", total_aum=75.0),
        Family(id=f"{S}_choudhary", scenario=S, slug="choudhary", name="Choudhary Family",
               primary_contact="Mohan Choudhary", advisor="Aryan Kapoor", risk_profile="conservative",
               onboarded_at="2021-01-18", city="Jaipur", industry="Mining & Minerals", total_aum=65.0),
        Family(id=f"{S}_murthy", scenario=S, slug="murthy", name="Murthy Family",
               primary_contact="Narayana Murthy", advisor="Priyanka Singh", risk_profile="moderate",
               onboarded_at="2020-09-05", city="Bangalore", industry="IT Consulting", total_aum=58.0),
        Family(id=f"{S}_wadia", scenario=S, slug="wadia", name="Wadia Family",
               primary_contact="Feroze Wadia", advisor="Rohan Verma", risk_profile="moderate",
               onboarded_at="2019-11-28", city="Mumbai", industry="Textiles", total_aum=62.0),
    ]


def _stressed_individuals():
    S = "stressed"
    raw = [
        ("varma","rajiv","Rajiv Varma","Primary","AAARV7001A",54,"rajiv.varma@varmagroup.in"),
        ("varma","sunita","Sunita Varma","Spouse","AAARV7002B",50,"sunita.varma@gmail.com"),
        ("khanna","vikram","Vikram Khanna","Primary","BBBVK8001C",49,"vikram@khannaconstruct.com"),
        ("khanna","kavita","Kavita Khanna","Spouse","BBBVK8002D",45,"kavita.khanna@gmail.com"),
        ("pillai","rajan","Rajan Pillai","Primary","CCCRP9001E",52,"rajan@pillaiayurveda.in"),
        ("pillai","meera","Meera Pillai","Spouse","CCCRP9002F",48,"meera.pillai@gmail.com"),
        ("choudhary","mohan","Mohan Choudhary","Primary","DDDMC0001G",62,"mohan@choudharymin.com"),
        ("choudhary","kamla","Kamla Choudhary","Spouse","DDDMC0002H",58,"kamla.choudhary@gmail.com"),
        ("murthy","narayana","Narayana Murthy","Primary","EEENM1001I",47,"narayana@itconsult.in"),
        ("murthy","shashi","Shashi Murthy","Spouse","EEENM1002J",43,"shashi.murthy@gmail.com"),
        ("wadia","feroze","Feroze Wadia","Primary","FFFFW2001K",58,"feroze@wadiatex.com"),
        ("wadia","zerin","Zerin Wadia","Spouse","FFFFW2002L",54,"zerin.wadia@gmail.com"),
    ]
    return [Individual(id=f"{S}_{fslug}_{islug}", scenario=S, family_id=f"{S}_{fslug}",
                       name=name, relation=rel, pan=pan, age=age, email=email)
            for fslug,islug,name,rel,pan,age,email in raw]


def _stressed_holdings():
    S = "stressed"
    nav = {s.id: s.nav for s in SCHEMES}

    def s_h(n, fslug, islug, iname, sid, cv, acnav, inv, xirr, sip, since):
        return Holding(id=f"s{n:03d}", scenario=S, family_id=f"{S}_{fslug}",
                       holder_id=f"{S}_{fslug}_{islug}", holder_type="individual", holder_name=iname,
                       scheme_id=sid, folio_number=f"S{n:06d}",
                       units=u(cv, nav[sid]), avg_cost_nav=acnav,
                       invested_amount=inv, current_value=cv, xirr=xirr, sip_amount=sip, since=since)

    return [
        # VARMA ₹65 Cr (was ₹90 Cr — health emergency redemptions)
        s_h(1,"varma","rajiv","Rajiv Varma","mirae-large-cap",18,102,13.8,12.4,0,"2019-09-01"),
        s_h(2,"varma","rajiv","Rajiv Varma","sbi-bluechip",15,62,11.2,10.8,0,"2019-09-01"),
        s_h(3,"varma","sunita","Sunita Varma","icici-balanced-advantage",12,54,9.8,8.4,0,"2019-10-01"),
        s_h(4,"varma","rajiv","Rajiv Varma","hdfc-short-term-debt",10,25.8,9.4,6.8,0,"2019-09-01"),
        s_h(5,"varma","sunita","Sunita Varma","kotak-corporate-bond",6,3280,5.6,7.2,0,"2020-01-01"),
        s_h(6,"varma","rajiv","Rajiv Varma","sbi-liquid",4,3820,3.9,7.0,0,"2023-06-01"),
        # KHANNA ₹55 Cr (was ₹85 Cr — switching advisor, partial redemption)
        s_h(7,"khanna","vikram","Vikram Khanna","hdfc-flexi-cap",18,1380,11.8,10.4,0,"2018-06-01"),
        s_h(8,"khanna","vikram","Vikram Khanna","axis-midcap",14,72,9.4,14.8,0,"2018-06-01"),
        s_h(9,"khanna","kavita","Kavita Khanna","mirae-emerging-bluechip",12,102,8.6,12.8,0,"2018-07-01"),
        s_h(10,"khanna","vikram","Vikram Khanna","icici-value-discovery",8,358,6.4,12.2,0,"2018-06-01"),
        s_h(11,"khanna","kavita","Kavita Khanna","hdfc-corporate-bond",3,28.8,2.8,7.4,0,"2018-06-01"),
        # PILLAI ₹75 Cr (stable, moderate)
        s_h(12,"pillai","rajan","Rajan Pillai","sbi-bluechip",18,56,11.6,16.8,150000,"2020-03-01"),
        s_h(13,"pillai","rajan","Rajan Pillai","mirae-large-cap",16,88,10.4,18.2,150000,"2020-03-01"),
        s_h(14,"pillai","meera","Meera Pillai","sbi-equity-hybrid",14,188,9.6,14.8,150000,"2020-04-01"),
        s_h(15,"pillai","rajan","Rajan Pillai","icici-balanced-advantage",12,52,8.8,12.4,100000,"2020-03-01"),
        s_h(16,"pillai","meera","Meera Pillai","hdfc-short-term-debt",8,24.2,7.4,7.2,0,"2020-03-01"),
        s_h(17,"pillai","rajan","Rajan Pillai","kotak-corporate-bond",7,3280,6.4,7.6,0,"2020-03-01"),
        # CHOUDHARY ₹65 Cr (conservative, capital preservation)
        s_h(18,"choudhary","mohan","Mohan Choudhary","hdfc-nifty50-index",15,38,10.4,13.2,100000,"2021-02-01"),
        s_h(19,"choudhary","mohan","Mohan Choudhary","sbi-bluechip",14,58,10.4,14.4,100000,"2021-02-01"),
        s_h(20,"choudhary","kamla","Kamla Choudhary","icici-balanced-advantage",12,52,9.4,11.8,100000,"2021-02-01"),
        s_h(21,"choudhary","mohan","Mohan Choudhary","hdfc-corporate-bond",10,28.4,9.2,7.8,0,"2021-02-01"),
        s_h(22,"choudhary","kamla","Kamla Choudhary","kotak-corporate-bond",8,3280,7.4,7.6,0,"2021-02-01"),
        s_h(23,"choudhary","mohan","Mohan Choudhary","sbi-liquid",6,3780,5.8,7.0,0,"2022-01-01"),
        # MURTHY ₹58 Cr (mild outflows)
        s_h(24,"murthy","narayana","Narayana Murthy","mirae-large-cap",15,96,10.2,16.4,100000,"2020-10-01"),
        s_h(25,"murthy","narayana","Narayana Murthy","parag-parikh-flexi-cap",13,62,8.8,16.8,100000,"2020-10-01"),
        s_h(26,"murthy","shashi","Shashi Murthy","sbi-equity-hybrid",12,188,8.6,13.8,100000,"2020-11-01"),
        s_h(27,"murthy","narayana","Narayana Murthy","hdfc-short-term-debt",10,24.4,9.2,7.2,0,"2020-10-01"),
        s_h(28,"murthy","shashi","Shashi Murthy","kotak-corporate-bond",8,3280,7.4,7.6,0,"2021-01-01"),
        # WADIA ₹62 Cr (stable)
        s_h(29,"wadia","feroze","Feroze Wadia","hdfc-flexi-cap",15,1320,10.4,16.8,100000,"2019-12-01"),
        s_h(30,"wadia","feroze","Feroze Wadia","mirae-large-cap",14,92,9.8,18.4,100000,"2019-12-01"),
        s_h(31,"wadia","zerin","Zerin Wadia","sbi-equity-hybrid",12,188,8.6,14.8,100000,"2020-01-01"),
        s_h(32,"wadia","feroze","Feroze Wadia","icici-balanced-advantage",10,52,7.8,12.4,100000,"2019-12-01"),
        s_h(33,"wadia","zerin","Zerin Wadia","hdfc-corporate-bond",6,27.8,5.4,7.8,0,"2019-12-01"),
        s_h(34,"wadia","feroze","Feroze Wadia","sbi-liquid",5,3780,4.8,7.0,0,"2022-06-01"),
    ]


def _stressed_metrics():
    S = "stressed"
    aum   = [450,460,455,465,458,462,442,435,420,400,388,380]
    flows = [5,8,-8,2,-12,-5,-18,-10,-15,-22,-12,-8]
    rev   = [1.88,1.92,1.90,1.94,1.91,1.93,1.84,1.81,1.75,1.67,1.62,1.58]
    return [MonthlyMetric(scenario=S, month=MONTHS[i], month_order=i+1,
                          aum=aum[i], net_flows=flows[i], revenue=rev[i], new_clients=0)
            for i in range(12)]


# ─────────────────────────────────────────────────────────────────────────────
# SCENARIO META
# ─────────────────────────────────────────────────────────────────────────────

SCENARIO_META = [
    ScenarioMeta(id="boutique", label="Boutique Firm", sort_order=1,
                 description="10 HNI families across India — mixed risk profiles",
                 total_families=10, total_aum=524.1,
                 highlight="Steady growth, balanced book — your typical day"),
    ScenarioMeta(id="ultra_hni", label="Ultra HNI", sort_order=2,
                 description="1 ultra-HNI family — HUF, Trust & Pvt Ltd structure",
                 total_families=1, total_aum=2200.0,
                 highlight="Complex multi-entity knowledge graph in action"),
    ScenarioMeta(id="growth_story", label="Growth Story", sort_order=3,
                 description="6 families — firm growing 40% YoY, strong net flows",
                 total_families=6, total_aum=680.0,
                 highlight="Show the platform powering a high-growth phase"),
    ScenarioMeta(id="stressed", label="Stressed Portfolio", sort_order=4,
                 description="6 families — 2 with heavy redemptions, declining AUM",
                 total_families=6, total_aum=380.0,
                 highlight="Risk alerts, negative flows — where advisors need AI most"),
]


# ─────────────────────────────────────────────────────────────────────────────
# MAIN SEED FUNCTION
# ─────────────────────────────────────────────────────────────────────────────

# ─────────────────────────────────────────────────────────────────────────────
# SCHEME HOLDINGS  (MF look-through top stocks, shared across scenarios)
# ─────────────────────────────────────────────────────────────────────────────

def _scheme_holdings():
    """Top-5 stocks per MF scheme for look-through exposure analysis."""
    return [
        # HDFC Flexi Cap — multi-cap, diversified
        SchemeHolding(scheme_id="hdfc-flexi-cap", ticker="RELIANCE", company_name="Reliance Industries", sector="Energy", market_cap_category="large", weight_pct=9.2),
        SchemeHolding(scheme_id="hdfc-flexi-cap", ticker="HDFCBANK", company_name="HDFC Bank", sector="Banking", market_cap_category="large", weight_pct=8.1),
        SchemeHolding(scheme_id="hdfc-flexi-cap", ticker="INFY", company_name="Infosys", sector="IT", market_cap_category="large", weight_pct=6.4),
        SchemeHolding(scheme_id="hdfc-flexi-cap", ticker="PERSISTENT", company_name="Persistent Systems", sector="IT", market_cap_category="mid", weight_pct=4.2),
        SchemeHolding(scheme_id="hdfc-flexi-cap", ticker="TRENT", company_name="Trent", sector="Retail", market_cap_category="mid", weight_pct=3.8),
        # HDFC Nifty 50 — large cap index
        SchemeHolding(scheme_id="hdfc-nifty50-index", ticker="RELIANCE", company_name="Reliance Industries", sector="Energy", market_cap_category="large", weight_pct=9.8),
        SchemeHolding(scheme_id="hdfc-nifty50-index", ticker="HDFCBANK", company_name="HDFC Bank", sector="Banking", market_cap_category="large", weight_pct=8.6),
        SchemeHolding(scheme_id="hdfc-nifty50-index", ticker="INFY", company_name="Infosys", sector="IT", market_cap_category="large", weight_pct=6.2),
        SchemeHolding(scheme_id="hdfc-nifty50-index", ticker="TCS", company_name="Tata Consultancy Services", sector="IT", market_cap_category="large", weight_pct=5.8),
        SchemeHolding(scheme_id="hdfc-nifty50-index", ticker="ICICIBANK", company_name="ICICI Bank", sector="Banking", market_cap_category="large", weight_pct=5.4),
        # SBI Bluechip — large cap
        SchemeHolding(scheme_id="sbi-bluechip", ticker="RELIANCE", company_name="Reliance Industries", sector="Energy", market_cap_category="large", weight_pct=9.1),
        SchemeHolding(scheme_id="sbi-bluechip", ticker="HDFCBANK", company_name="HDFC Bank", sector="Banking", market_cap_category="large", weight_pct=7.8),
        SchemeHolding(scheme_id="sbi-bluechip", ticker="INFY", company_name="Infosys", sector="IT", market_cap_category="large", weight_pct=6.1),
        SchemeHolding(scheme_id="sbi-bluechip", ticker="TCS", company_name="Tata Consultancy Services", sector="IT", market_cap_category="large", weight_pct=5.5),
        SchemeHolding(scheme_id="sbi-bluechip", ticker="ICICIBANK", company_name="ICICI Bank", sector="Banking", market_cap_category="large", weight_pct=5.2),
        # Mirae Asset Large Cap — large cap
        SchemeHolding(scheme_id="mirae-large-cap", ticker="RELIANCE", company_name="Reliance Industries", sector="Energy", market_cap_category="large", weight_pct=9.4),
        SchemeHolding(scheme_id="mirae-large-cap", ticker="HDFCBANK", company_name="HDFC Bank", sector="Banking", market_cap_category="large", weight_pct=8.2),
        SchemeHolding(scheme_id="mirae-large-cap", ticker="INFY", company_name="Infosys", sector="IT", market_cap_category="large", weight_pct=6.8),
        SchemeHolding(scheme_id="mirae-large-cap", ticker="TCS", company_name="Tata Consultancy Services", sector="IT", market_cap_category="large", weight_pct=5.9),
        SchemeHolding(scheme_id="mirae-large-cap", ticker="ICICIBANK", company_name="ICICI Bank", sector="Banking", market_cap_category="large", weight_pct=5.3),
        # Mirae Emerging Bluechip — large & mid cap
        SchemeHolding(scheme_id="mirae-emerging-bluechip", ticker="RELIANCE", company_name="Reliance Industries", sector="Energy", market_cap_category="large", weight_pct=6.4),
        SchemeHolding(scheme_id="mirae-emerging-bluechip", ticker="PERSISTENT", company_name="Persistent Systems", sector="IT", market_cap_category="mid", weight_pct=5.8),
        SchemeHolding(scheme_id="mirae-emerging-bluechip", ticker="VOLTAS", company_name="Voltas", sector="Consumer", market_cap_category="mid", weight_pct=5.2),
        SchemeHolding(scheme_id="mirae-emerging-bluechip", ticker="TRENT", company_name="Trent", sector="Retail", market_cap_category="mid", weight_pct=4.8),
        SchemeHolding(scheme_id="mirae-emerging-bluechip", ticker="WHIRLPOOL", company_name="Whirlpool of India", sector="Consumer", market_cap_category="mid", weight_pct=4.4),
        # Axis Midcap — mid cap
        SchemeHolding(scheme_id="axis-midcap", ticker="PERSISTENT", company_name="Persistent Systems", sector="IT", market_cap_category="mid", weight_pct=7.2),
        SchemeHolding(scheme_id="axis-midcap", ticker="VOLTAS", company_name="Voltas", sector="Consumer", market_cap_category="mid", weight_pct=6.8),
        SchemeHolding(scheme_id="axis-midcap", ticker="TRENT", company_name="Trent", sector="Retail", market_cap_category="mid", weight_pct=6.4),
        SchemeHolding(scheme_id="axis-midcap", ticker="CROMPTON", company_name="Crompton Greaves Consumer", sector="Consumer", market_cap_category="mid", weight_pct=5.6),
        SchemeHolding(scheme_id="axis-midcap", ticker="POLYCAB", company_name="Polycab India", sector="Industrial", market_cap_category="mid", weight_pct=5.2),
        # Kotak Emerging Equity — mid cap
        SchemeHolding(scheme_id="kotak-emerging-equity", ticker="PERSISTENT", company_name="Persistent Systems", sector="IT", market_cap_category="mid", weight_pct=6.9),
        SchemeHolding(scheme_id="kotak-emerging-equity", ticker="TRENT", company_name="Trent", sector="Retail", market_cap_category="mid", weight_pct=6.4),
        SchemeHolding(scheme_id="kotak-emerging-equity", ticker="VOLTAS", company_name="Voltas", sector="Consumer", market_cap_category="mid", weight_pct=5.8),
        SchemeHolding(scheme_id="kotak-emerging-equity", ticker="POLYCAB", company_name="Polycab India", sector="Industrial", market_cap_category="mid", weight_pct=5.2),
        SchemeHolding(scheme_id="kotak-emerging-equity", ticker="CROMPTON", company_name="Crompton Greaves Consumer", sector="Consumer", market_cap_category="mid", weight_pct=4.8),
        # Nippon India Growth — mid cap
        SchemeHolding(scheme_id="nippon-growth", ticker="PERSISTENT", company_name="Persistent Systems", sector="IT", market_cap_category="mid", weight_pct=7.4),
        SchemeHolding(scheme_id="nippon-growth", ticker="TRENT", company_name="Trent", sector="Retail", market_cap_category="mid", weight_pct=6.8),
        SchemeHolding(scheme_id="nippon-growth", ticker="VOLTAS", company_name="Voltas", sector="Consumer", market_cap_category="mid", weight_pct=6.2),
        SchemeHolding(scheme_id="nippon-growth", ticker="CROMPTON", company_name="Crompton Greaves Consumer", sector="Consumer", market_cap_category="mid", weight_pct=5.4),
        SchemeHolding(scheme_id="nippon-growth", ticker="POLYCAB", company_name="Polycab India", sector="Industrial", market_cap_category="mid", weight_pct=5.0),
        # DSP Midcap
        SchemeHolding(scheme_id="dsp-midcap", ticker="PERSISTENT", company_name="Persistent Systems", sector="IT", market_cap_category="mid", weight_pct=7.1),
        SchemeHolding(scheme_id="dsp-midcap", ticker="VOLTAS", company_name="Voltas", sector="Consumer", market_cap_category="mid", weight_pct=6.4),
        SchemeHolding(scheme_id="dsp-midcap", ticker="TRENT", company_name="Trent", sector="Retail", market_cap_category="mid", weight_pct=5.9),
        SchemeHolding(scheme_id="dsp-midcap", ticker="POLYCAB", company_name="Polycab India", sector="Industrial", market_cap_category="mid", weight_pct=5.3),
        SchemeHolding(scheme_id="dsp-midcap", ticker="WHIRLPOOL", company_name="Whirlpool of India", sector="Consumer", market_cap_category="mid", weight_pct=4.8),
        # Franklin India Prima — mid cap
        SchemeHolding(scheme_id="franklin-prima", ticker="PERSISTENT", company_name="Persistent Systems", sector="IT", market_cap_category="mid", weight_pct=6.8),
        SchemeHolding(scheme_id="franklin-prima", ticker="TRENT", company_name="Trent", sector="Retail", market_cap_category="mid", weight_pct=6.2),
        SchemeHolding(scheme_id="franklin-prima", ticker="VOLTAS", company_name="Voltas", sector="Consumer", market_cap_category="mid", weight_pct=5.6),
        SchemeHolding(scheme_id="franklin-prima", ticker="CROMPTON", company_name="Crompton Greaves Consumer", sector="Consumer", market_cap_category="mid", weight_pct=5.1),
        SchemeHolding(scheme_id="franklin-prima", ticker="POLYCAB", company_name="Polycab India", sector="Industrial", market_cap_category="mid", weight_pct=4.7),
        # PGIM Midcap
        SchemeHolding(scheme_id="pgim-midcap", ticker="PERSISTENT", company_name="Persistent Systems", sector="IT", market_cap_category="mid", weight_pct=7.8),
        SchemeHolding(scheme_id="pgim-midcap", ticker="VOLTAS", company_name="Voltas", sector="Consumer", market_cap_category="mid", weight_pct=7.2),
        SchemeHolding(scheme_id="pgim-midcap", ticker="TRENT", company_name="Trent", sector="Retail", market_cap_category="mid", weight_pct=6.4),
        SchemeHolding(scheme_id="pgim-midcap", ticker="POLYCAB", company_name="Polycab India", sector="Industrial", market_cap_category="mid", weight_pct=5.8),
        SchemeHolding(scheme_id="pgim-midcap", ticker="CROMPTON", company_name="Crompton Greaves Consumer", sector="Consumer", market_cap_category="mid", weight_pct=5.2),
        # Quant Active — multi cap
        SchemeHolding(scheme_id="quant-active", ticker="RELIANCE", company_name="Reliance Industries", sector="Energy", market_cap_category="large", weight_pct=8.4),
        SchemeHolding(scheme_id="quant-active", ticker="PERSISTENT", company_name="Persistent Systems", sector="IT", market_cap_category="mid", weight_pct=6.2),
        SchemeHolding(scheme_id="quant-active", ticker="HDFCBANK", company_name="HDFC Bank", sector="Banking", market_cap_category="large", weight_pct=5.8),
        SchemeHolding(scheme_id="quant-active", ticker="TRENT", company_name="Trent", sector="Retail", market_cap_category="mid", weight_pct=5.4),
        SchemeHolding(scheme_id="quant-active", ticker="POLYCAB", company_name="Polycab India", sector="Industrial", market_cap_category="mid", weight_pct=4.8),
        # ICICI Value Discovery — multi cap
        SchemeHolding(scheme_id="icici-value-discovery", ticker="RELIANCE", company_name="Reliance Industries", sector="Energy", market_cap_category="large", weight_pct=8.2),
        SchemeHolding(scheme_id="icici-value-discovery", ticker="HDFCBANK", company_name="HDFC Bank", sector="Banking", market_cap_category="large", weight_pct=7.4),
        SchemeHolding(scheme_id="icici-value-discovery", ticker="PERSISTENT", company_name="Persistent Systems", sector="IT", market_cap_category="mid", weight_pct=5.6),
        SchemeHolding(scheme_id="icici-value-discovery", ticker="TRENT", company_name="Trent", sector="Retail", market_cap_category="mid", weight_pct=5.0),
        SchemeHolding(scheme_id="icici-value-discovery", ticker="VOLTAS", company_name="Voltas", sector="Consumer", market_cap_category="mid", weight_pct=4.4),
        # Parag Parikh Flexi Cap — multi cap
        SchemeHolding(scheme_id="parag-parikh-flexi-cap", ticker="RELIANCE", company_name="Reliance Industries", sector="Energy", market_cap_category="large", weight_pct=7.8),
        SchemeHolding(scheme_id="parag-parikh-flexi-cap", ticker="HDFCBANK", company_name="HDFC Bank", sector="Banking", market_cap_category="large", weight_pct=6.4),
        SchemeHolding(scheme_id="parag-parikh-flexi-cap", ticker="INFY", company_name="Infosys", sector="IT", market_cap_category="large", weight_pct=5.8),
        SchemeHolding(scheme_id="parag-parikh-flexi-cap", ticker="PERSISTENT", company_name="Persistent Systems", sector="IT", market_cap_category="mid", weight_pct=4.6),
        SchemeHolding(scheme_id="parag-parikh-flexi-cap", ticker="TRENT", company_name="Trent", sector="Retail", market_cap_category="mid", weight_pct=4.2),
        # Mirae Asset Mid Cap
        SchemeHolding(scheme_id="mirae-mid-cap", ticker="VOLTAS", company_name="Voltas", sector="Consumer", market_cap_category="mid", weight_pct=7.4),
        SchemeHolding(scheme_id="mirae-mid-cap", ticker="PERSISTENT", company_name="Persistent Systems", sector="IT", market_cap_category="mid", weight_pct=7.0),
        SchemeHolding(scheme_id="mirae-mid-cap", ticker="TRENT", company_name="Trent", sector="Retail", market_cap_category="mid", weight_pct=6.6),
        SchemeHolding(scheme_id="mirae-mid-cap", ticker="CROMPTON", company_name="Crompton Greaves Consumer", sector="Consumer", market_cap_category="mid", weight_pct=5.8),
        SchemeHolding(scheme_id="mirae-mid-cap", ticker="POLYCAB", company_name="Polycab India", sector="Industrial", market_cap_category="mid", weight_pct=5.4),
        # SBI Magnum Mid Cap
        SchemeHolding(scheme_id="sbi-magnum-mid-cap", ticker="VOLTAS", company_name="Voltas", sector="Consumer", market_cap_category="mid", weight_pct=7.2),
        SchemeHolding(scheme_id="sbi-magnum-mid-cap", ticker="TRENT", company_name="Trent", sector="Retail", market_cap_category="mid", weight_pct=6.8),
        SchemeHolding(scheme_id="sbi-magnum-mid-cap", ticker="PERSISTENT", company_name="Persistent Systems", sector="IT", market_cap_category="mid", weight_pct=6.4),
        SchemeHolding(scheme_id="sbi-magnum-mid-cap", ticker="WHIRLPOOL", company_name="Whirlpool of India", sector="Consumer", market_cap_category="mid", weight_pct=5.6),
        SchemeHolding(scheme_id="sbi-magnum-mid-cap", ticker="CROMPTON", company_name="Crompton Greaves Consumer", sector="Consumer", market_cap_category="mid", weight_pct=5.0),
    ]


# ─────────────────────────────────────────────────────────────────────────────
# BOUTIQUE — SHARMA family  multi-asset data
# ─────────────────────────────────────────────────────────────────────────────

def _boutique_sharma_entities():
    S = "boutique"
    fid = f"{S}_sharma"
    return [
        LegalEntity(id=f"{S}_sharma_huf", scenario=S, family_id=fid,
                    name="Sharma HUF", entity_type="HUF", pan="AAVHS1234H",
                    description="Sharma joint Hindu family — Vikram as Karta",
                    will_registered=False, poa_holder=""),
        LegalEntity(id=f"{S}_sharma_trust", scenario=S, family_id=fid,
                    name="Sharma Family Trust", entity_type="Trust", pan="AAVHT5678J",
                    description="Family trust for wealth preservation",
                    will_registered=True, poa_holder="Vikram Sharma"),
    ]


def _boutique_sharma_assets():
    """Direct equities, HUF MF holdings, AIF via trust for Sharma family."""
    S = "boutique"
    fid = f"{S}_sharma"
    nav = {s.id: s.nav for s in SCHEMES}

    equities = [
        DirectEquity(id=f"{S}_sharma_eq_persistent", scenario=S, family_id=fid,
                     holder_id=f"{S}_sharma_vikram", holder_type="individual",
                     holder_name="Vikram Sharma",
                     ticker="PERSISTENT", company_name="Persistent Systems",
                     sector="IT", market_cap_category="mid",
                     quantity=200, avg_cost=4200.0, ltp=5800.0,
                     invested_amount=0.84, current_value=1.16),
        DirectEquity(id=f"{S}_sharma_eq_voltas", scenario=S, family_id=fid,
                     holder_id=f"{S}_sharma_vikram", holder_type="individual",
                     holder_name="Vikram Sharma",
                     ticker="VOLTAS", company_name="Voltas",
                     sector="Consumer", market_cap_category="mid",
                     quantity=500, avg_cost=850.0, ltp=1250.0,
                     invested_amount=0.43, current_value=0.625),
        DirectEquity(id=f"{S}_sharma_eq_trent", scenario=S, family_id=fid,
                     holder_id=f"{S}_sharma_vikram", holder_type="individual",
                     holder_name="Vikram Sharma",
                     ticker="TRENT", company_name="Trent",
                     sector="Retail", market_cap_category="mid",
                     quantity=300, avg_cost=1200.0, ltp=1980.0,
                     invested_amount=0.36, current_value=0.594),
    ]

    # HUF holds 2 MF scheme holdings
    huf_holdings = [
        Holding(id="bh001", scenario=S, family_id=fid,
                holder_id=f"{S}_sharma_huf", holder_type="legal_entity",
                holder_name="Sharma HUF",
                scheme_id="mirae-mid-cap", folio_number="SH001001",
                units=round((1.22 * 1e7) / nav["mirae-mid-cap"], 2),
                avg_cost_nav=45.0, invested_amount=0.81, current_value=1.22,
                xirr=16.8, sip_amount=0, since="2022-04-01"),
        Holding(id="bh002", scenario=S, family_id=fid,
                holder_id=f"{S}_sharma_huf", holder_type="legal_entity",
                holder_name="Sharma HUF",
                scheme_id="sbi-magnum-mid-cap", folio_number="SH001002",
                units=round((1.36 * 1e7) / nav["sbi-magnum-mid-cap"], 2),
                avg_cost_nav=38.0, invested_amount=0.84, current_value=1.36,
                xirr=15.4, sip_amount=0, since="2022-06-01"),
    ]

    # Trust holds AIF
    aif = [
        AIF(id=f"{S}_sharma_aif_edelweiss", scenario=S, family_id=fid,
            holder_id=f"{S}_sharma_trust", holder_name="Sharma Family Trust",
            fund_name="Edelweiss Cat II AIF",
            category="Cat II",
            commitment=5.0, drawn_down=3.5, current_value=4.2,
            vintage_year=2021, provenance="statement_fed"),
    ]

    return equities, huf_holdings, aif


# ─────────────────────────────────────────────────────────────────────────────
# BOUTIQUE — MEHTA family  multi-asset data
# ─────────────────────────────────────────────────────────────────────────────

def _boutique_mehta_assets():
    S = "boutique"
    fid = f"{S}_mehta"

    pms = [
        PMS(id=f"{S}_mehta_pms_motilal", scenario=S, family_id=fid,
            holder_id=f"{S}_mehta_rajesh", holder_name="Rajesh Mehta",
            provider="Motilal Oswal PMS", strategy="Value Strategy",
            invested_amount=8.0, current_value=11.2,
            inception_date="2021-04-01", latest_nav_date="2026-05-31",
            xirr=18.5, provenance="statement_fed"),
    ]

    fds = [
        FixedDeposit(id=f"{S}_mehta_fd_hdfc", scenario=S, family_id=fid,
                     holder_id=f"{S}_mehta_rajesh", holder_name="Rajesh Mehta",
                     bank="HDFC Bank", fd_type="Bank FD",
                     principal=3.0, rate=7.1, maturity_date="2026-08-15",
                     current_value=3.12, days_to_maturity=65),
        FixedDeposit(id=f"{S}_mehta_fd_icici_corp", scenario=S, family_id=fid,
                     holder_id=f"{S}_mehta_rajesh", holder_name="Rajesh Mehta",
                     bank="ICICI Bank", fd_type="Corporate FD",
                     principal=2.0, rate=8.2, maturity_date="2026-07-30",
                     current_value=2.09, days_to_maturity=49),
    ]

    insurance = [
        Insurance(id=f"{S}_mehta_ins_lic", scenario=S, family_id=fid,
                  holder_id=f"{S}_mehta_rajesh", holder_name="Rajesh Mehta",
                  insurer="LIC", policy_type="Term",
                  sum_assured=5.0, annual_premium=0.048,
                  nominee="", premium_due_date="2026-09-01"),
    ]

    return pms, fds, insurance


# ─────────────────────────────────────────────────────────────────────────────
# ULTRA HNI — OBEROI family  multi-asset data
# ─────────────────────────────────────────────────────────────────────────────

def _ultra_oberoi_assets():
    S = "ultra_hni"
    fid = f"{S}_oberoi"

    equities = [
        DirectEquity(id=f"{S}_oberoi_eq_reliance", scenario=S, family_id=fid,
                     holder_id=f"{S}_jai", holder_type="individual", holder_name="Jai Oberoi",
                     ticker="RELIANCE", company_name="Reliance Industries",
                     sector="Energy", market_cap_category="large",
                     quantity=10000, avg_cost=2200.0, ltp=3100.0,
                     invested_amount=22.0, current_value=31.0),
        DirectEquity(id=f"{S}_oberoi_eq_hdfcbank", scenario=S, family_id=fid,
                     holder_id=f"{S}_jai", holder_type="individual", holder_name="Jai Oberoi",
                     ticker="HDFCBANK", company_name="HDFC Bank",
                     sector="Banking", market_cap_category="large",
                     quantity=15000, avg_cost=1480.0, ltp=1920.0,
                     invested_amount=22.2, current_value=28.8),
        DirectEquity(id=f"{S}_oberoi_eq_persistent", scenario=S, family_id=fid,
                     holder_id=f"{S}_rohan", holder_type="individual", holder_name="Rohan Oberoi",
                     ticker="PERSISTENT", company_name="Persistent Systems",
                     sector="IT", market_cap_category="mid",
                     quantity=5000, avg_cost=3800.0, ltp=5800.0,
                     invested_amount=19.0, current_value=29.0),
        DirectEquity(id=f"{S}_oberoi_eq_trent", scenario=S, family_id=fid,
                     holder_id=f"{S}_rohan", holder_type="individual", holder_name="Rohan Oberoi",
                     ticker="TRENT", company_name="Trent",
                     sector="Retail", market_cap_category="mid",
                     quantity=8000, avg_cost=1100.0, ltp=1980.0,
                     invested_amount=8.8, current_value=15.84),
        DirectEquity(id=f"{S}_oberoi_eq_polycab", scenario=S, family_id=fid,
                     holder_id=f"{S}_rohan", holder_type="individual", holder_name="Rohan Oberoi",
                     ticker="POLYCAB", company_name="Polycab India",
                     sector="Industrial", market_cap_category="mid",
                     quantity=3000, avg_cost=3200.0, ltp=5400.0,
                     invested_amount=9.6, current_value=16.2),
    ]

    pms = [
        PMS(id=f"{S}_oberoi_pms_motilal", scenario=S, family_id=fid,
            holder_id=f"{S}_jai", holder_name="Jai Oberoi",
            provider="Motilal Oswal PMS", strategy="Value Strategy",
            invested_amount=80.0, current_value=112.0,
            inception_date="2017-06-01", latest_nav_date="2026-05-31",
            xirr=16.8, provenance="statement_fed"),
        PMS(id=f"{S}_oberoi_pms_avendus", scenario=S, family_id=fid,
            holder_id=f"{S}_rohan", holder_name="Rohan Oberoi",
            provider="Avendus PMS", strategy="Emerging Leaders",
            invested_amount=60.0, current_value=94.2,
            inception_date="2020-01-01", latest_nav_date="2026-05-31",
            xirr=22.4, provenance="statement_fed"),
    ]

    aif = [
        AIF(id=f"{S}_oberoi_aif_cat3", scenario=S, family_id=fid,
            holder_id=f"{S}_pvt", holder_name="Oberoi Investments Pvt Ltd",
            fund_name="Edelweiss Cat III AIF — Absolute Return",
            category="Cat III",
            commitment=100.0, drawn_down=80.0, current_value=104.8,
            vintage_year=2022, provenance="statement_fed"),
    ]

    fds = [
        FixedDeposit(id=f"{S}_oberoi_fd_sbi", scenario=S, family_id=fid,
                     holder_id=f"{S}_jai", holder_name="Jai Oberoi",
                     bank="SBI", fd_type="Bank FD",
                     principal=50.0, rate=7.25, maturity_date="2026-07-15",
                     current_value=51.8, days_to_maturity=33),
        FixedDeposit(id=f"{S}_oberoi_fd_icici", scenario=S, family_id=fid,
                     holder_id=f"{S}_priti", holder_name="Priti Oberoi",
                     bank="ICICI Bank", fd_type="Bank FD",
                     principal=40.0, rate=7.1, maturity_date="2026-08-01",
                     current_value=41.4, days_to_maturity=50),
    ]

    insurance = [
        Insurance(id=f"{S}_oberoi_ins_term", scenario=S, family_id=fid,
                  holder_id=f"{S}_jai", holder_name="Jai Oberoi",
                  insurer="LIC", policy_type="Term",
                  sum_assured=50.0, annual_premium=0.48,
                  nominee="", premium_due_date="2026-09-15"),
    ]

    return equities, pms, aif, fds, insurance


# ─────────────────────────────────────────────────────────────────────────────
# GOALS
# ─────────────────────────────────────────────────────────────────────────────

def _goals():
    S = "boutique"
    return [
        Goal(id=f"{S}_sharma_goal_retirement", scenario=S, family_id=f"{S}_sharma",
             name="Retirement 2035", target_amount=50.0,
             target_date="2035-01-01", current_value=22.0,
             status="on_track",
             linked_asset_ids=json.dumps(["b021", "b022", "b023", "b024", "b025"])),
        Goal(id=f"{S}_mehta_goal_education", scenario=S, family_id=f"{S}_mehta",
             name="Education — Aryan (2028)", target_amount=5.0,
             target_date="2028-06-01", current_value=2.8,
             status="at_risk",
             linked_asset_ids=json.dumps(["b007", "boutique_mehta_fd_hdfc"])),
    ]


# ─────────────────────────────────────────────────────────────────────────────
# GRAPH NODES + EDGES — Boutique Sharma & Ultra HNI Oberoi
# ─────────────────────────────────────────────────────────────────────────────

def _sharma_graph(equities: list, huf_holdings: list, aif_list: list):
    S = "boutique"
    fid = f"{S}_sharma"
    nodes = []
    edges = []

    # Family node
    nodes.append(GraphNode(id=fid, scenario=S, family_id=fid,
                           node_type="family", label="Sharma Family",
                           properties=json.dumps({"aum": "38.2 Cr", "city": "Pune"})))
    # Individuals
    nodes.append(GraphNode(id=f"{S}_sharma_vikram", scenario=S, family_id=fid,
                           node_type="individual", label="Vikram Sharma",
                           properties=json.dumps({"relation": "Primary", "age": 45})))
    nodes.append(GraphNode(id=f"{S}_sharma_neha", scenario=S, family_id=fid,
                           node_type="individual", label="Neha Sharma",
                           properties=json.dumps({"relation": "Spouse", "age": 42})))
    # Legal entities
    nodes.append(GraphNode(id=f"{S}_sharma_huf", scenario=S, family_id=fid,
                           node_type="legal_entity", label="Sharma HUF",
                           properties=json.dumps({"entity_type": "HUF", "pan": "AAVHS1234H"})))
    nodes.append(GraphNode(id=f"{S}_sharma_trust", scenario=S, family_id=fid,
                           node_type="legal_entity", label="Sharma Family Trust",
                           properties=json.dumps({"entity_type": "Trust", "pan": "AAVHT5678J"})))

    # Existing MF holdings (personal)
    for hid in ["b021", "b022", "b023", "b024", "b025", "b026", "b027"]:
        nodes.append(GraphNode(id=f"node_mf_{hid}", scenario=S, family_id=fid,
                               node_type="holding", label=f"MF Holding {hid}",
                               properties=json.dumps({"holding_id": hid, "asset_type": "mf"})))
        edges.append(GraphEdge(scenario=S, family_id=fid,
                               source_id=f"{S}_sharma_vikram", target_id=f"node_mf_{hid}",
                               edge_type="owns", weight=1.0))

    # HUF MF holdings
    for h in huf_holdings:
        nodes.append(GraphNode(id=f"node_mf_{h.id}", scenario=S, family_id=fid,
                               node_type="holding", label=f"MF {h.scheme_id.replace('-', ' ').title()}",
                               properties=json.dumps({"holding_id": h.id, "current_value": h.current_value,
                                                       "asset_type": "mf_huf"})))
        edges.append(GraphEdge(scenario=S, family_id=fid,
                               source_id=f"{S}_sharma_huf", target_id=f"node_mf_{h.id}",
                               edge_type="owns", weight=h.current_value / 2.0))

    # Direct equities
    for eq in equities:
        nodes.append(GraphNode(id=f"node_eq_{eq.id}", scenario=S, family_id=fid,
                               node_type="equity", label=f"{eq.ticker} ({eq.market_cap_category} cap)",
                               properties=json.dumps({"ticker": eq.ticker, "sector": eq.sector,
                                                       "market_cap": eq.market_cap_category,
                                                       "current_value": eq.current_value})))
        edges.append(GraphEdge(scenario=S, family_id=fid,
                               source_id=f"{S}_sharma_vikram", target_id=f"node_eq_{eq.id}",
                               edge_type="owns", weight=eq.current_value))

    # AIF via trust
    for aif in aif_list:
        nodes.append(GraphNode(id=f"node_aif_{aif.id}", scenario=S, family_id=fid,
                               node_type="aif", label=aif.fund_name,
                               properties=json.dumps({"category": aif.category,
                                                       "current_value": aif.current_value,
                                                       "commitment": aif.commitment})))
        edges.append(GraphEdge(scenario=S, family_id=fid,
                               source_id=f"{S}_sharma_trust", target_id=f"node_aif_{aif.id}",
                               edge_type="owns", weight=aif.current_value))

    # Person → family / entity edges
    edges.append(GraphEdge(scenario=S, family_id=fid,
                           source_id=f"{S}_sharma_vikram", target_id=fid,
                           edge_type="member_of", weight=1.0))
    edges.append(GraphEdge(scenario=S, family_id=fid,
                           source_id=f"{S}_sharma_neha", target_id=fid,
                           edge_type="member_of", weight=1.0))
    edges.append(GraphEdge(scenario=S, family_id=fid,
                           source_id=f"{S}_sharma_vikram", target_id=f"{S}_sharma_huf",
                           edge_type="member_of", weight=1.0))
    edges.append(GraphEdge(scenario=S, family_id=fid,
                           source_id=f"{S}_sharma_vikram", target_id=f"{S}_sharma_trust",
                           edge_type="trustee_of", weight=1.0))
    edges.append(GraphEdge(scenario=S, family_id=fid,
                           source_id=f"{S}_sharma_neha", target_id=f"{S}_sharma_trust",
                           edge_type="beneficiary_of", weight=1.0))

    return nodes, edges


def _oberoi_graph(equities: list, pms_list: list, aif_list: list, fds: list, insurance: list):
    S = "ultra_hni"
    fid = f"{S}_oberoi"
    nodes = []
    edges = []

    # Family node
    nodes.append(GraphNode(id=fid, scenario=S, family_id=fid,
                           node_type="family", label="Oberoi Family",
                           properties=json.dumps({"aum": "2200 Cr", "city": "Mumbai"})))
    # Individuals
    for iid, label, props in [
        (f"{S}_jai", "Jai Oberoi", {"relation": "Patriarch", "age": 68}),
        (f"{S}_priti", "Priti Oberoi", {"relation": "Spouse", "age": 64}),
        (f"{S}_rohan", "Rohan Oberoi", {"relation": "Son / MD", "age": 38}),
        (f"{S}_nisha", "Nisha Oberoi-Kapoor", {"relation": "Daughter", "age": 35}),
    ]:
        nodes.append(GraphNode(id=iid, scenario=S, family_id=fid,
                               node_type="individual", label=label,
                               properties=json.dumps(props)))
        edges.append(GraphEdge(scenario=S, family_id=fid,
                               source_id=iid, target_id=fid,
                               edge_type="member_of", weight=1.0))

    # Legal entities
    for eid, label, ntype in [
        (f"{S}_huf", "Oberoi Family HUF", "legal_entity"),
        (f"{S}_trust", "Oberoi Welfare Trust", "legal_entity"),
        (f"{S}_pvt", "Oberoi Investments Pvt Ltd", "legal_entity"),
    ]:
        nodes.append(GraphNode(id=eid, scenario=S, family_id=fid,
                               node_type="legal_entity", label=label,
                               properties=json.dumps({})))

    # Entity relationship edges
    edges.append(GraphEdge(scenario=S, family_id=fid, source_id=f"{S}_jai",
                           target_id=f"{S}_huf", edge_type="member_of", weight=1.0))
    edges.append(GraphEdge(scenario=S, family_id=fid, source_id=f"{S}_jai",
                           target_id=f"{S}_trust", edge_type="trustee_of", weight=1.0))
    edges.append(GraphEdge(scenario=S, family_id=fid, source_id=f"{S}_priti",
                           target_id=f"{S}_trust", edge_type="trustee_of", weight=1.0))
    edges.append(GraphEdge(scenario=S, family_id=fid, source_id=f"{S}_rohan",
                           target_id=f"{S}_trust", edge_type="beneficiary_of", weight=1.0))
    edges.append(GraphEdge(scenario=S, family_id=fid, source_id=f"{S}_nisha",
                           target_id=f"{S}_trust", edge_type="beneficiary_of", weight=1.0))

    # Direct equities
    for eq in equities:
        nodes.append(GraphNode(id=f"node_eq_{eq.id}", scenario=S, family_id=fid,
                               node_type="equity", label=f"{eq.ticker} ({eq.market_cap_category} cap)",
                               properties=json.dumps({"ticker": eq.ticker, "sector": eq.sector,
                                                       "market_cap": eq.market_cap_category,
                                                       "current_value": eq.current_value})))
        edges.append(GraphEdge(scenario=S, family_id=fid,
                               source_id=eq.holder_id, target_id=f"node_eq_{eq.id}",
                               edge_type="owns", weight=eq.current_value))

    # PMS
    for p in pms_list:
        nodes.append(GraphNode(id=f"node_pms_{p.id}", scenario=S, family_id=fid,
                               node_type="pms", label=f"{p.provider} — {p.strategy}",
                               properties=json.dumps({"provider": p.provider,
                                                       "current_value": p.current_value,
                                                       "xirr": p.xirr})))
        edges.append(GraphEdge(scenario=S, family_id=fid,
                               source_id=p.holder_id, target_id=f"node_pms_{p.id}",
                               edge_type="owns", weight=p.current_value))

    # AIF
    for a in aif_list:
        nodes.append(GraphNode(id=f"node_aif_{a.id}", scenario=S, family_id=fid,
                               node_type="aif", label=a.fund_name,
                               properties=json.dumps({"category": a.category,
                                                       "current_value": a.current_value})))
        edges.append(GraphEdge(scenario=S, family_id=fid,
                               source_id=a.holder_id, target_id=f"node_aif_{a.id}",
                               edge_type="owns", weight=a.current_value))

    # FDs
    for fd in fds:
        nodes.append(GraphNode(id=f"node_fd_{fd.id}", scenario=S, family_id=fid,
                               node_type="fd", label=f"{fd.bank} FD ({fd.days_to_maturity}d)",
                               properties=json.dumps({"bank": fd.bank, "rate": fd.rate,
                                                       "principal": fd.principal,
                                                       "days_to_maturity": fd.days_to_maturity})))
        edges.append(GraphEdge(scenario=S, family_id=fid,
                               source_id=fd.holder_id, target_id=f"node_fd_{fd.id}",
                               edge_type="owns", weight=fd.current_value))

    return nodes, edges


def seed_all(session: Session):
    # Skip if already seeded
    if session.get(ScenarioMeta, "boutique"):
        return

    # ── Phase 1: schemes + scenario meta (no FK deps) ──────────────────────
    for obj in SCHEMES:
        session.add(obj)
    for obj in SCENARIO_META:
        session.add(obj)
    session.commit()

    # SchemeHoldings FK-reference mf_schemes only — safe after phase 1
    for obj in _scheme_holdings():
        session.add(obj)

    # ── Phase 2: everything that references families / mf_schemes ──────────

    # Boutique
    for obj in _boutique_families() + _boutique_individuals() + _boutique_holdings():
        session.add(obj)
    for obj in _boutique_metrics():
        session.add(obj)

    # Ultra HNI
    for obj in _ultra_families() + _ultra_individuals() + _ultra_entities() + _ultra_holdings():
        session.add(obj)
    for obj in _ultra_relationships():
        session.add(obj)
    for obj in _ultra_metrics():
        session.add(obj)

    # Growth Story
    for obj in _growth_families() + _growth_individuals() + _growth_holdings():
        session.add(obj)
    for obj in _growth_metrics():
        session.add(obj)

    # Stressed
    for obj in _stressed_families() + _stressed_individuals() + _stressed_holdings():
        session.add(obj)
    for obj in _stressed_metrics():
        session.add(obj)

    session.commit()

    # ── Phase 3: multi-asset data (references families committed in phase 2) ─
    # Boutique Sharma
    sharma_entities = _boutique_sharma_entities()
    for obj in sharma_entities:
        session.add(obj)
    sharma_equities, sharma_huf_holdings, sharma_aif = _boutique_sharma_assets()
    for obj in sharma_equities + sharma_huf_holdings + sharma_aif:
        session.add(obj)

    # Boutique Mehta
    mehta_pms, mehta_fds, mehta_insurance = _boutique_mehta_assets()
    for obj in mehta_pms + mehta_fds + mehta_insurance:
        session.add(obj)

    # Ultra HNI Oberoi
    ob_equities, ob_pms, ob_aif, ob_fds, ob_insurance = _ultra_oberoi_assets()
    for obj in ob_equities + ob_pms + ob_aif + ob_fds + ob_insurance:
        session.add(obj)

    # Goals
    for obj in _goals():
        session.add(obj)

    session.commit()

    # ── Phase 4: graph nodes + edges (references all entities committed above) ─
    sharma_nodes, sharma_edges = _sharma_graph(sharma_equities, sharma_huf_holdings, sharma_aif)
    for obj in sharma_nodes + sharma_edges:
        session.add(obj)

    oberoi_nodes, oberoi_edges = _oberoi_graph(ob_equities, ob_pms, ob_aif, ob_fds, ob_insurance)
    for obj in oberoi_nodes + oberoi_edges:
        session.add(obj)

    session.commit()

    # ── Phase 5: agent events + proposals (Phase C) ───────────────────────────
    from app.services.agent_seed import seed_agent_data
    seed_agent_data(session)

    print("✅ Seed complete — all 4 scenarios + multi-asset + graph + agents loaded.")
