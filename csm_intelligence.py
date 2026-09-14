"""
csm_intelligence.py
-------------------
CSM Account Intelligence Toolkit — Main Runner

Commands:
  report   -- Generate full health report + PDF for one or all accounts
  risk     -- Print churn risk summary for all accounts
  qbr      -- Generate QBR brief for a specific account

Usage:
  python csm_intelligence.py risk
  python csm_intelligence.py report --account A002
  python csm_intelligence.py report --all
  python csm_intelligence.py qbr --account A001
"""

import argparse
import logging
import os
from pathlib import Path
from churn_scorer import load_accounts
from qbr_generator import generate_qbr_brief, _fallback_qbr
from account_health_report import generate_health_report

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
log = logging.getLogger("csm_intelligence")

DEFAULT_CSV = str(Path(__file__).with_name("accounts.csv"))
OPENAI_KEY  = os.getenv("OPENAI_API_KEY", "")


def cmd_risk(args):
    """Print churn risk summary for all accounts."""
    accounts = load_accounts(args.data)

    print("\n" + "═" * 70)
    print("  CSM ACCOUNT RISK DASHBOARD")
    print("═" * 70)
    print(f"  {'COMPANY':<28} {'TIER':<14} {'RISK':>6}  {'LEVEL':<8} {'RENEWAL':<12} {'ARR':>10}")
    print("─" * 70)

    for a in sorted(accounts, key=lambda x: x.churn_risk, reverse=True):
        flag = "🔴" if a.risk_level == "HIGH" else "🟡" if a.risk_level == "MEDIUM" else "🟢"
        print(f"  {a.company_name:<28} {a.tier:<14} {a.churn_risk:>5.1f}  "
              f"{flag} {a.risk_level:<6} {str(a.renewal_date):<12} ${a.contract_value:>9,.0f}")

    high  = [a for a in accounts if a.risk_level == "HIGH"]
    total_arr_at_risk = sum(a.contract_value for a in high)
    print("═" * 70)
    print(f"  HIGH RISK accounts: {len(high)} | ARR at risk: ${total_arr_at_risk:,.0f}")
    print("═" * 70 + "\n")


def cmd_report(args):
    """Generate health report PDF for one or all accounts."""
    accounts = load_accounts(args.data)
    os.makedirs("reports", exist_ok=True)

    if args.all:
        targets = accounts
    elif args.account:
        targets = [a for a in accounts if a.account_id == args.account]
        if not targets:
            log.error(f"Account {args.account} not found.")
            return
    else:
        log.error("Specify --account ACCOUNT_ID or --all")
        return

    for account in targets:
        log.info(f"Generating report for {account.company_name}...")
        brief = generate_qbr_brief(account, OPENAI_KEY) if OPENAI_KEY else _fallback_qbr(account)
        path  = f"reports/{account.account_id}_{account.company_name.replace(' ', '_')}_HealthReport.pdf"
        generate_health_report(account, brief, path)

    print(f"\n  {len(targets)} report(s) saved to /reports/\n")


def cmd_qbr(args):
    """Print QBR brief for a specific account."""
    accounts = load_accounts(args.data)
    targets  = [a for a in accounts if a.account_id == args.account]

    if not targets:
        log.error(f"Account {args.account} not found.")
        return

    account = targets[0]
    brief   = generate_qbr_brief(account, OPENAI_KEY) if OPENAI_KEY else _fallback_qbr(account)

    print(f"\n{'═'*60}")
    print(f"  QBR BRIEF — {account.company_name}")
    print(f"{'═'*60}")
    print(f"\n  EXECUTIVE SUMMARY\n  {brief['executive_summary']}\n")

    for section, label in [
        ("wins",                   "WINS"),
        ("risks",                  "RISKS"),
        ("talking_points",         "TALKING POINTS"),
        ("expansion_opportunities","EXPANSION OPPORTUNITIES"),
        ("next_steps",             "NEXT STEPS"),
    ]:
        print(f"  {label}")
        for item in brief.get(section, []):
            print(f"    • {item}")
        print()
    print("═" * 60 + "\n")


def main():
    parser = argparse.ArgumentParser(
        description="CSM Account Intelligence Toolkit — JP Pacheco / jeypnet"
    )
    parser.add_argument("--data", default=DEFAULT_CSV, help="Path to accounts CSV")
    sub = parser.add_subparsers(dest="command")

    sub.add_parser("risk", help="Print churn risk dashboard")

    p_report = sub.add_parser("report", help="Generate PDF health report")
    p_report.add_argument("--account", help="Account ID (e.g. A001)")
    p_report.add_argument("--all", action="store_true", help="Generate for all accounts")

    p_qbr = sub.add_parser("qbr", help="Generate QBR brief")
    p_qbr.add_argument("--account", required=True, help="Account ID (e.g. A001)")

    args = parser.parse_args()

    if args.command == "risk":
        cmd_risk(args)
    elif args.command == "report":
        cmd_report(args)
    elif args.command == "qbr":
        cmd_qbr(args)
    else:
        parser.print_help()


if __name__ == "__main__":
    main()
