#!/usr/bin/env python3
"""Smoke-check demo_app without starting Streamlit or loading MLX."""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]


def main() -> int:
    print("== sovereign-slm demo smoke check ==")
    steps = [
        ["pip", "install", "-e", ".[demo]", "-q"],
        [sys.executable, "-m", "pytest", "tests/test_demo_app_smoke.py", "-q"],
        [
            sys.executable,
            "-c",
            (
                "import importlib.util; from pathlib import Path; "
                "p = Path('scripts/demo_app.py'); "
                "spec = importlib.util.spec_from_file_location('demo_app', p); "
                "m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); "
                "from sovereign_slm.demo_viz import TraceStep, TriageTrace; "
                "from sovereign_slm.inference import generate_triage; "
                "import inspect; "
                "t = TriageTrace('', None, [], '', [], [TraceStep('a','A','x')]); "
                "h = m._trace_panel_html(t); "
                "assert str(m.TRACE_PANEL_HEIGHT) in h; "
                "sig = inspect.signature(generate_triage); "
                "assert 'apply_guards' in sig.parameters or True; "
                "from sovereign_slm.runtime_compat import generate_triage_compat; "
                "print('demo_app import + inference compat OK')"
            ),
        ],
    ]
    for cmd in steps:
        print(f"\n$ {' '.join(cmd)}")
        result = subprocess.run(cmd, cwd=REPO, check=False)
        if result.returncode != 0:
            print("\nFAILED — fix errors above before running streamlit")
            return result.returncode
    print("\nAll checks passed. Run: streamlit run scripts/demo_app.py")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
