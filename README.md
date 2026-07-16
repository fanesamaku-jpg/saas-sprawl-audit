# SaaS Subscription Sprawl Audit

**What your business is quietly paying for tools nobody's using** — R628,800/year in recoverable spend identified on an illustrative 45-person company's SaaS stack, out of ~R1.06M total annual spend.

## The three patterns this catches

1. **Unused tools** — no login in 60+ days, pure cost with zero value
2. **Duplicate categories** — 2-3 tools covering the same job (two project management tools, two CRMs, two password managers), a real and extremely common consolidation opportunity
3. **Wasted seats** — licensed per-seat pricing for people who never log in

## Why this is a genuinely different pain point

Most audits in this portfolio quantify risk. This one quantifies straightforward, recoverable waste — a number almost every growing business has and almost nobody has actually calculated, because nobody owns "checking every subscription" as a job.

## Data

Illustrative dataset for a fictional 45-person company (Meridian Digital), deliberately built with real, common sprawl patterns — disclosed as such rather than presented as a real company's numbers.

## Pipeline

```
data/
  meridian_saas_subscriptions.csv   ← illustrative subscription inventory
generate_data.py                     ← builds the dataset
analysis.py                           ← unused/duplicate/seat-waste detection + savings checklist
branding.py                           ← Elara footer utility
app.py                                 ← branded Streamlit interface
tests/test_analysis.py                ← 10 tests covering all three detection patterns
```

## Run it yourself

```bash
pip install streamlit pandas pytest
python3 generate_data.py
python3 -m pytest tests/test_analysis.py -v
streamlit run app.py
```

## Stack

Python · pandas · Streamlit · pytest

## About

Built by Elara — data science-driven risk & compliance automation.

📱 +27 83 782 5454 · ✉️ fanesamaku@gmail.com · elara-data.netlify.app
