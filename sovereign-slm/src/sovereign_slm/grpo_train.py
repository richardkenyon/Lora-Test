"""CUDA GRPO training using rubric reward (requires pip install -e '.[cuda]')."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from sovereign_slm.parsing import extract_json, parse_triage_output
from sovereign_slm.reward import rubric_reward
from sovereign_slm.schemas import Rubric, TriageOutput
from sovereign_slm.scoring import load_rubric_rows


def require_cuda_stack() -> None:
    try:
        import torch  # noqa: F401
        import trl  # noqa: F401
        from peft import LoraConfig  # noqa: F401
        from transformers import AutoModelForCausalLM, AutoTokenizer  # noqa: F401
    except ImportError as exc:
        raise RuntimeError(
            "CUDA GRPO requires optional deps: pip install -e '.[cuda]' on a machine with NVIDIA GPU"
        ) from exc


def build_grpo_dataset(rubrics_path: Path, max_samples: int) -> Any:
    from datasets import Dataset

    rows = load_rubric_rows(rubrics_path)
    if max_samples > 0:
        rows = rows[:max_samples]
    records = []
    for row in rows:
        records.append(
            {
                "prompt": row["input"],
                "expected_json": json.dumps(row["expected"]),
                "rubric_json": json.dumps(row["rubric"]),
            }
        )
    return Dataset.from_list(records)


def make_rubric_reward_func():
    def rubric_reward_func(completions, expected_json, rubric_json, **kwargs):
        rewards: list[float] = []
        for completion, expected_raw, rubric_raw in zip(
            completions, expected_json, rubric_json, strict=False
        ):
            text = completion[0]["content"] if isinstance(completion, list) else str(completion)
            payload = extract_json(text)
            predicted = parse_triage_output(payload)
            if predicted is None:
                rewards.append(0.0)
                continue
            expected = TriageOutput.model_validate(json.loads(expected_raw))
            rubric = Rubric.model_validate(json.loads(rubric_raw))
            rewards.append(rubric_reward(expected, predicted, rubric))
        return rewards

    return rubric_reward_func


def run_grpo_training(
    *,
    rubrics_path: Path,
    output_dir: Path,
    model_name: str = "Qwen/Qwen3-1.7B",
    max_samples: int = 100,
    num_generations: int = 4,
    max_steps: int = 50,
    lora_rank: int = 16,
) -> Path:
    """Train LoRA with TRL GRPOTrainer and rubric verifiable reward."""
    require_cuda_stack()
    import torch
    from peft import LoraConfig
    from transformers import AutoModelForCausalLM, AutoTokenizer
    from trl import GRPOConfig, GRPOTrainer

    if not torch.cuda.is_available():
        raise RuntimeError("CUDA GPU required for GRPO training")

    dataset = build_grpo_dataset(rubrics_path, max_samples)
    tokenizer = AutoTokenizer.from_pretrained(model_name, trust_remote_code=True)
    if tokenizer.pad_token is None:
        tokenizer.pad_token = tokenizer.eos_token

    model = AutoModelForCausalLM.from_pretrained(
        model_name,
        torch_dtype=torch.bfloat16,
        device_map="auto",
        trust_remote_code=True,
    )

    peft_config = LoraConfig(
        r=lora_rank,
        lora_alpha=lora_rank * 2,
        lora_dropout=0.05,
        bias="none",
        task_type="CAUSAL_LM",
        target_modules=["q_proj", "k_proj", "v_proj", "o_proj", "gate_proj", "up_proj", "down_proj"],
    )

    training_args = GRPOConfig(
        output_dir=str(output_dir),
        per_device_train_batch_size=1,
        gradient_accumulation_steps=4,
        learning_rate=5e-6,
        max_steps=max_steps,
        num_generations=num_generations,
        max_completion_length=512,
        logging_steps=5,
        save_steps=max_steps,
        bf16=True,
        report_to="none",
    )

    trainer = GRPOTrainer(
        model=model,
        reward_funcs=[make_rubric_reward_func()],
        args=training_args,
        train_dataset=dataset,
        processing_class=tokenizer,
        peft_config=peft_config,
    )
    trainer.train()
    trainer.save_model(str(output_dir))
    return output_dir
