"""Streamlit officer review panel — logs to data/feedback/events.jsonl."""

from __future__ import annotations

from pathlib import Path

import streamlit as st

from sovereign_slm.feedback import FeedbackLabel
from sovereign_slm.flywheel_config import load_flywheel_config
from sovereign_slm.registry import load_registry
from sovereign_slm.review import build_feedback_event, log_feedback_event, override_reason_options, parse_corrected_json
from sovereign_slm.schemas import TriageOutput


def render_officer_review(
    repo_root: Path,
    *,
    scenario: str,
    model_output_raw: str,
    model_output: TriageOutput | None,
    key_prefix: str = "review",
) -> None:
    """Officer accept / reject / correct / OOD — mirrors serve.py flywheel capture."""
    st.markdown("#### Officer review")
    st.caption("Log this triage for the flywheel (accept, reject, correct, or mark OOD).")

    registry = load_registry(repo_root)
    run_id = registry.active_run_id
    cfg = load_flywheel_config(repo_root)
    dual_review = bool((cfg.get("reviewer") or {}).get("dual_review", False))

    reviewer_id = st.text_input("Reviewer ID", value="anonymous", key=f"{key_prefix}_reviewer")

    choice = st.radio(
        "Decision",
        options=["skip", "accept", "reject", "correct", "ood"],
        format_func=lambda x: {
            "skip": "Skip — do not log",
            "accept": "Accept model output",
            "reject": "Reject",
            "correct": "Correct — provide gold JSON",
            "ood": "OOD — novel scenario for curriculum",
        }[x],
        horizontal=True,
        key=f"{key_prefix}_choice",
    )

    note = ""
    override_reason: str | None = None
    corrected: TriageOutput | None = None

    if choice in {"reject", "correct", "ood"}:
        note = st.text_input("Reviewer note (optional)", key=f"{key_prefix}_note")
        if choice in {"reject", "correct"}:
            reason_choice = st.selectbox(
                "Override reason (optional)",
                options=["—"] + override_reason_options(),
                key=f"{key_prefix}_reason",
            )
            if reason_choice != "—":
                override_reason = reason_choice

    if choice == "correct":
        corrected_text = st.text_area(
            "Corrected triage JSON",
            height=200,
            placeholder='{"decision": "ask_clarifying_question", ...}',
            key=f"{key_prefix}_json",
        )
        if corrected_text.strip():
            corrected = parse_corrected_json(corrected_text)
            if corrected is None:
                st.warning("Could not parse corrected JSON yet — fix before submitting.")

    if dual_review and choice == "correct":
        st.caption("Dual-review policy: corrections require a second reviewer before ingest.")

    if choice == "skip":
        return

    if st.button("Log to flywheel", type="primary", key=f"{key_prefix}_submit"):
        label_map = {
            "accept": FeedbackLabel.ACCEPT,
            "reject": FeedbackLabel.REJECT,
            "correct": FeedbackLabel.CORRECT,
            "ood": FeedbackLabel.OOD,
        }
        label = label_map[choice]

        if choice == "correct" and corrected is None:
            st.error("Provide valid corrected JSON before logging.")
            return

        event = build_feedback_event(
            scenario=scenario,
            model_output_raw=model_output_raw,
            model_output=model_output,
            label=label,
            run_id=run_id,
            corrected_output=corrected,
            reviewer_note=note,
            override_reason=override_reason,
            reviewer_id=reviewer_id.strip() or "anonymous",
            dual_review=dual_review,
        )
        log_feedback_event(repo_root, event)
        if event.review_status.value == "pending_second":
            st.success("Logged — awaiting second reviewer (`flywheel reviews confirm`)")
        else:
            st.success("Logged to data/feedback/events.jsonl")
