"""Every supported size must generate a valid puzzle."""

from __future__ import annotations

import sys
import time
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from crossword.db_ready import ensure_word_database
from crossword.solver import generate_crossword
from crossword.validate import validate_filled_grid
from crossword.word_store import get_word_store
from main import ALLOWED_SIZES

SIZES = (7, 8, 10, 12)


def test_menu_sizes_exclude_15():
    assert 15 not in ALLOWED_SIZES
    assert set(SIZES) == set(ALLOWED_SIZES)


@pytest.mark.parametrize("size", SIZES)
def test_size_generates_quickly(size):
    ensure_word_database(ROOT / "data")
    store = get_word_store(ROOT / "data")
    t0 = time.perf_counter()
    result = generate_crossword(data_dir=ROOT / "data", size=size, seed=9000 + size)
    elapsed = time.perf_counter() - t0
    validate_filled_grid(result.grid, store.dictionary, result.slots)
    assert elapsed < 60, f"{size}x{size} took {elapsed:.1f}s"
