from __future__ import annotations

import json
import random
from pathlib import Path

from sovereign_slm.nz_law import ALL_IPPS, OUTPUT_JSON_SCHEMA_HINT, SYSTEM_PROMPT, LegislativePathway
from sovereign_slm.scenario_catalog import CuratedScenario, build_catalog, primary_ipp_index
from sovereign_slm.schemas import (
    ChatMessage,
    MlxExample,
    Rubric,
    TrainingExample,
    TriageOutput,
)

CITY_VARIANTS = ["Auckland", "Wellington", "Christchurch", "Hamilton", "Tauranga", "Dunedin", "Rotorua"]
AGENCY_VARIANTS = [
    "district health board contractor",
    "council services team",
    "registered bank agency",
    "university research unit",
    "SaaS company",
    "primary school",
    "charitable trust",
]


def _mutate_narrative(text: str, rng: random.Random) -> str:
    city = rng.choice(CITY_VARIANTS)
    agency = rng.choice(AGENCY_VARIANTS)
    mutated = text
    for old in CITY_VARIANTS:
        if old in mutated and old != city:
            mutated = mutated.replace(old, city, 1)
            break
    if "agency" in mutated.lower() and rng.random() < 0.4:
        mutated = mutated.replace("NZ agency", f"NZ {agency} (agency)", 1)
    return mutated


def _from_curated(item: CuratedScenario, rng: random.Random, mutate: bool) -> TrainingExample:
    narrative = _mutate_narrative(item.narrative, rng) if mutate else item.narrative
    instruction = f"{SYSTEM_PROMPT}\n\nExpected JSON shape:\n{OUTPUT_JSON_SCHEMA_HINT}"
    return TrainingExample(
        instruction=instruction,
        input=narrative,
        output=item.output,
        rubric=item.rubric,
    )


def _stratified_sample(
    count: int,
    rng: random.Random,
    *,
    ensure_ipp_coverage: bool,
    ensure_pathway_coverage: bool,
    mutate_rate: float,
) -> list[TrainingExample]:
    catalog = build_catalog()
    by_ipp = primary_ipp_index()
    by_pathway: dict[LegislativePathway, list[CuratedScenario]] = {}
    for item in catalog:
        by_pathway.setdefault(item.output.legislative_pathway, []).append(item)

    selected: list[CuratedScenario] = []
    used: set[int] = set()

    def pick_from(pool: list[CuratedScenario]) -> None:
        choices = [item for idx, item in enumerate(pool) if id(item) not in used]
        if not choices:
            choices = pool
        item = rng.choice(choices)
        selected.append(item)
        used.add(id(item))

    if ensure_ipp_coverage:
        for ipp in ALL_IPPS:
            pool = by_ipp.get(ipp, [])
            if pool:
                pick_from(pool)

    if ensure_pathway_coverage:
        for pathway in LegislativePathway:
            pool = by_pathway.get(pathway, [])
            if pool:
                pick_from(pool)

    while len(selected) < count:
        pick_from(catalog)

    rng.shuffle(selected)
    examples = [
        _from_curated(item, rng, mutate=rng.random() < mutate_rate)
        for item in selected[:count]
    ]
    return examples


def generate_example(rng: random.Random) -> TrainingExample:
    return _stratified_sample(1, rng, ensure_ipp_coverage=False, ensure_pathway_coverage=False, mutate_rate=0.35)[0]


def to_mlx_chat(example: TrainingExample) -> MlxExample:
    assistant_payload = json.dumps(example.output.model_dump(), indent=2)
    return MlxExample(
        messages=[
            ChatMessage(role="system", content=example.instruction),
            ChatMessage(role="user", content=example.input),
            ChatMessage(role="assistant", content=assistant_payload),
        ]
    )


def write_jsonl(examples: list[TrainingExample], path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as handle:
        for example in examples:
            handle.write(to_mlx_chat(example).model_dump_json())
            handle.write("\n")


def write_rubrics(examples: list[TrainingExample], path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as handle:
        for example in examples:
            handle.write(
                json.dumps(
                    {
                        "input": example.input,
                        "expected": example.output.model_dump(),
                        "rubric": example.rubric.model_dump(),
                    }
                )
            )
            handle.write("\n")


def coverage_report(examples: list[TrainingExample]) -> dict[str, object]:
    primary_counts: dict[str, int] = {}
    pathway_counts: dict[str, int] = {}
    decision_counts: dict[str, int] = {}

    for example in examples:
        out = example.output
        primary_counts[out.primary_ipp] = primary_counts.get(out.primary_ipp, 0) + 1
        pathway_counts[out.legislative_pathway.value] = pathway_counts.get(out.legislative_pathway.value, 0) + 1
        decision_counts[out.decision.value] = decision_counts.get(out.decision.value, 0) + 1

    missing_ipps = [ipp for ipp in ALL_IPPS if ipp not in primary_counts]
    missing_pathways = [p.value for p in LegislativePathway if p.value not in pathway_counts]

    return {
        "total": len(examples),
        "primary_ipp_counts": dict(sorted(primary_counts.items())),
        "pathway_counts": dict(sorted(pathway_counts.items())),
        "decision_counts": decision_counts,
        "missing_primary_ipps": missing_ipps,
        "missing_pathways": missing_pathways,
        "catalog_size": len(build_catalog()),
    }


def generate_dataset(
    train_count: int,
    valid_count: int,
    test_count: int,
    seed: int,
    data_dir: Path,
) -> dict[str, object]:
    rng = random.Random(seed)

    train = _stratified_sample(
        train_count,
        rng,
        ensure_ipp_coverage=True,
        ensure_pathway_coverage=True,
        mutate_rate=0.45,
    )
    valid = _stratified_sample(
        valid_count,
        rng,
        ensure_ipp_coverage=True,
        ensure_pathway_coverage=True,
        mutate_rate=0.25,
    )
    test = _stratified_sample(
        test_count,
        rng,
        ensure_ipp_coverage=True,
        ensure_pathway_coverage=True,
        mutate_rate=0.0,
    )

    write_jsonl(train, data_dir / "train.jsonl")
    write_jsonl(valid, data_dir / "valid.jsonl")
    write_jsonl(test, data_dir / "test.jsonl")
    write_rubrics(test, data_dir / "rubrics.jsonl")

    report = {
        "train": coverage_report(train),
        "valid": coverage_report(valid),
        "test": coverage_report(test),
    }
    report_path = data_dir / "coverage_report.json"
    report_path.write_text(json.dumps(report, indent=2), encoding="utf-8")
    return report
