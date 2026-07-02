"""Demo HTML visualisation — no MLX imports."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

from sovereign_slm.schemas import TriageOutput


@dataclass
class PipelineStep:
    step_id: str
    title: str
    subtitle: str
    lane: str  # train | run | human | loop


PIPELINE_STEPS: list[PipelineStep] = [
    PipelineStep("catalog", "Scenario catalog", "34 NZ privacy templates · IPP/pathway coverage", "train"),
    PipelineStep("sft", "LoRA fine-tune", "Qwen3-1.7B-4bit · MLX · ~600 iters", "train"),
    PipelineStep("eval", "Rubric eval", "Held-out test · promote gate ≥ 0.90", "train"),
    PipelineStep("scenario", "Scenario in", "Plain-language use / disclosure proposal", "run"),
    PipelineStep("hints", "IPP hints", "Keyword → likely IPPs (IPP 12, 10, …)", "run"),
    PipelineStep("rag", "Legal RAG", "Privacy Act s 11/22 + OPC pages", "run"),
    PipelineStep("prompt", "Prompt assemble", "System + statute excerpts + JSON schema", "run"),
    PipelineStep("infer", "MLX inference", "Base model + active LoRA adapter", "run"),
    PipelineStep("parse", "Parse & guard", "JSON triage · confidence fallback", "run"),
    PipelineStep("officer", "Officer blend", "Confirm · reject · correct + reason", "human"),
    PipelineStep("flywheel", "Flywheel", "Ingest → train-cycle → promote", "loop"),
]


@dataclass
class TraceStep:
    step_id: str
    title: str
    detail: str
    payload: dict[str, Any] = field(default_factory=dict)


@dataclass
class TriageTrace:
    result_raw: str
    parsed: TriageOutput | None
    citations: list[str]
    legal_context_preview: str
    ipp_hints: list[str]
    steps: list[TraceStep]
    adjusted: TriageOutput | None = None
    schema_repaired: bool = False


def engine_architecture_html(active_step: str | None = None) -> str:
    """Static 'under the hood' diagram — train stack + runtime stack."""

    def box(step: PipelineStep, *, highlight: bool = False) -> str:
        border = "#ff9800" if highlight else "#90a4ae"
        bg = "#fff8e1" if highlight else "#fafafa"
        glow = "box-shadow:0 0 0 2px #ff9800;" if highlight else ""
        return (
            f'<div id="step-{step.step_id}" class="engine-box" style="background:{bg};'
            f'border:2px solid {border};border-radius:8px;padding:10px 12px;{glow}">'
            f'<div class="engine-lane" style="color:#546e7a;">{step.lane}</div>'
            f'<div class="engine-title">{step.title}</div>'
            f'<div class="engine-sub">{step.subtitle}</div>'
            f"</div>"
        )

    def arrow(colour: str, glyph: str = "→") -> str:
        return f'<span class="engine-arrow" style="color:{colour};">{glyph}</span>'

    def row(steps: list[PipelineStep], label: str, colour: str) -> str:
        parts: list[str] = []
        for index, step in enumerate(steps):
            if index:
                parts.append(arrow(colour))
            parts.append(box(step, highlight=(step.step_id == active_step)))
        cells = "".join(parts)
        return (
            f'<div class="engine-section">'
            f'<div class="engine-label" style="color:{colour};">{label}</div>'
            f'<div class="engine-row">{cells}</div>'
            f"</div>"
        )

    train = [s for s in PIPELINE_STEPS if s.lane == "train"]
    run = [s for s in PIPELINE_STEPS if s.lane == "run"]
    human = [s for s in PIPELINE_STEPS if s.lane == "human"]
    loop = [s for s in PIPELINE_STEPS if s.lane == "loop"]

    human_loop = (
        f'<div class="engine-row engine-row--compact">'
        f"{box(human[0], highlight=(human[0].step_id == active_step))}"
        f'{arrow("#6a1b9a", "⇄")}'
        f"{box(loop[0], highlight=(loop[0].step_id == active_step))}"
        f"</div>"
    )

    styles = """
    <style>
      .engine-shell {
        background: linear-gradient(180deg,#eceff1 0%,#fafafa 100%);
        border: 1px solid #cfd8dc;
        border-radius: 10px;
        padding: 16px 18px;
      }
      .engine-header {
        display: flex;
        justify-content: space-between;
        align-items: center;
        gap: 12px;
        margin-bottom: 12px;
        flex-wrap: wrap;
      }
      .engine-heading {
        font-size: 16px;
        font-weight: 800;
        color: #263238;
      }
      .engine-tagline {
        font-size: 11px;
        color: #607d8b;
      }
      .engine-section { margin-bottom: 14px; }
      .engine-label {
        font-size: 11px;
        font-weight: 800;
        text-transform: uppercase;
        letter-spacing: 0.8px;
        margin-bottom: 6px;
      }
      .engine-row {
        display: flex;
        flex-wrap: nowrap;
        align-items: stretch;
        gap: 6px;
        overflow-x: auto;
        padding-bottom: 4px;
        -webkit-overflow-scrolling: touch;
      }
      .engine-row--compact { flex-wrap: wrap; overflow-x: visible; }
      .engine-box {
        flex: 0 0 148px;
        min-width: 148px;
      }
      .engine-lane {
        font-size: 10px;
        font-weight: 800;
        text-transform: uppercase;
        letter-spacing: 0.6px;
      }
      .engine-title {
        font-size: 13px;
        font-weight: 700;
        color: #212121;
        margin-top: 4px;
      }
      .engine-sub {
        font-size: 11px;
        color: #616161;
        margin-top: 4px;
        line-height: 1.3;
      }
      .engine-arrow {
        display: flex;
        align-items: center;
        font-size: 20px;
        padding: 0 2px;
        flex-shrink: 0;
      }
    </style>
    """

    return (
        f"{styles}"
        f'<div class="engine-shell">'
        f'<div class="engine-header">'
        f'<div class="engine-heading">Under the hood — inference engine</div>'
        f'<div class="engine-tagline">Train offline · Run live · Human closes the loop</div>'
        f"</div>"
        f'{row(train, "Build time (garage)", "#1565c0")}'
        f'{row(run, "Run time (road)", "#2e7d32")}'
        f'<div class="engine-label" style="color:#6a1b9a;">Human + flywheel</div>'
        f"{human_loop}"
        f"</div>"
    )


def live_pipeline_html(completed: list[str], active: str | None = None) -> str:
    """Compact runtime-only strip that lights up during a live run."""
    run_steps = [s for s in PIPELINE_STEPS if s.lane == "run" or s.step_id == "parse"]

    def pill(step: PipelineStep) -> str:
        if step.step_id == active:
            bg, colour, border = "#fff3e0", "#e65100", "2px solid #ff9800"
        elif step.step_id in completed:
            bg, colour, border = "#e8f5e9", "#2e7d32", "2px solid #66bb6a"
        else:
            bg, colour, border = "#eceff1", "#90a4ae", "1px solid #cfd8dc"
        return (
            f'<div class="live-pill" style="background:{bg};border:{border};">'
            f'<div class="live-pill-title" style="color:{colour};">{step.title}</div>'
            f"</div>"
        )

    parts: list[str] = []
    for index, step in enumerate(run_steps):
        if index:
            parts.append('<span class="live-sep">›</span>')
        parts.append(pill(step))
    pills = "".join(parts)
    return (
        f'<style>'
        f".live-shell {{ margin: 12px 0; padding: 10px 12px; background: #263238; border-radius: 8px; }}"
        f".live-label {{ font-size: 10px; font-weight: 700; color: #90a4ae; letter-spacing: 0.8px; "
        f"text-transform: uppercase; margin-bottom: 8px; }}"
        f".live-row {{ display: flex; flex-wrap: nowrap; align-items: center; gap: 4px; overflow-x: auto; }}"
        f".live-pill {{ flex: 0 0 auto; min-width: 90px; text-align: center; border-radius: 20px; "
        f"padding: 8px 10px; }}"
        f".live-pill-title {{ font-size: 10px; font-weight: 800; }}"
        f".live-sep {{ color: #90a4ae; font-size: 16px; padding: 0 4px; flex-shrink: 0; }}"
        f"</style>"
        f'<div class="live-shell">'
        f'<div class="live-label">Live pipeline</div>'
        f'<div class="live-row">{pills}</div>'
        f"</div>"
    )


def trace_viewport_height(*, height: int = 220) -> int:
    """Fixed viewport height for the scrollable run-trace panel."""
    return height


TRACE_VIEWPORT_PX = 220


def trace_timeline_height(trace: TriageTrace, *, min_height: int = 140, max_height: int = 720) -> int:
    """Estimate iframe height from trace steps (components.html does not auto-grow)."""
    header = 52
    per_step = 36
    detail_extra = 0
    for step in trace.steps:
        # ~70 chars per line at 12px in a typical split-view column
        detail_extra += max(0, (len(step.detail) // 70)) * 16
        if step.payload.get("citations"):
            detail_extra += min(len(step.payload["citations"]), 6) * 14
    estimated = header + len(trace.steps) * per_step + detail_extra + 16
    return max(min_height, min(max_height, estimated))


def trace_timeline_html(trace: TriageTrace, *, viewport_height: int = TRACE_VIEWPORT_PX) -> str:
    rows = ""
    for step in trace.steps:
        citations = step.payload.get("citations") or []
        cite_html = ""
        if citations:
            cite_items = "".join(
                f'<li style="margin:2px 0;word-break:break-word;">{cite}</li>' for cite in citations[:8]
            )
            extra = f'<li style="margin:2px 0;color:#757575;">… +{len(citations) - 8} more</li>' if len(citations) > 8 else ""
            cite_html = f'<ul style="margin:2px 0 0 14px;padding:0;font-size:9px;color:#616161;">{cite_items}{extra}</ul>'

        preview = step.payload.get("preview")
        preview_html = ""
        if preview:
            preview_html = (
                f'<div style="font-size:9px;color:#455a64;margin-top:2px;'
                f'white-space:pre-wrap;word-break:break-word;">{preview}</div>'
            )

        rows += f"""
        <div class="trace-row">
            <div class="trace-dot"></div>
            <div class="trace-body">
                <div class="trace-title">{step.title}</div>
                <div class="trace-detail">{step.detail}</div>
                {preview_html}
                {cite_html}
            </div>
        </div>"""

    step_count = len(trace.steps)
    return f"""
    <style>
      .trace-frame {{
        background: #fafafa;
        border: 1px solid #e0e0e0;
        border-radius: 8px;
        box-sizing: border-box;
        height: {viewport_height}px;
        display: flex;
        flex-direction: column;
        overflow: hidden;
      }}
      .trace-heading {{
        font-size: 11px;
        font-weight: 800;
        color: #37474f;
        padding: 8px 12px 6px;
        border-bottom: 1px solid #e0e0e0;
        background: #fafafa;
        flex-shrink: 0;
      }}
      .trace-scroll {{
        flex: 1;
        min-height: 0;
        overflow-y: auto;
        overflow-x: hidden;
        padding: 4px 12px 8px;
        -webkit-overflow-scrolling: touch;
      }}
      .trace-row {{
        display: flex;
        gap: 8px;
        margin: 5px 0;
        align-items: flex-start;
      }}
      .trace-dot {{
        width: 6px;
        height: 6px;
        border-radius: 50%;
        background: #43a047;
        margin-top: 5px;
        flex-shrink: 0;
      }}
      .trace-body {{
        flex: 1;
        min-width: 0;
      }}
      .trace-title {{
        font-weight: 700;
        font-size: 11px;
        line-height: 1.3;
      }}
      .trace-detail {{
        font-size: 10px;
        color: #616161;
        line-height: 1.35;
        white-space: pre-wrap;
        word-break: break-word;
        overflow-wrap: anywhere;
      }}
    </style>
    <div class="trace-frame">
        <div class="trace-heading">RUN TRACE · {step_count} steps — scroll for detail</div>
        <div class="trace-scroll">
        {rows}
        </div>
    </div>"""
