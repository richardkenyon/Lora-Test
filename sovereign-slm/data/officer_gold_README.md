# Officer gold eval set

Redacted agency scenarios reviewed by privacy officers. **Not for training** — eval and promotion only.

## Setup

1. Copy `officer_gold_template.jsonl` rows into `data/feedback/pilot_cases.jsonl` (create file).
2. Fill `officer_reviewer`, `review_date`, and redacted scenario text.
3. Target **15–30 cases** mixing proceed / ask / escalate / reject.
4. Run eval: `python scripts/evaluate.py --data data/feedback/pilot_cases.jsonl --max-samples 0`

## Promotion

When `pilot_cases.jsonl` exists, add to flywheel promotion eval in a future cycle (officer holdout gate).

Do **not** import into `train.jsonl`, `holdout.jsonl`, or flywheel training queue.
