"""
qbr_generator.py
----------------
AI-powered Quarterly Business Review (QBR) prep generator.

Takes account data and generates a structured QBR brief
using the OpenAI API — covering wins, risks, recommended
talking points, and expansion opportunities.

Saves CSMs 2-3 hours of prep per account.
"""

import json
import logging
from churn_scorer import Account

log = logging.getLogger("qbr_generator")

try:
    from openai import OpenAI
    OPENAI_AVAILABLE = True
except ImportError:
    OPENAI_AVAILABLE = False
    log.warning("openai package not installed. Run: pip install openai")


def generate_qbr_brief(account: Account, api_key: str) -> dict:
    """
    Generate a structured QBR brief for an account using OpenAI.

    Args:
        account: Account dataclass with health and risk data
        api_key: OpenAI API key

    Returns:
        Dict with QBR sections: executive_summary, wins, risks,
        talking_points, expansion_opportunities, next_steps
    """
    if not OPENAI_AVAILABLE:
        return _fallback_qbr(account)

    client = OpenAI(api_key=api_key)

    adoption_pct = round(account.seats_active / account.seats_purchased * 100) if account.seats_purchased else 0

    prompt = f"""You are a senior Customer Success Manager preparing for a Quarterly Business Review (QBR) with {account.company_name}.

Account Data:
- Company: {account.company_name}
- Industry: {account.industry}
- Tier: {account.tier}
- Contract Value: ${account.contract_value:,.0f}/year
- Renewal Date: {account.renewal_date}
- Seat Adoption: {adoption_pct}% ({account.seats_active}/{account.seats_purchased} seats active)
- Logins Last 30 Days: {account.logins_last_30d}
- Open Support Tickets: {account.support_tickets_open}
- NPS Score: {account.nps_score}
- Onboarding Complete: {account.onboarding_complete}
- Integrations Live: {account.integrations_live}
- Health Score: {account.health_score}/100
- Churn Risk: {account.churn_risk}/100 ({account.risk_level})
- Risk Factors: {', '.join(account.risk_factors) if account.risk_factors else 'None identified'}

Generate a professional QBR brief in JSON format with these exact keys:
- executive_summary: 2-3 sentence overview of account health
- wins: list of 3 specific wins/achievements to highlight
- risks: list of specific risks to address honestly
- talking_points: list of 4-5 key talking points for the meeting
- expansion_opportunities: list of 2-3 realistic upsell/expansion angles
- next_steps: list of 3-4 concrete next steps with owners

Return ONLY valid JSON. No preamble, no markdown."""

    try:
        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[{"role": "user", "content": prompt}],
            temperature=0.4,
            max_tokens=1000,
        )
        content = response.choices[0].message.content.strip()
        # Strip markdown fences if present
        content = content.replace("```json", "").replace("```", "").strip()
        return json.loads(content)
    except Exception as e:
        log.error(f"OpenAI API error for {account.company_name}: {e}")
        return _fallback_qbr(account)


def _fallback_qbr(account: Account) -> dict:
    """
    Generate a rule-based QBR brief without OpenAI.
    Used as fallback when API key is not available.
    """
    adoption_pct = round(account.seats_active / account.seats_purchased * 100) if account.seats_purchased else 0

    wins = []
    if adoption_pct >= 80:
        wins.append(f"Strong seat adoption at {adoption_pct}% — team is actively using the platform")
    if account.nps_score >= 60:
        wins.append(f"Positive NPS of {account.nps_score} — users are satisfied with the product")
    if account.integrations_live >= 3:
        wins.append(f"{account.integrations_live} integrations live — deep platform integration achieved")
    if account.support_tickets_open <= 2:
        wins.append("Clean support queue — no outstanding critical issues")
    if not wins:
        wins.append("Account is live and operational")

    risks = account.risk_factors if account.risk_factors else ["No critical risks identified at this time"]

    return {
        "executive_summary": (
            f"{account.company_name} currently has a health score of {account.health_score}/100 "
            f"with a {account.risk_level.lower()} churn risk profile. "
            f"Seat adoption is at {adoption_pct}% with renewal approaching on {account.renewal_date}."
        ),
        "wins": wins[:3],
        "risks": risks[:3],
        "talking_points": [
            f"Review adoption metrics — {adoption_pct}% of seats active",
            f"Address {account.support_tickets_open} open support tickets",
            f"Discuss renewal timeline — {(account.renewal_date - __import__('datetime').date.today()).days} days out",
            "Preview upcoming product roadmap features",
            "Explore expansion opportunities based on current usage patterns",
        ],
        "expansion_opportunities": [
            "Seat expansion to cover remaining unlicensed users",
            "Additional integrations to increase platform stickiness",
            "Premium support tier for faster SLA response",
        ],
        "next_steps": [
            f"CSM to follow up on open support tickets within 48 hours",
            f"Schedule technical onboarding session for inactive seats",
            f"Send renewal proposal 60 days before {account.renewal_date}",
            "Share product roadmap deck with executive sponsor",
        ],
    }
