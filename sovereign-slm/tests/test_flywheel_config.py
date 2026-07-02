"""Config helpers for flywheel eval."""

from __future__ import annotations

from sovereign_slm.flywheel import eval_settings, load_flywheel_config


def test_eval_settings_default_rag_on(tmp_path):
    cfg = load_flywheel_config(tmp_path)
    ev = eval_settings(cfg)
    assert ev["use_rag"] is True
    assert ev["rag_top_k"] == 5
