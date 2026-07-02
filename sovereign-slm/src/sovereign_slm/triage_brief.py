"""Human-readable triage brief — presenter / officer view over structured JSON."""

from __future__ import annotations

import html
from typing import Iterable

from sovereign_slm.decision_support import ConfidenceClass, classify_confidence
from sovereign_slm.nz_law import IPP_LABELS
from sovereign_slm.schemas import Decision, RiskLevel, TriageOutput

DECISION_LABELS: dict[Decision, str] = {
    Decision.ASK: "Ask clarifying question",
    Decision.PROCEED: "Proceed with controls",
    Decision.ESCALATE: "Escalate to privacy owner",
    Decision.REJECT: "Reject or redesign",
}

DECISION_STYLES: dict[Decision, tuple[str, str, str]] = {
    Decision.ASK: ("#e65100", "#fff3e0", "#ff9800"),
    Decision.PROCEED: ("#2e7d32", "#e8f5e9", "#66bb6a"),
    Decision.ESCALATE: ("#6a1b9a", "#f3e5f5", "#ab47bc"),
    Decision.REJECT: ("#c62828", "#ffebee", "#ef5350"),
}

RISK_STYLES: dict[RiskLevel, tuple[str, str]] = {
    RiskLevel.LOW: ("#2e7d32", "#e8f5e9"),
    RiskLevel.MEDIUM: ("#ef6c00", "#fff3e0"),
    RiskLevel.HIGH: ("#c62828", "#ffebee"),
}


def humanize_slug(value: str) -> str:
  """Turn enum slug into readable phrase."""
  cleaned = value.replace("_", " ").strip()
  if cleaned.startswith("ipp"):
      return cleaned.upper().replace("IPP ", "IPP ").replace("IPP", "IPP ", 1).strip()
  return cleaned[0].upper() + cleaned[1:] if cleaned else cleaned


def _ipp_chip(ipp: str) -> str:
    label = IPP_LABELS.get(ipp, "")
    title = html.escape(ipp)
    subtitle = html.escape(label) if label else ""
    if subtitle:
        return (
            f'<span class="ipp-chip" title="{subtitle}">'
            f'<span class="ipp-chip-code">{title}</span>'
            f"</span>"
        )
    return f'<span class="ipp-chip"><span class="ipp-chip-code">{title}</span></span>'


def _bullet_section(title: str, items: Iterable[str]) -> str:
    rows = list(items)
    if not rows:
        return ""
    lis = "".join(f"<li>{html.escape(item)}</li>" for item in rows)
    return (
        f'<div class="brief-section">'
        f'<div class="brief-section-title">{html.escape(title)}</div>'
        f'<ul class="brief-list">{lis}</ul>'
        f"</div>"
    )


def triage_brief_html(output: TriageOutput) -> str:
    """Render officer-facing triage card (HTML fragment)."""
    conf_class = classify_confidence(output.confidence)
    decision_fg, decision_bg, decision_border = DECISION_STYLES[output.decision]
    risk_fg, risk_bg = RISK_STYLES[output.risk_level]
    decision_label = DECISION_LABELS[output.decision]
    primary_label = IPP_LABELS.get(output.primary_ipp, "")

    ipp_chips = "".join(_ipp_chip(ipp) for ipp in output.relevant_ipps) or "—"
    pathway = humanize_slug(output.legislative_pathway.value)
    lawful = humanize_slug(output.lawful_basis.value)
    code = (
        output.applicable_code.value
        if hasattr(output.applicable_code, "value")
        else str(output.applicable_code)
    )

    overseas = "Yes — assess IPP 12" if output.overseas_disclosure else "No"
    gateway_block = ""
    if output.overseas_disclosure or output.ipp12_gateway.value != "not_applicable":
        gateway_block = (
            f'<div class="brief-kv">'
            f'<span class="brief-k">IPP 12 gateway</span>'
            f'<span class="brief-v">{html.escape(humanize_slug(output.ipp12_gateway.value))}</span>'
            f"</div>"
        )

    conf_pct = f"{output.confidence:.0%}"
    conf_colour = {"high": "#2e7d32", "medium": "#ef6c00", "low": "#c62828"}[conf_class.value]
    conf_width = max(8, int(output.confidence * 100))

    questions = _bullet_section("Clarifying questions", output.clarifying_questions)
    missing = _bullet_section("Missing information", output.missing_information)

    return f"""
<style>
  .brief-shell {{
    border: 1px solid #cfd8dc;
    border-radius: 10px;
    overflow: hidden;
    background: #fff;
  }}
  .brief-header {{
    display: flex;
    flex-wrap: wrap;
    gap: 10px;
    align-items: center;
    justify-content: space-between;
    padding: 14px 16px;
    background: #fafafa;
    border-bottom: 1px solid #eceff1;
  }}
  .brief-decision {{
    font-size: 15px;
    font-weight: 800;
    padding: 8px 12px;
    border-radius: 8px;
    border: 2px solid {decision_border};
    color: {decision_fg};
    background: {decision_bg};
  }}
  .brief-badges {{
    display: flex;
    flex-wrap: wrap;
    gap: 8px;
    align-items: center;
  }}
  .brief-badge {{
    font-size: 11px;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: 0.5px;
    padding: 5px 10px;
    border-radius: 999px;
  }}
  .brief-risk {{
    color: {risk_fg};
    background: {risk_bg};
  }}
  .brief-confidence {{
    color: {conf_colour};
    background: #f5f5f5;
  }}
  .brief-body {{
    padding: 14px 16px 16px;
    display: grid;
    gap: 14px;
  }}
  .brief-grid {{
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(180px, 1fr));
    gap: 10px;
  }}
  .brief-kv {{
    background: #f8f9fa;
    border-radius: 8px;
    padding: 10px 12px;
    min-width: 0;
  }}
  .brief-k {{
    display: block;
    font-size: 10px;
    font-weight: 800;
    text-transform: uppercase;
    letter-spacing: 0.6px;
    color: #78909c;
    margin-bottom: 4px;
  }}
  .brief-v {{
    display: block;
    font-size: 13px;
    font-weight: 600;
    color: #263238;
    line-height: 1.35;
    word-break: break-word;
  }}
  .brief-primary {{
    border-left: 4px solid #1565c0;
    padding: 10px 12px;
    background: #e3f2fd;
    border-radius: 0 8px 8px 0;
  }}
  .brief-primary-title {{
    font-size: 11px;
    font-weight: 800;
    text-transform: uppercase;
    color: #1565c0;
    letter-spacing: 0.6px;
  }}
  .brief-primary-ipp {{
    font-size: 18px;
    font-weight: 800;
    color: #0d47a1;
    margin-top: 4px;
  }}
  .brief-primary-sub {{
    font-size: 12px;
    color: #37474f;
    margin-top: 4px;
  }}
  .brief-chips {{
    display: flex;
    flex-wrap: wrap;
    gap: 6px;
  }}
  .ipp-chip {{
    display: inline-flex;
    align-items: center;
    background: #eceff1;
    border-radius: 999px;
    padding: 4px 10px;
    font-size: 11px;
    font-weight: 700;
    color: #37474f;
  }}
  .brief-narrative {{
    display: grid;
    gap: 10px;
  }}
  .brief-block {{
    background: #fafafa;
    border: 1px solid #eceff1;
    border-radius: 8px;
    padding: 10px 12px;
  }}
  .brief-block-title {{
    font-size: 10px;
    font-weight: 800;
    text-transform: uppercase;
    letter-spacing: 0.6px;
    color: #607d8b;
    margin-bottom: 6px;
  }}
  .brief-block-body {{
    font-size: 13px;
    line-height: 1.45;
    color: #212121;
  }}
  .brief-section-title {{
    font-size: 11px;
    font-weight: 800;
    text-transform: uppercase;
    letter-spacing: 0.6px;
    color: #6a1b9a;
    margin-bottom: 6px;
  }}
  .brief-list {{
    margin: 0;
    padding-left: 18px;
    font-size: 13px;
    line-height: 1.45;
    color: #212121;
  }}
  .brief-meter {{
    height: 6px;
    background: #eceff1;
    border-radius: 999px;
    overflow: hidden;
    margin-top: 8px;
  }}
  .brief-meter-fill {{
    height: 100%;
    width: {conf_width}%;
    background: {conf_colour};
    border-radius: 999px;
  }}
</style>
<div class="brief-shell">
  <div class="brief-header">
    <div class="brief-decision">{html.escape(decision_label)}</div>
    <div class="brief-badges">
      <span class="brief-badge brief-risk">Risk · {html.escape(output.risk_level.value)}</span>
      <span class="brief-badge brief-confidence">Confidence · {conf_pct} ({conf_class.value})</span>
    </div>
  </div>
  <div class="brief-body">
    <div class="brief-primary">
      <div class="brief-primary-title">Primary IPP</div>
      <div class="brief-primary-ipp">{html.escape(output.primary_ipp)}</div>
      <div class="brief-primary-sub">{html.escape(primary_label)}</div>
    </div>
    <div class="brief-section">
      <div class="brief-section-title">Relevant IPPs</div>
      <div class="brief-chips">{ipp_chips}</div>
    </div>
    <div class="brief-grid">
      <div class="brief-kv"><span class="brief-k">Legislative pathway</span><span class="brief-v">{html.escape(pathway)}</span></div>
      <div class="brief-kv"><span class="brief-k">Lawful basis</span><span class="brief-v">{html.escape(lawful)}</span></div>
      <div class="brief-kv"><span class="brief-k">Applicable code</span><span class="brief-v">{html.escape(code)}</span></div>
      <div class="brief-kv"><span class="brief-k">Overseas disclosure</span><span class="brief-v">{html.escape(overseas)}</span></div>
      {gateway_block}
    </div>
    <div class="brief-narrative">
      <div class="brief-block">
        <div class="brief-block-title">Reasoning</div>
        <div class="brief-block-body">{html.escape(output.reasoning_summary)}</div>
      </div>
      <div class="brief-block">
        <div class="brief-block-title">Recommended next step</div>
        <div class="brief-block-body">{html.escape(output.recommended_next_step)}</div>
      </div>
    </div>
    {questions}
    {missing}
    <div class="brief-meter" aria-hidden="true"><div class="brief-meter-fill"></div></div>
  </div>
</div>"""


def format_triage_brief_text(output: TriageOutput) -> str:
    """Plain-text triage brief for CLI."""
    conf_class = classify_confidence(output.confidence)
    lines = [
        "─" * 60,
        f"DECISION: {DECISION_LABELS[output.decision]}",
        f"Risk: {output.risk_level.value} · Confidence: {output.confidence:.0%} ({conf_class.value})",
        "",
        f"Primary IPP: {output.primary_ipp} — {IPP_LABELS.get(output.primary_ipp, '')}",
        f"Relevant IPPs: {', '.join(output.relevant_ipps) or '—'}",
        "",
        f"Pathway: {humanize_slug(output.legislative_pathway.value)}",
        f"Lawful basis: {humanize_slug(output.lawful_basis.value)}",
        f"Code: {output.applicable_code.value if hasattr(output.applicable_code, 'value') else output.applicable_code}",
        f"Overseas disclosure: {'yes' if output.overseas_disclosure else 'no'}",
    ]
    if output.overseas_disclosure or output.ipp12_gateway.value != "not_applicable":
        lines.append(f"IPP 12 gateway: {humanize_slug(output.ipp12_gateway.value)}")
    lines.extend(
        [
            "",
            "Reasoning:",
            f"  {output.reasoning_summary}",
            "",
            "Next step:",
            f"  {output.recommended_next_step}",
        ]
    )
    if output.clarifying_questions:
        lines.append("")
        lines.append("Clarifying questions:")
        lines.extend(f"  • {q}" for q in output.clarifying_questions)
    if output.missing_information:
        lines.append("")
        lines.append("Missing information:")
        lines.extend(f"  • {m}" for m in output.missing_information)
    lines.append("─" * 60)
    return "\n".join(lines)
