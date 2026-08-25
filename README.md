# csm-account-intelligence

**A CSM toolkit that thinks about the customer, not just the CSM.**

Churn risk scoring, AI-powered QBR prep, and — the differentiator — a professional customer-facing Account Health Report PDF your customers actually open.

Built by a CSM who got tired of spending 3 hours prepping for QBRs and watching churn happen before anyone noticed.


> **All account data in this repo is synthetic.** `accounts.csv` contains invented companies,
> contract values and NPS scores generated purely to make the scoring model runnable.
> No real customer, employer or client data appears anywhere in this repository.

---

## What's Inside

| Module | What It Does |
|---|---|
| `churn_scorer.py` | Calculates composite churn risk (0-100) per account based on adoption, NPS, support, and renewal signals |
| `qbr_generator.py` | Generates structured QBR briefs using OpenAI API (falls back gracefully without a key) |
| `account_health_report.py` | Produces a polished, customer-facing PDF health report |
| `csm_intelligence.py` | CLI runner — risk dashboard, report generation, QBR prep |
| `sample_data/accounts.csv` | Realistic anonymized account dataset to run immediately |

---

## Sample Output

### Risk Dashboard
```
══════════════════════════════════════════════════════════════════════
  CSM ACCOUNT RISK DASHBOARD
══════════════════════════════════════════════════════════════════════
  COMPANY                      TIER             RISK  LEVEL    RENEWAL            ARR
──────────────────────────────────────────────────────────────────────
  Bluerock Manufacturing       Mid-Market      78.8  🔴 HIGH   2026-05-01   $   38,000
  Clearwater Municipal         SMB             76.2  🔴 HIGH   2026-02-01   $   28,000
  Cascade Logistics            Mid-Market      51.5  🟡 MEDIUM 2026-01-15   $   42,000
  Apex Consulting Group        Mid-Market      28.5  🟢 LOW    2025-09-01   $   55,000
  Meridian Financial           Enterprise      14.0  🟢 LOW    2026-03-01   $   85,000
══════════════════════════════════════════════════════════════════════
  HIGH RISK accounts: 2 | ARR at risk: $66,000
══════════════════════════════════════════════════════════════════════
```

### Customer-Facing PDF
The health report PDF includes:
- KPI scorecard (health score, seat adoption, NPS, renewal timeline, ARR)
- Visual adoption progress bars
- Executive summary
- Wins & areas to address
- Recommended next steps
- Growth opportunities

---

## Quickstart

```bash
git clone https://github.com/jeypnet/csm-account-intelligence.git
cd csm-account-intelligence
pip install -r requirements.txt
```

**Run the risk dashboard:**
```bash
python csm_intelligence.py risk
```

**Generate a PDF health report for one account:**
```bash
python csm_intelligence.py report --account A002
```

**Generate reports for all accounts:**
```bash
python csm_intelligence.py report --all
```

**Generate a QBR brief:**
```bash
python csm_intelligence.py qbr --account A001
```

---

## OpenAI Integration (Optional)

Set your API key to enable AI-powered QBR generation:

```bash
export OPENAI_API_KEY=your_key_here
python csm_intelligence.py qbr --account A001
```

Without an API key, the toolkit falls back to a rules-based QBR generator automatically — no errors, no setup required.

---

## Account Data Format

Drop your own account data into `sample_data/accounts.csv`:

```
account_id, company_name, csm_owner, contract_value, renewal_date,
industry, tier, seats_purchased, seats_active, logins_last_30d,
support_tickets_open, support_tickets_resolved, nps_score,
last_qbr_date, onboarding_complete, integrations_live, health_score
```

---

## Churn Risk Scoring Model

| Signal | Weight | What It Measures |
|---|---|---|
| Seat adoption | 25% | % of purchased seats actively used |
| Login frequency | 20% | Logins per active seat per month |
| Support burden | 20% | Ratio of open to resolved tickets |
| NPS score | 15% | Customer sentiment |
| Onboarding completion | 10% | Platform setup status |
| Integrations live | 5% | Platform stickiness |
| Renewal proximity | 5% | Days until contract renewal |

Modeled after enterprise CS platforms (Gainsight, Totango) — adapted for a lean Python stack.

---

## Requirements

```
reportlab>=4.0.0
openai>=1.0.0     # optional — for AI-powered QBR generation
python-dotenv>=1.0.0
```

Python 3.10+ required.

---

## Background

Built from hands-on enterprise SaaS customer success work. The customer-facing PDF report solves a real problem: most CS tooling is inward-facing. The Account Health Report is designed to be sent directly to your customer's executive sponsor — giving them visibility into their own adoption and a clear picture of what comes next.

The result is a customer who feels informed, supported, and invested — not just managed.

---

*Part of the [jeypnet](https://github.com/jeypnet) project portfolio.*
*I build AI agents, MCP servers and LLM-powered automation. [github.com/jeypnet](https://github.com/jeypnet)*
