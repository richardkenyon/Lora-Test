# Legal corpus (`corpus.jsonl`)

Primary-source text for RAG grounding at inference time.

## Sources fetched by `scripts/fetch_legal_corpus.py`

| Source | What we store |
|--------|----------------|
| [legislation.govt.nz — Privacy Act 2020](https://www.legislation.govt.nz/act/public/2020/0031/latest/whole.html) | **s 11** (agent holding rules), **s 22** (all IPPs split per principle) |
| [privacy.org.nz — IPP pages 1–13 + 3A](https://www.privacy.org.nz/privacy-principles/) | OPC guidance + embedded Act reference text on each page |
| [OPC — Sending information overseas](https://www.privacy.org.nz/responsibilities/disclosing-personal-information-outside-new-zealand/) | IPP 12 guidance, s 11 cloud/agent FAQ |
| [HIPC 1994 overview](https://www.privacy.org.nz/privacy-act-2020/privacy-codes-of-practice/health-information-privacy-code/) | Health sector overlay |

## Refresh

```bash
source .venv/bin/activate
pip install -e .
python scripts/fetch_legal_corpus.py
```

## Use at inference

```bash
python scripts/serve.py --rag          # default: RAG on
python scripts/evaluate.py --rag --max-samples 10
```

Retrieved chunks are injected into the system prompt under **Authoritative sources retrieved for this scenario**.

## Limits

- Not a substitute for legal advice or lawyer review
- HIPC rules are overview-level only (full code not ingested)
- Schedules, regulations (prescribed countries/schemes), and exemptions are not fully captured
- Training labels in `scenario_catalog.py` are still expert-authored; RAG improves **inference** grounding
