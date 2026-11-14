# Customer account intelligence

![Customer Account Intelligence: account health and churn-risk scoring, AI-written QBR briefs and customer-facing reports](docs/cover.png)

**Customer operations / SaaS · Demonstration with synthetic data · AI-assisted portfolio project**

Turn account signals into a prioritized risk dashboard, a Quarterly Business Review (QBR) brief, and a customer-facing PDF. This project shows how I connect customer-success workflows with automation and optional LLM assistance.

**See the result:** [Open the sample account report](A002_Cascade_Logistics_HealthReport.pdf). The companies, contract values, and account activity in the sample data are invented; they are not client references.

## Problem, approach, and contribution

Account reviews require combining adoption, support, sentiment, and renewal information. This toolkit makes that information usable in two ways: a risk queue for the operator and an executive report for the customer.

My contribution is translating the customer workflow into a scoring model, report structure, and AI-assisted implementation. The scoring is deterministic. An optional OpenAI integration drafts QBR content; without a key, rules generate the brief.

| Component | What to inspect |
|---|---|
| `churn_scorer.py` | Weighted adoption, activity, support, NPS, onboarding, integration, and renewal signals |
| `qbr_generator.py` | Structured LLM prompt and rules-based fallback |
| `account_health_report.py` | Customer-facing PDF generation |
| `csm_intelligence.py` | Dashboard, brief, and report commands |
| `accounts.csv` | Eight synthetic accounts across example industries |

## Run the demonstration

Python 3.10+:

```bash
git clone https://github.com/jeypnet/csm-account-intelligence.git
cd csm-account-intelligence
python -m pip install -r requirements.txt
python csm_intelligence.py risk
python csm_intelligence.py qbr --account A001
python csm_intelligence.py report --account A002
```

No API key is needed. Generated PDFs go into `reports/`. Generate all eight with `python csm_intelligence.py report --all`.

Optional AI generation:

```bash
python -m pip install -r requirements-ai.txt
```

Set `OPENAI_API_KEY` in your process environment, then run the QBR command. The application does not load a `.env` file. With an API key, account fields are sent to OpenAI; use synthetic data for this public demonstration.

## Scope and interpretation

- Risk scores are explainable heuristics, not validated churn probabilities.
- Sample renewal dates are fixed, so scores and generated text change as the current date changes.
- The public repository demonstrates the workflow; it does not establish measured time savings or customer outcomes.
- Review generated recommendations before sharing them.
- Keep any real account data outside the repository. Generated reports, environment files, and `private_data/` are ignored by Git.

[Back to JP's portfolio](https://github.com/jeypnet)
