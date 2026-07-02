"""Smoke tests for Streamlit demo render paths (no MLX, no server)."""

from __future__ import annotations

import importlib.util
import inspect
import sys
from pathlib import Path
from unittest.mock import MagicMock, patch

import pytest

REPO = Path(__file__).resolve().parents[1]
DEMO_APP = REPO / "scripts" / "demo_app.py"


def _load_demo_app_module():
    spec = importlib.util.spec_from_file_location("demo_app_smoke", DEMO_APP)
    assert spec and spec.loader
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def test_demo_app_imports_and_trace_panel_html():
    mod = _load_demo_app_module()
    from sovereign_slm.demo_viz import TraceStep, TriageTrace

    trace = TriageTrace(
        result_raw="{}",
        parsed=None,
        citations=["Privacy Act 2020 s 11"],
        legal_context_preview="",
        ipp_hints=["IPP 12"],
        steps=[
            TraceStep("scenario", "Scenario ingested", "12 words"),
            TraceStep("rag", "Legal RAG", "2 chunks", {"citations": ["s 11", "s 22"]}),
        ],
    )
    html = mod._trace_panel_html(trace)
    assert f"height: {mod.TRACE_PANEL_HEIGHT}px" in html or f"height:{mod.TRACE_PANEL_HEIGHT}px" in html
    assert "Scenario ingested" in html


def test_render_trace_calls_components_html():
    mod = _load_demo_app_module()
    from sovereign_slm.demo_viz import TraceStep, TriageTrace

    trace = TriageTrace("", None, [], "", [], [TraceStep("a", "A", "detail")])
    mock_html = MagicMock()
    with patch("streamlit.components.v1.html", mock_html):
        mod._render_trace(trace)
    mock_html.assert_called_once()
    args, kwargs = mock_html.call_args
    assert kwargs.get("height") == mod.TRACE_PANEL_HEIGHT
    assert kwargs.get("scrolling") is False
    assert "detail" in args[0]


def test_render_demo_html_accepts_min_height_only():
    from sovereign_slm.demo_ui import render_demo_html

    sig = inspect.signature(render_demo_html)
    assert "min_height" in sig.parameters


@pytest.mark.parametrize(
    "fn_name,args",
    [
        ("_trace_panel_html", ("trace",)),
        ("_wrap_iframe_html", ("<div>x</div>",)),
    ],
)
def test_demo_helpers_exist(fn_name, args):
    mod = _load_demo_app_module()
    assert callable(getattr(mod, fn_name))
