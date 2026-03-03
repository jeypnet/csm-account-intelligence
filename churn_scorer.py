"""
churn_scorer.py
---------------
Churn risk scoring engine for enterprise SaaS accounts.

Calculates a composite churn risk score (0-100) based on
product adoption signals, support health, engagement, and
contract proximity. Higher score = higher risk.

Modeled after enterprise CS platforms (Gainsight, Totango)
adapted for a lean Python stack.
"""

import csv
import logging
from dataclasses import dataclass, field
from datetime import datetime, date
from typing import Optional

log = logging.getLogger("churn_scorer")

# ── Risk Weights ───────────────────────────────────────────────────────────────
W_SEAT_ADOPTION     = 0.25   # % of seats actively used
W_LOGIN_FREQUENCY   = 0.20   # logins per active seat per month
W_SUPPORT_BURDEN    = 0.20   # open ticket ratio
W_NPS               = 0.15   # net promoter score
W_ONBOARDING        = 0.10   # onboarding completion
W_INTEGRATIONS      = 0.05   # integrations live
W_RENEWAL_PROXIMITY = 0.05   # days to renewal

RISK_THRESHOLD_HIGH   = 65
RISK_THRESHOLD_MEDIUM = 40


@dataclass
class Account:
    account_id: str
    company_name: str
    csm_owner: str
    contract_value: float
    renewal_date: date
    industry: str
    tier: str
    seats_purchased: int
    seats_active: int
    logins_last_30d: int
    support_tickets_open: int
    support_tickets_resolved: int
    nps_score: int
    last_qbr_date: Optional[date]
    onboarding_complete: bool
    integrations_live: int
    health_score: float
    churn_risk: float = 0.0
    risk_level: str = ""
    risk_factors: list = field(default_factory=list)
    recommended_actions: list = field(default_factory=list)


def _score_seat_adoption(seats_purchased: int, seats_active: int) -> float:
    """Higher adoption = lower risk. Returns risk contribution 0-100."""
    if seats_purchased == 0:
        return 50.0
    ratio = seats_active / seats_purchased
    if ratio >= 0.90: return 0.0
    if ratio >= 0.75: return 20.0
    if ratio >= 0.50: return 50.0
    if ratio >= 0.25: return 75.0
    return 100.0


def _score_login_frequency(logins: int, seats_active: int) -> float:
    """Logins per active seat per month. Low frequency = high risk."""
    if seats_active == 0:
        return 100.0
    freq = logins / seats_active
    if freq >= 15: return 0.0
    if freq >= 8:  return 20.0
    if freq >= 4:  return 45.0
    if freq >= 1:  return 70.0
    return 100.0


def _score_support_burden(open_tickets: int, resolved_tickets: int) -> float:
    """High open/resolved ratio = unresolved issues = churn risk."""
    total = open_tickets + resolved_tickets
    if total == 0:
        return 10.0
    ratio = open_tickets / total
    if ratio <= 0.05: return 0.0
    if ratio <= 0.15: return 20.0
    if ratio <= 0.30: return 50.0
    if ratio <= 0.50: return 75.0
    return 100.0


def _score_nps(nps: int) -> float:
    """NPS below 50 is a strong churn signal."""
    if nps >= 70: return 0.0
    if nps >= 50: return 20.0
    if nps >= 30: return 50.0
    if nps >= 0:  return 75.0
    return 100.0


def _score_renewal_proximity(renewal_date: date) -> float:
    """Accounts renewing within 60 days need immediate attention."""
    days = (renewal_date - date.today()).days
    if days < 0:   return 100.0   # Already past renewal
    if days <= 30: return 80.0
    if days <= 60: return 50.0
    if days <= 90: return 20.0
    return 0.0


def calculate_churn_risk(account: Account) -> Account:
    """Calculate composite churn risk and recommended actions."""
    factors = []
    actions = []

    seat_risk       = _score_seat_adoption(account.seats_purchased, account.seats_active)
    login_risk      = _score_login_frequency(account.logins_last_30d, account.seats_active)
    support_risk    = _score_support_burden(account.support_tickets_open, account.support_tickets_resolved)
    nps_risk        = _score_nps(account.nps_score)
    onboard_risk    = 0.0 if account.onboarding_complete else 80.0
    integration_risk = max(0.0, 60.0 - (account.integrations_live * 10))
    renewal_risk    = _score_renewal_proximity(account.renewal_date)

    risk = (
        seat_risk       * W_SEAT_ADOPTION +
        login_risk      * W_LOGIN_FREQUENCY +
        support_risk    * W_SUPPORT_BURDEN +
        nps_risk        * W_NPS +
        onboard_risk    * W_ONBOARDING +
        integration_risk * W_INTEGRATIONS +
        renewal_risk    * W_RENEWAL_PROXIMITY
    )

    # ── Risk Factors ───────────────────────────────────────────────────────────
    adoption_pct = (account.seats_active / account.seats_purchased * 100) if account.seats_purchased else 0
    if seat_risk >= 50:
        factors.append(f"Low seat adoption ({adoption_pct:.0f}% of {account.seats_purchased} seats active)")
        actions.append("Schedule adoption review call — identify unused seat owners and blockers")

    if login_risk >= 50:
        freq = account.logins_last_30d / max(account.seats_active, 1)
        factors.append(f"Low login frequency ({freq:.1f} logins/seat/month)")
        actions.append("Send personalized re-engagement sequence to low-activity users")

    if support_risk >= 50:
        factors.append(f"{account.support_tickets_open} open support tickets unresolved")
        actions.append("Escalate open tickets — unresolved issues are the #1 churn driver")

    if nps_risk >= 50:
        factors.append(f"Low NPS score ({account.nps_score})")
        actions.append("Book executive sponsor call — understand detractor sentiment directly")

    if not account.onboarding_complete:
        factors.append("Onboarding not completed")
        actions.append("Restart onboarding — assign dedicated session with implementation lead")

    if account.integrations_live == 0:
        factors.append("No integrations configured — low platform stickiness")
        actions.append("Identify top integration opportunity and run guided setup session")

    if renewal_risk >= 50:
        days = (account.renewal_date - date.today()).days
        factors.append(f"Renewal in {days} days — window closing")
        actions.append("Initiate renewal conversation — present ROI summary and expansion options")

    account.churn_risk = round(min(100.0, risk), 1)
    account.risk_factors = factors
    account.recommended_actions = actions

    if account.churn_risk >= RISK_THRESHOLD_HIGH:
        account.risk_level = "HIGH"
    elif account.churn_risk >= RISK_THRESHOLD_MEDIUM:
        account.risk_level = "MEDIUM"
    else:
        account.risk_level = "LOW"

    return account


def load_accounts(filepath: str) -> list[Account]:
    """Load accounts from CSV and calculate churn risk for each."""
    accounts = []
    with open(filepath, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            renewal = datetime.strptime(row["renewal_date"], "%Y-%m-%d").date()
            last_qbr = None
            if row.get("last_qbr_date"):
                try:
                    last_qbr = datetime.strptime(row["last_qbr_date"], "%Y-%m-%d").date()
                except ValueError:
                    pass

            account = Account(
                account_id=row["account_id"],
                company_name=row["company_name"],
                csm_owner=row["csm_owner"],
                contract_value=float(row["contract_value"]),
                renewal_date=renewal,
                industry=row["industry"],
                tier=row["tier"],
                seats_purchased=int(row["seats_purchased"]),
                seats_active=int(row["seats_active"]),
                logins_last_30d=int(row["logins_last_30d"]),
                support_tickets_open=int(row["support_tickets_open"]),
                support_tickets_resolved=int(row["support_tickets_resolved"]),
                nps_score=int(row["nps_score"]),
                last_qbr_date=last_qbr,
                onboarding_complete=row["onboarding_complete"].lower() == "true",
                integrations_live=int(row["integrations_live"]),
                health_score=float(row["health_score"]),
            )
            calculate_churn_risk(account)
            accounts.append(account)

    log.info(f"Loaded {len(accounts)} accounts — "
             f"HIGH: {sum(1 for a in accounts if a.risk_level=='HIGH')} | "
             f"MEDIUM: {sum(1 for a in accounts if a.risk_level=='MEDIUM')} | "
             f"LOW: {sum(1 for a in accounts if a.risk_level=='LOW')}")
    return accounts
