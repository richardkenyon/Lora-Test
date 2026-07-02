# Archive notice

This directory contains **snapshots of publicly accessible** content from [Tacit Intelligence](https://www.tacitintelligence.co/) and their public docs at [docs.tacitintelligence.co](https://docs.tacitintelligence.co/).

## Purpose

- Research reference for the **NZ Privacy Act SLM experiment** in `experiments/nz-privacy-act-slm/`
- Side-by-side comparison of Tacit's published methodology vs our open reproduction
- Offline reading when URLs change

## What this is not

- Not an official Tacit Intelligence repository
- Not a full website rip (no assets, JS, gated product, or MCP server code)
- Not licensed for commercial redistribution — treat as fair-use research citations with `source_url` preserved

## Refresh

```bash
pip install httpx pyyaml
python scripts/mirror_tacit_public.py
```

URLs are listed in `manifest.yaml`.
