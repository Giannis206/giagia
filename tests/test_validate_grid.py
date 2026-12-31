"""Final-grid validator: every across/down run must be a dictionary word."""

from __future__ import annotations

import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from crossword.db_ready import ensure_word_database
from crossword.solver import generate_crossword
from crossword.validate import validate_filled_grid
from crossword.word_store import get_word_store

SIZES = (7, 8, 10, 12)


@pytest.fixture(scope="module")
def dictionary():
    ensure_word_database(ROOT / "data")
    store = get_word_store(ROOT / "data")
    return store.dictionary


@pytest.mark.parametrize("size", SIZES)
def test_generated_grid_passes_final_validator(size, dictionary):
    result = generate_crossword(data_dir=ROOT / "data", size=size, seed=12000 + size)
    validate_filled_grid(result.grid, dictionary, result.slots)
    for slot in result.slots:
        word = slot.read(result.grid)
        assert word in dictionary[slot.length]


def test_validator_rejects_invalid_word(dictionary):
    result = generate_crossword(data_dir=ROOT / "data", size=7, seed=7)
    slot = result.slots[0]
    row, col = slot.cells[0]
    original = result.grid.get(row, col)
    result.grid.set(row, col, "Ω" if original != "Ω" else "Α")
    with pytest.raises(ValueError):
        validate_filled_grid(result.grid, dictionary, result.slots)
