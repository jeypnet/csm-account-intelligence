"""
account_health_report.py
------------------------
Generates a professional, customer-facing Account Health Report PDF.

This is the differentiator — not just a CSM tool, but a polished
deliverable you send directly to your customer. Mirrors what
enterprise CS platforms like Gainsight charge tens of thousands
for, built in pure Python with reportlab.

Output: A clean, branded PDF the customer's VP/exec will actually read.
"""

import logging
from datetime import date, datetime
from churn_scorer import Account

log = logging.getLogger("account_health_report")

try:
    from reportlab.lib.pagesizes import letter
    from reportlab.lib import colors
    from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
    from reportlab.lib.units import inch
    from reportlab.platypus import (
        SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle,
        HRFlowable, KeepTogether
    )
    from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT
    REPORTLAB_AVAILABLE = True
except ImportError:
    REPORTLAB_AVAILABLE = False
    log.error("reportlab not installed. Run: pip install reportlab")


# ── Brand Colors ───────────────────────────────────────────────────────────────
COLOR_PRIMARY    = colors.HexColor("#1B3A6B")   # Dark navy
COLOR_ACCENT     = colors.HexColor("#0099CC")   # Blue
COLOR_SUCCESS    = colors.HexColor("#27AE60")   # Green
COLOR_WARNING    = colors.HexColor("#E67E22")   # Orange
COLOR_DANGER     = colors.HexColor("#E74C3C")   # Red
COLOR_LIGHT_BG   = colors.HexColor("#F4F6F9")   # Light grey
COLOR_WHITE      = colors.white
COLOR_TEXT       = colors.HexColor("#2C3E50")
COLOR_MUTED      = colors.HexColor("#7F8C8D")


def _health_color(score: float):
    if score >= 75: return COLOR_SUCCESS
    if score >= 45: return COLOR_WARNING
    return COLOR_DANGER


def _risk_color(risk_level: str):
    return {"LOW": COLOR_SUCCESS, "MEDIUM": COLOR_WARNING, "HIGH": COLOR_DANGER}.get(risk_level, COLOR_MUTED)


def _bar(value: float, max_val: float = 100, width: float = 200, height: float = 12):
    """Generate a simple progress bar as a Table."""
    fill_width = max(0, min(1, value / max_val))
    bar_color = _health_color(value)
    data = [[""]]
    style = TableStyle([
        ("BACKGROUND",  (0, 0), (-1, -1), COLOR_LIGHT_BG),
        ("BACKGROUND",  (0, 0), (0, 0),   bar_color),
        ("ROWBACKGROUNDS", (0, 0), (-1, -1), [COLOR_LIGHT_BG]),
    ])
    col_widths = [width * fill_width, width * (1 - fill_width)]
    if col_widths[1] < 1:
        col_widths = [width, 0.1]
        data = [[""]]
        t = Table(data, colWidths=[width], rowHeights=[height])
        t.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, -1), bar_color)]))
        return t
    t = Table([["", ""]], colWidths=col_widths, rowHeights=[height])
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (0, 0), bar_color),
        ("BACKGROUND", (1, 0), (1, 0), COLOR_LIGHT_BG),
        ("LEFTPADDING",  (0, 0), (-1, -1), 0),
        ("RIGHTPADDING", (0, 0), (-1, -1), 0),
        ("TOPPADDING",   (0, 0), (-1, -1), 0),
        ("BOTTOMPADDING",(0, 0), (-1, -1), 0),
    ]))
    return t


def generate_health_report(account: Account, qbr_brief: dict, output_path: str):
    """
    Generate a customer-facing Account Health Report PDF.

    Args:
        account:     Account dataclass with health/risk data
        qbr_brief:   QBR brief dict from qbr_generator
        output_path: Where to save the PDF
    """
    if not REPORTLAB_AVAILABLE:
        log.error("reportlab not available — cannot generate PDF")
        return

    doc = SimpleDocTemplate(
        output_path,
        pagesize=letter,
        leftMargin=0.65 * inch,
        rightMargin=0.65 * inch,
        topMargin=0.65 * inch,
        bottomMargin=0.65 * inch,
    )

    styles = getSampleStyleSheet()
    W = letter[0] - 1.3 * inch   # usable width

    # ── Custom Styles ──────────────────────────────────────────────────────────
    s_h1 = ParagraphStyle("H1", parent=styles["Normal"],
        fontSize=22, textColor=COLOR_WHITE, fontName="Helvetica-Bold",
        spaceAfter=4, leading=26)
    s_h2 = ParagraphStyle("H2", parent=styles["Normal"],
        fontSize=13, textColor=COLOR_PRIMARY, fontName="Helvetica-Bold",
        spaceBefore=14, spaceAfter=6, leading=16)
    s_h3 = ParagraphStyle("H3", parent=styles["Normal"],
        fontSize=10, textColor=COLOR_ACCENT, fontName="Helvetica-Bold",
        spaceBefore=6, spaceAfter=3)
    s_body = ParagraphStyle("Body", parent=styles["Normal"],
        fontSize=9.5, textColor=COLOR_TEXT, leading=14, spaceAfter=4)
    s_muted = ParagraphStyle("Muted", parent=styles["Normal"],
        fontSize=8.5, textColor=COLOR_MUTED, leading=12)
    s_bullet = ParagraphStyle("Bullet", parent=styles["Normal"],
        fontSize=9.5, textColor=COLOR_TEXT, leading=14,
        leftIndent=14, spaceAfter=3)
    s_label = ParagraphStyle("Label", parent=styles["Normal"],
        fontSize=8, textColor=COLOR_MUTED, fontName="Helvetica",
        spaceAfter=1)
    s_value = ParagraphStyle("Value", parent=styles["Normal"],
        fontSize=13, textColor=COLOR_PRIMARY, fontName="Helvetica-Bold",
        spaceAfter=2)
    s_center = ParagraphStyle("Center", parent=styles["Normal"],
        fontSize=9.5, textColor=COLOR_TEXT, alignment=TA_CENTER)

    story = []
    adoption_pct = round(account.seats_active / account.seats_purchased * 100) if account.seats_purchased else 0
    days_to_renewal = (account.renewal_date - date.today()).days

    # ══════════════════════════════════════════════════════════════════════════
    # HEADER BANNER
    # ══════════════════════════════════════════════════════════════════════════
    header_data = [[
        Paragraph(f"{account.company_name}", s_h1),
        Paragraph(f"Account Health Report<br/>"
                  f"<font size='10' color='#AACCEE'>"
                  f"Prepared by {account.csm_owner} &nbsp;|&nbsp; "
                  f"{datetime.now().strftime('%B %d, %Y')}</font>", s_h1),
    ]]
    header_table = Table(header_data, colWidths=[W * 0.45, W * 0.55], rowHeights=[60])
    header_table.setStyle(TableStyle([
        ("BACKGROUND",   (0, 0), (-1, -1), COLOR_PRIMARY),
        ("VALIGN",       (0, 0), (-1, -1), "MIDDLE"),
        ("LEFTPADDING",  (0, 0), (-1, -1), 14),
        ("RIGHTPADDING", (0, 0), (-1, -1), 14),
        ("TOPPADDING",   (0, 0), (-1, -1), 10),
        ("BOTTOMPADDING",(0, 0), (-1, -1), 10),
    ]))
    story.append(header_table)
    story.append(Spacer(1, 12))

    # ══════════════════════════════════════════════════════════════════════════
    # KPI SCORECARD ROW
    # ══════════════════════════════════════════════════════════════════════════
    def kpi_cell(label, value, sub="", color=COLOR_PRIMARY):
        return [
            Paragraph(label, s_label),
            Paragraph(f'<font color="{color.hexval() if hasattr(color,"hexval") else "#1B3A6B"}">{value}</font>', s_value),
            Paragraph(sub, s_muted),
        ]

    health_hex = _health_color(account.health_score).hexval() if hasattr(_health_color(account.health_score), "hexval") else "#27AE60"
    risk_hex   = _risk_color(account.risk_level).hexval() if hasattr(_risk_color(account.risk_level), "hexval") else "#27AE60"

    kpi_data = [[
        kpi_cell("HEALTH SCORE", f"{account.health_score:.0f}/100", "Overall platform health", _health_color(account.health_score)),
        kpi_cell("SEAT ADOPTION", f"{adoption_pct}%", f"{account.seats_active}/{account.seats_purchased} seats active", COLOR_ACCENT),
        kpi_cell("NPS SCORE", str(account.nps_score), "Net Promoter Score", _health_color(account.nps_score)),
        kpi_cell("RENEWAL", f"{days_to_renewal}d", str(account.renewal_date), COLOR_PRIMARY),
        kpi_cell("CONTRACT VALUE", f"${account.contract_value:,.0f}", account.tier, COLOR_PRIMARY),
    ]]
    kpi_table = Table(kpi_data, colWidths=[W / 5] * 5, rowHeights=[55])
    kpi_table.setStyle(TableStyle([
        ("BACKGROUND",    (0, 0), (-1, -1), COLOR_LIGHT_BG),
        ("VALIGN",        (0, 0), (-1, -1), "TOP"),
        ("LEFTPADDING",   (0, 0), (-1, -1), 10),
        ("RIGHTPADDING",  (0, 0), (-1, -1), 10),
        ("TOPPADDING",    (0, 0), (-1, -1), 8),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 8),
        ("LINEAFTER",     (0, 0), (3, 0),   0.5, COLOR_MUTED),
    ]))
    story.append(kpi_table)
    story.append(Spacer(1, 14))

    # ══════════════════════════════════════════════════════════════════════════
    # EXECUTIVE SUMMARY
    # ══════════════════════════════════════════════════════════════════════════
    story.append(Paragraph("Executive Summary", s_h2))
    story.append(HRFlowable(width=W, thickness=1, color=COLOR_ACCENT, spaceAfter=6))
    story.append(Paragraph(qbr_brief.get("executive_summary", ""), s_body))
    story.append(Spacer(1, 10))

    # ══════════════════════════════════════════════════════════════════════════
    # ADOPTION METRICS
    # ══════════════════════════════════════════════════════════════════════════
    story.append(Paragraph("Adoption Metrics", s_h2))
    story.append(HRFlowable(width=W, thickness=1, color=COLOR_ACCENT, spaceAfter=8))

    metrics = [
        ("Seat Adoption",        adoption_pct,               f"{account.seats_active} of {account.seats_purchased} seats active"),
        ("Platform Health Score",account.health_score,       "Composite engagement score"),
        ("Integrations Live",    account.integrations_live * 14.3, f"{account.integrations_live} integrations configured"),
        ("Support Resolution",
         round((account.support_tickets_resolved / max(1, account.support_tickets_open + account.support_tickets_resolved)) * 100),
         f"{account.support_tickets_resolved} resolved | {account.support_tickets_open} open"),
    ]

    for label, value, sublabel in metrics:
        row_data = [[
            Paragraph(label, s_h3),
            Paragraph(sublabel, s_muted),
        ]]
        row_t = Table(row_data, colWidths=[W * 0.4, W * 0.6])
        row_t.setStyle(TableStyle([
            ("VALIGN", (0, 0), (-1, -1), "BOTTOM"),
            ("LEFTPADDING",  (0, 0), (-1, -1), 0),
            ("RIGHTPADDING", (0, 0), (-1, -1), 0),
            ("BOTTOMPADDING",(0, 0), (-1, -1), 2),
            ("TOPPADDING",   (0, 0), (-1, -1), 0),
        ]))
        story.append(row_t)
        story.append(_bar(value, width=W))
        story.append(Paragraph(f"{value:.0f}%", s_muted))
        story.append(Spacer(1, 8))

    story.append(Spacer(1, 6))

    # ══════════════════════════════════════════════════════════════════════════
    # WINS & RISKS (two columns)
    # ══════════════════════════════════════════════════════════════════════════
    story.append(Paragraph("Quarter Highlights", s_h2))
    story.append(HRFlowable(width=W, thickness=1, color=COLOR_ACCENT, spaceAfter=8))

    wins_items  = [Paragraph(f"✓  {w}", s_bullet) for w in qbr_brief.get("wins", [])]
    risks_items = [Paragraph(f"!  {r}", s_bullet) for r in qbr_brief.get("risks", [])]

    wins_block  = [Paragraph("Wins & Achievements", s_h3)] + wins_items
    risks_block = [Paragraph("Areas to Address", s_h3)] + risks_items

    col_data = [[wins_block, risks_block]]
    col_t = Table(col_data, colWidths=[W * 0.5 - 6, W * 0.5 - 6])
    col_t.setStyle(TableStyle([
        ("VALIGN",        (0, 0), (-1, -1), "TOP"),
        ("LEFTPADDING",   (0, 0), (-1, -1), 8),
        ("RIGHTPADDING",  (0, 0), (-1, -1), 8),
        ("TOPPADDING",    (0, 0), (-1, -1), 8),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 8),
        ("BACKGROUND",    (0, 0), (0, 0), colors.HexColor("#EBF9F0")),
        ("BACKGROUND",    (1, 0), (1, 0), colors.HexColor("#FEF3EC")),
    ]))
    story.append(col_t)
    story.append(Spacer(1, 14))

    # ══════════════════════════════════════════════════════════════════════════
    # RECOMMENDED NEXT STEPS
    # ══════════════════════════════════════════════════════════════════════════
    story.append(KeepTogether([
        Paragraph("Recommended Next Steps", s_h2),
        HRFlowable(width=W, thickness=1, color=COLOR_ACCENT, spaceAfter=8),
    ] + [
        Paragraph(f"{i+1}.  {step}", s_bullet)
        for i, step in enumerate(qbr_brief.get("next_steps", []))
    ]))

    story.append(Spacer(1, 14))

    # ══════════════════════════════════════════════════════════════════════════
    # EXPANSION OPPORTUNITIES
    # ══════════════════════════════════════════════════════════════════════════
    story.append(KeepTogether([
        Paragraph("Growth Opportunities", s_h2),
        HRFlowable(width=W, thickness=1, color=COLOR_ACCENT, spaceAfter=8),
    ] + [
        Paragraph(f"→  {opp}", s_bullet)
        for opp in qbr_brief.get("expansion_opportunities", [])
    ]))

    story.append(Spacer(1, 20))

    # ══════════════════════════════════════════════════════════════════════════
    # FOOTER
    # ══════════════════════════════════════════════════════════════════════════
    footer_data = [[
        Paragraph(f"Prepared by {account.csm_owner}  |  {datetime.now().strftime('%B %d, %Y')}  |  Confidential", s_muted),
        Paragraph("Generated by csm-account-intelligence", s_muted),
    ]]
    footer_t = Table(footer_data, colWidths=[W * 0.6, W * 0.4])
    footer_t.setStyle(TableStyle([
        ("BACKGROUND",   (0, 0), (-1, -1), COLOR_LIGHT_BG),
        ("LEFTPADDING",  (0, 0), (-1, -1), 10),
        ("RIGHTPADDING", (0, 0), (-1, -1), 10),
        ("TOPPADDING",   (0, 0), (-1, -1), 8),
        ("BOTTOMPADDING",(0, 0), (-1, -1), 8),
        ("ALIGN",        (1, 0), (1, 0), "RIGHT"),
    ]))
    story.append(footer_t)

    doc.build(story)
    log.info(f"Health report saved: {output_path}")
    print(f"  ✓ Report generated: {output_path}")
