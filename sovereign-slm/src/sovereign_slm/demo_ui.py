"""SunPork-style demo UI helpers for Streamlit presenter mode."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import yaml

from sovereign_slm.decision_support import JOURNEY_STEPS, RECOMMENDATION_POSTURE, posture_banner


def load_demo_scenarios(repo_root: Path | None = None) -> list[dict[str, Any]]:
    root = repo_root or Path(__file__).resolve().parents[2]
    path = root / "configs" / "demo_scenarios.yaml"
    data = yaml.safe_load(path.read_text(encoding="utf-8"))
    return list(data.get("scenarios", []))


def purpose_strip_html(purpose: dict[str, str]) -> str:
    cols = [
        ("DECISION", purpose.get("decision", ""), "#1565c0", "#e3f2fd"),
        ("WITHOUT ML", purpose.get("without_ml", ""), "#c62828", "#ffebee"),
        ("WITH ML", purpose.get("with_ml", ""), "#2e7d32", "#e8f5e9"),
    ]
    col_html = "".join(
        f"""
        <div style="flex:1;min-width:0;background:{bg};border-top:3px solid {colour};
            border-radius:4px;padding:10px 14px;">
            <div style="font-weight:800;font-size:11px;letter-spacing:0.8px;color:{colour};
                text-transform:uppercase;">{label}</div>
            <div style="font-size:14px;line-height:1.4;color:#212121;font-weight:600;margin-top:6px;">
                {text}</div>
        </div>"""
        for label, text, colour, bg in cols
    )
    return f'<div style="display:flex;gap:8px;margin:0 0 12px 0;">{col_html}</div>'


def journey_steps_html() -> str:
    items = "".join(
        f'<li style="margin:6px 0;"><b>Step {i}.</b> {step}</li>'
        for i, step in enumerate(JOURNEY_STEPS, start=1)
    )
    return f"""
    <div style="background:#f5f5f5;border-left:4px solid #1565c0;padding:12px 16px;border-radius:4px;">
        <div style="font-weight:700;margin-bottom:8px;">Privacy officer journey (from SunPork SP00 pattern)</div>
        <ol style="margin:0;padding-left:20px;font-size:14px;">{items}</ol>
    </div>"""


def narrative_triad_html(narrative: dict[str, str]) -> str:
    blocks = [
        ("Situation", narrative.get("situation", ""), "#e3f2fd"),
        ("Impact", narrative.get("impact", ""), "#fff3e0"),
        ("Recommendation", narrative.get("recommendation", ""), "#e8f5e9"),
    ]
    inner = "".join(
        f"""
        <div style="flex:1;background:{bg};padding:10px 12px;border-radius:4px;min-width:180px;">
            <div style="font-size:11px;font-weight:800;text-transform:uppercase;color:#555;">{title}</div>
            <div style="font-size:13px;margin-top:6px;line-height:1.4;">{body}</div>
        </div>"""
        for title, body, bg in blocks
    )
    return f'<div style="display:flex;flex-wrap:wrap;gap:8px;margin:12px 0;">{inner}</div>'


def posture_html() -> str:
    return f"""
    <div style="background:#1565c0;color:white;padding:8px 14px;border-radius:4px;
        font-size:14px;font-weight:600;margin-bottom:12px;">
        {posture_banner()}
    </div>"""


def wrap_demo_html(fragment: str, *, scrollable: bool = False) -> str:
    """Wrap HTML fragment for Streamlit iframe rendering."""
    body_overflow = "hidden" if scrollable else "visible"
    return f"""<!DOCTYPE html>
<html>
<head>
<meta charset="utf-8"/>
<style>
  html, body {{
    margin: 0;
    padding: 0;
    background: transparent;
    font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
    height: 100%;
    overflow: {body_overflow};
  }}
</style>
</head>
<body>
{fragment}
</body>
</html>"""


def render_demo_html(
    fragment: str,
    *,
    min_height: int = 80,
    height: int | None = None,
    scrolling: bool = False,
) -> None:
    """Render custom HTML reliably (avoids Streamlit markdown sanitisation quirks)."""
    import streamlit.components.v1 as components
    import streamlit as st

    frame_height = height if height is not None else min_height
    html = wrap_demo_html(fragment, scrollable=scrolling)

    # Scrollable panels: fixed-height iframe + inner overflow (components.html scroll flag)
    if scrolling:
        components.html(html, height=frame_height, scrolling=True)
        return

    if hasattr(st, "iframe"):
        try:
            st.iframe(html, width="stretch", height=frame_height)
            return
        except (TypeError, ValueError):
            pass

    components.html(html, height=frame_height, scrolling=False)
