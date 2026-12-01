"""Checkpoint and approved-report persistence."""
from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent
CHECKPOINT_DIR = ROOT / "checkpoints"
REPORT_DIR = ROOT / "reports"
CHECKPOINT_DIR.mkdir(exist_ok=True)
REPORT_DIR.mkdir(exist_ok=True)

def _safe_run_id(run_id: str) -> str:
    if not run_id or any(ch not in "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789_-" for ch in run_id):
        raise ValueError("Invalid run ID.")
    return run_id

def save_checkpoint(state: dict[str, Any]) -> Path:
    run_id = _safe_run_id(state["run_id"])
    CHECKPOINT_DIR.mkdir(exist_ok=True)
    path = CHECKPOINT_DIR / f"{run_id}.json"
    with path.open("w", encoding="utf-8") as handle:
        json.dump(state, handle, indent=2, ensure_ascii=False)
    return path

def load_checkpoint(run_id: str) -> dict[str, Any]:
    path = CHECKPOINT_DIR / f"{_safe_run_id(run_id)}.json"
    if not path.exists():
        raise FileNotFoundError(f"No checkpoint found for '{run_id}'.")
    with path.open(encoding="utf-8") as handle:
        return json.load(handle)

def save_report(state: dict[str, Any]) -> tuple[Path, Path]:
    if state.get("status") != "approved":
        raise ValueError("Only approved reports can be saved.")
    run_id = _safe_run_id(state["run_id"])
    REPORT_DIR.mkdir(exist_ok=True)

    created = datetime.now(timezone.utc).isoformat()
    markdown = f"""# Research Report

## Research question

{state.get('question', '')}

## Research plan

{state.get('plan', '')}

## Findings

{state.get('draft', '')}

## Run metadata

- Run ID: `{run_id}`
- Status: `{state.get('status')}`
- Steps: {state.get('step', 0)}
- Tool calls: {state.get('tool_calls', 0)}
- Approximate prompt tokens: {state.get('estimated_tokens', 0)}
- Saved at (UTC): {created}
"""
    md_path = REPORT_DIR / f"{run_id}.md"
    json_path = REPORT_DIR / f"{run_id}.json"
    md_path.write_text(markdown, encoding="utf-8")
    payload = {
        "run_id": run_id,
        "question": state.get("question"),
        "plan": state.get("plan"),
        "findings": state.get("draft"),
        "status": state.get("status"),
        "steps": state.get("step"),
        "tool_calls": state.get("tool_calls"),
        "estimated_prompt_tokens": state.get("estimated_tokens"),
        "saved_at_utc": created,
    }
    json_path.write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")
    return md_path, json_path
