#!/usr/bin/env python3
"""Streamlit demo — engine (how it works) + road (live triage).

Usage:
    pip install -e ".[demo]"
    streamlit run scripts/demo_app.py
"""

from __future__ import annotations

import sys
import time
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
_SRC = REPO / "src"


def _bootstrap_src() -> None:
    """Prefer repo src/ and drop stale sovereign_slm modules Streamlit keeps across reruns."""
    src = str(_SRC)
    if _SRC.is_dir() and src not in sys.path:
        sys.path.insert(0, src)
    stale = [
        name
        for name in sys.modules
        if name == "sovereign_slm" or name.startswith("sovereign_slm.")
    ]
    for name in stale:
        del sys.modules[name]


_bootstrap_src()

import streamlit as st

from sovereign_slm.demo_ui import (
    journey_steps_html,
    load_demo_scenarios,
    narrative_triad_html,
    posture_html,
    purpose_strip_html,
    render_demo_html,
)
from sovereign_slm.demo_viz import (
    engine_architecture_html,
    live_pipeline_html,
    trace_timeline_html,
)
from sovereign_slm.demo_review import render_officer_review
from sovereign_slm.triage_brief import triage_brief_html

RUNTIME_STEP_ORDER = ["scenario", "hints", "rag", "prompt", "infer", "parse"]
TRACE_PANEL_HEIGHT = 220  # scrollable run-trace viewport (px)


def _wrap_iframe_html(fragment: str) -> str:
    return (
        "<!DOCTYPE html><html><head><meta charset='utf-8'/>"
        "<style>html,body{margin:0;padding:0;background:transparent;"
        "font-family:-apple-system,BlinkMacSystemFont,'Segoe UI',Roboto,sans-serif;}"
        "</style></head><body>"
        f"{fragment}</body></html>"
    )


def _trace_panel_html(trace) -> str:
    """Build trace HTML with fixed viewport — no optional kwargs on trace_timeline_html."""
    fragment = trace_timeline_html(trace)
    h = TRACE_PANEL_HEIGHT
    if f"height: {h}px" not in fragment:
        if "height: 100%" in fragment:
            fragment = fragment.replace("height: 100%", f"height: {h}px", 1)
        elif ".trace-frame" in fragment:
            fragment = fragment.replace(
                "</style>",
                f"  .trace-frame {{ height: {h}px !important; max-height: {h}px; "
                f"overflow: hidden; display: flex; flex-direction: column; }}\n"
                f"  .trace-scroll {{ flex: 1; min-height: 0; overflow-y: auto; }}\n    </style>",
                1,
            )
        else:
            fragment = (
                f'<div style="height:{h}px;overflow-y:auto;border:1px solid #e0e0e0;'
                f'border-radius:8px;background:#fafafa;padding:8px 12px;">'
                f"{fragment}</div>"
            )
    return fragment


@st.cache_resource(show_spinner="Loading Qwen3 + LoRA adapter (first run may take a minute)…")
def _load_model_cached():
    from sovereign_slm.inference import load_model
    from sovereign_slm.registry import active_adapter_path, ensure_bootstrap_active

    ensure_bootstrap_active(REPO)
    adapter = active_adapter_path(REPO)
    return load_model("mlx-community/Qwen3-1.7B-4bit", adapter)


def _run_triage(scenario_text: str, use_rag: bool):
    from sovereign_slm.demo_pipeline import run_instrumented_triage

    model, tokenizer = _load_model_cached()
    return run_instrumented_triage(
        model,
        tokenizer,
        scenario_text,
        repo_root=REPO,
        use_rag=use_rag,
    )


def _render_engine(active: str | None = None) -> None:
    render_demo_html(engine_architecture_html(active_step=active), min_height=420)


def _render_trace(trace) -> None:
    import streamlit.components.v1 as components

    components.html(
        _wrap_iframe_html(_trace_panel_html(trace)),
        height=TRACE_PANEL_HEIGHT,
        scrolling=False,
    )


def _resolve_output(trace):
    output = trace.adjusted or trace.parsed
    if output is not None:
        return output, getattr(trace, "schema_repaired", False)
    return None, False


def _show_triage_result(trace, output, *, schema_repaired: bool = False) -> None:
    if schema_repaired or getattr(trace, "schema_repaired", False):
        st.caption(
            "Some model fields were mapped automatically to the triage schema "
            "(e.g. shorthand enums or missing defaults)."
        )
    render_demo_html(triage_brief_html(output), min_height=520)
    col_a, col_b = st.columns(2)
    with col_a:
        st.markdown("**IPP hints**")
        st.write(", ".join(trace.ipp_hints) or "—")
    with col_b:
        if trace.citations:
            st.markdown("**Legal sources**")
            for cite in trace.citations:
                st.write(f"· {cite}")
    if trace.legal_context_preview:
        with st.expander("Retrieved statute excerpt (truncated)"):
            st.text(trace.legal_context_preview)
    with st.expander("Structured JSON (integrations / flywheel)"):
        st.json(output.model_dump())


def _present_triage_run(scenario_text: str, trace, *, review_key: str) -> None:
    output, schema_repaired = _resolve_output(trace)
    if output is not None:
        _show_triage_result(trace, output, schema_repaired=schema_repaired)
    else:
        st.warning("Could not parse structured JSON — see raw model output below.")
    with st.expander("Raw model output"):
        st.code(trace.result_raw)
    render_officer_review(
        REPO,
        scenario=scenario_text,
        model_output_raw=trace.result_raw,
        model_output=output,
        key_prefix=review_key,
    )


def _animate_and_run(scenario_text: str, use_rag: bool) -> None:
    trace_slot = st.empty()
    pipeline_slot = st.empty()
    completed: list[str] = []

    for step_id in RUNTIME_STEP_ORDER:
        with pipeline_slot.container():
            render_demo_html(
                live_pipeline_html(completed, active=step_id),
                min_height=88,
            )
        completed.append(step_id)
        time.sleep(0.35)

    trace = _run_triage(scenario_text, use_rag)

    with pipeline_slot.container():
        render_demo_html(live_pipeline_html(RUNTIME_STEP_ORDER, active=None), min_height=88)
    with trace_slot.container():
        _render_trace(trace)

    if trace.citations:
        st.caption("Legal sources: " + " · ".join(trace.citations))

    _present_triage_run(scenario_text, trace, review_key="animated")


def main() -> None:
    st.set_page_config(
        page_title="NZ Privacy Act Triage — Demo",
        page_icon="⚖️",
        layout="wide",
    )

    st.markdown(posture_html(), unsafe_allow_html=True)

    view = st.radio(
        "View",
        ["Split — engine + road", "Engine only", "Road only"],
        horizontal=True,
        label_visibility="collapsed",
    )

    scenarios = load_demo_scenarios(REPO)
    by_id = {s["id"]: s for s in scenarios}

    show_engine = view != "Road only"
    show_road = view != "Engine only"

    if view == "Split — engine + road":
        col_engine, col_road = st.columns([11, 13])
    else:
        col_engine = st.container() if show_engine else None
        col_road = st.container() if show_road else None

    if show_engine and col_engine is not None:
        with col_engine:
            st.markdown("### Under the hood")
            _render_engine()
            st.markdown(
                """
**Build time:** synthetic scenarios → LoRA on Qwen3-1.7B → rubric eval → registry.  
**Run time:** scenario → IPP hints → **legal RAG** → MLX → JSON → officer guard.  
**Loop:** corrections → flywheel → promote if eval passes.
                """
            )
            with st.expander("Flywheel (Tacit-style)"):
                st.code(
                    "demo / serve → feedback/events.jsonl → ingest → train-cycle → promote",
                    language=None,
                )

    if show_road and col_road is not None:
        with col_road:
            st.markdown("### On the road")
            act = st.selectbox(
                "Demo act",
                options=[s["id"] for s in scenarios],
                format_func=lambda x: by_id[x]["name"],
            )
            scenario = by_id[act]

            purpose = scenario.get("purpose_strip")
            if purpose:
                render_demo_html(purpose_strip_html(purpose), min_height=110)

            narrative = scenario.get("narrative")
            if narrative:
                render_demo_html(narrative_triad_html(narrative), min_height=130)

            chart_type = scenario.get("chart_type", "triage")

            if chart_type == "journey":
                render_demo_html(journey_steps_html(), min_height=220)

            elif chart_type == "overview":
                for row in scenario.get("overview_rows", []):
                    st.metric(row["label"], row["value"])

            else:
                text = scenario.get("scenario", "")
                st.markdown("**Scenario brief**")
                st.write(text)
                use_rag = st.toggle("Legal RAG", value=True, key="rag_toggle")
                animate = st.toggle("Animate pipeline", value=True, key="animate_toggle")

                if st.button("Run triage", type="primary", key="run_triage"):
                    if animate:
                        _animate_and_run(text, use_rag)
                    else:
                        trace = _run_triage(text, use_rag)
                        _render_trace(trace)
                        _present_triage_run(text, trace, review_key="direct")

    with st.sidebar:
        st.header("Presenter")
        st.markdown(
            """
**Split view (recommended)**

Left = **engine** (train + run + flywheel)  
Right = **road** (live scenario + pipeline trace)

**10-min arc:** PA00 → PA01 (Run) → PA05

**Say:** *"Left is the garage; right is the test drive."*
            """
        )


main()
