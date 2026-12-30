"""Consecutive generations must produce different puzzles."""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from crossword.db_ready import ensure_word_database
from crossword.solver import generate_crossword


def _pattern_key(result) -> tuple:
    return tuple(tuple(row) for row in result.grid.cells)


def _letters_key(result) -> tuple:
    return tuple(
        tuple(result.grid.get(r, c) for c in range(result.grid.size))
        for r in range(result.grid.size)
    )


def test_two_consecutive_7x7_puzzles_differ():
    ensure_word_database(ROOT / "data")
    first = generate_crossword(data_dir=ROOT / "data", size=7, seed=None)
    second = generate_crossword(data_dir=ROOT / "data", size=7, seed=None)

    first_blacks = tuple(
        (r, c)
        for r in range(first.grid.size)
        for c in range(first.grid.size)
        if first.grid.is_black(r, c)
    )
    second_blacks = tuple(
        (r, c)
        for r in range(second.grid.size)
        for c in range(second.grid.size)
        if second.grid.is_black(r, c)
    )
    assert first_blacks != second_blacks
    assert set(first.words) != set(second.words)
    assert _letters_key(first) != _letters_key(second)
    assert _pattern_key(first) != _pattern_key(second)
