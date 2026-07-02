"""Trace panel height estimation."""

from __future__ import annotations

from sovereign_slm.demo_viz import TraceStep, TriageTrace, trace_timeline_height


def test_trace_timeline_height_grows_with_steps():
    short = TriageTrace(
        result_raw="",
        parsed=None,
        citations=[],
        legal_context_preview="",
        ipp_hints=[],
        steps=[TraceStep("a", "A", "brief")],
    )
    long_detail = "word " * 200
    long = TriageTrace(
        result_raw="",
        parsed=None,
        citations=[],
        legal_context_preview="",
        ipp_hints=[],
        steps=[
            TraceStep("a", "A", long_detail),
            TraceStep("b", "B", "x", {"citations": ["s 11", "s 22", "IPP 12"]}),
        ],
    )
    assert trace_timeline_height(long) > trace_timeline_height(short)
