import streamlit as st
import pandas as pd
from analysis import (
    load_data, total_spend_summary, unused_tools, duplicate_categories,
    seat_waste, sprawl_checklist
)
from branding import with_elara_footer

st.set_page_config(page_title="Elara — SaaS Sprawl Audit", page_icon="logo-dark.png", layout="wide")

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Syne:wght@600;700;800&family=DM+Sans:wght@300;400;500&display=swap');
html, body, [class*="css"] { font-family: 'DM Sans', sans-serif; }
.stApp { background: #0F1521; }
h1, h2, h3 { font-family: 'Syne', sans-serif !important; letter-spacing: -0.01em; }
.elara-title { font-family: 'Syne', sans-serif; font-weight: 800; font-size: 26px; color: #F4F8FB; }
.elara-subtitle { color: #8895A7; font-size: 14.5px; margin-top: -2px; }
.elara-divider { border: none; border-top: 1px solid rgba(255,255,255,0.08); margin: 28px 0; }
.elara-card { background: #1A2535; border: 1px solid rgba(255,255,255,0.08); border-radius: 12px; padding: 22px 24px; margin-bottom: 14px; }
.elara-card-label { font-size: 11px; letter-spacing: 0.1em; text-transform: uppercase; color: #3D9A6A; margin-bottom: 8px; font-weight: 500; }
.elara-footer { text-align: center; color: #4A5568; font-size: 12.5px; margin-top: 60px; padding-top: 20px; border-top: 1px solid rgba(255,255,255,0.06); }
.elara-footer span { color: #3D9A6A; }
.big-stat { font-family: 'Syne', sans-serif; font-weight: 800; font-size: 40px; color: #D9622B; }
.big-stat-label { color: #8895A7; font-size: 13px; text-transform: uppercase; letter-spacing: 0.08em; }
</style>
""", unsafe_allow_html=True)

col_logo, col_title = st.columns([1, 9])
with col_logo:
    st.image("logo-dark.png", width=64)
with col_title:
    st.markdown('<div class="elara-title">SaaS Subscription Sprawl Audit</div>', unsafe_allow_html=True)
    st.markdown('<div class="elara-subtitle">What your business is quietly paying for tools nobody\'s using</div>', unsafe_allow_html=True)

st.markdown('<hr class="elara-divider">', unsafe_allow_html=True)

st.info(
    "Illustrative dataset for a fictional 45-person company (Meridian Digital), built to show "
    "the real, common sprawl patterns: tools nobody's logged into in months, duplicate tools "
    "covering the same job, and licensed seats sitting empty."
)

df = load_data()
summary = total_spend_summary(df)
checklist = sprawl_checklist(df)

col1, col2, col3 = st.columns(3)
with col1:
    st.markdown(f'<div class="elara-card"><div class="elara-card-label">Total Annual Spend</div><div class="big-stat" style="color:#F4F8FB;">R{summary["total_annual_spend"]:,.0f}</div></div>', unsafe_allow_html=True)
with col2:
    st.markdown(f'<div class="elara-card"><div class="elara-card-label">Recoverable Annually</div><div class="big-stat">R{checklist["total_recoverable_annual"]:,.0f}</div></div>', unsafe_allow_html=True)
with col3:
    pct = round(checklist["total_recoverable_annual"] / summary["total_annual_spend"] * 100, 1)
    st.markdown(f'<div class="elara-card"><div class="elara-card-label">% of Spend Recoverable</div><div class="big-stat">{pct}%</div></div>', unsafe_allow_html=True)

st.warning(checklist["note"])

tab1, tab2, tab3 = st.tabs(["🔴 Unused Tools", "🟠 Duplicate Categories", "🟡 Wasted Seats"])

with tab1:
    st.write(f"Tools with no login in 60+ days — pure cost, no value: **R{checklist['unused_tool_monthly_cost']:,.0f}/month**")
    unused = unused_tools(df)
    st.dataframe(unused[["tool_name", "category", "department", "monthly_cost_zar", "last_login_days_ago"]], hide_index=True, use_container_width=True)

with tab2:
    st.write(f"Categories with overlapping tools — consolidation opportunity: **R{checklist['duplicate_tool_recoverable_monthly']:,.0f}/month**")
    duplicates = duplicate_categories(df)
    st.dataframe(duplicates[["tool_name", "category", "department", "monthly_cost_zar", "active_users_30d"]], hide_index=True, use_container_width=True)

with tab3:
    st.write(f"Licensed seats sitting empty — paying per-seat for people who aren't there: **R{checklist['wasted_seat_monthly_cost']:,.0f}/month**")
    wasted = seat_waste(df)
    st.dataframe(wasted[["tool_name", "licensed_seats", "active_users_30d", "utilization_pct", "wasted_seat_cost"]], hide_index=True, use_container_width=True)

st.markdown('<hr class="elara-divider">', unsafe_allow_html=True)
st.subheader("📋 Full Recoverable Spend Summary")
st.text(checklist["note"])

report_text = with_elara_footer(
    f"SaaS Subscription Sprawl Audit\n"
    f"Total annual spend: R{summary['total_annual_spend']:,.0f}\n"
    f"Total recoverable annually: R{checklist['total_recoverable_annual']:,.0f}\n\n"
    f"{checklist['note']}"
)
st.download_button("⬇️ Download audit summary", report_text, file_name="saas_sprawl_audit.txt", mime="text/plain")

st.markdown(
    '<div class="elara-footer">Built by <span>Elara</span> — data science-driven risk & compliance automation · elara-data.netlify.app</div>',
    unsafe_allow_html=True,
)
