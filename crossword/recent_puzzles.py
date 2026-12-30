"""Remember words from the last few puzzles so the next grid can vary."""

from __future__ import annotations

import json
from pathlib import Path

KEEP_PUZZLES = 5


def _path(data_dir: Path) -> Path:
    return Path(data_dir) / "recent_puzzles.json"


def _load_payload(data_dir: Path) -> dict:
    path = _path(data_dir)
    if not path.exists():
        return {"puzzles": []}
    try:
        payload = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return {"puzzles": []}
    if not isinstance(payload, dict):
        return {"puzzles": []}
    payload.setdefault("puzzles", [])
    return payload


def load_recent_words(data_dir: Path) -> set[str]:
    words: set[str] = set()
    for puzzle in _load_payload(data_dir).get("puzzles", [])[-KEEP_PUZZLES:]:
        words.update(puzzle.get("words", []))
    return words


def load_last_puzzle(data_dir: Path) -> dict | None:
    puzzles = _load_payload(data_dir).get("puzzles", [])
    return puzzles[-1] if puzzles else None


def remember_puzzle_words(
    data_dir: Path,
    words: list[str],
    *,
    pattern_id: str = "",
    blacks: list[list[int]] | None = None,
) -> None:
    payload = _load_payload(data_dir)
    puzzles = list(payload.get("puzzles", []))
    puzzles.append(
        {
            "words": sorted(set(words)),
            "pattern_id": pattern_id,
            "blacks": blacks or [],
        }
    )
    _path(data_dir).write_text(
        json.dumps({"puzzles": puzzles[-KEEP_PUZZLES:]}, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
