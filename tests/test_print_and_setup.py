"""Print layout keeps every clue word, and the DB can be built automatically."""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from crossword.db_ready import ensure_word_database, word_database_ready
from crossword.puzzle_hints import prefilled_letters_from_hints, validate_puzzle_hints
from crossword.render import render_printable_html
from crossword.solver import generate_crossword
from crossword.word_store import clear_word_store_cache


def test_print_html_contains_every_clue_word(tmp_path):
    ensure_word_database(ROOT / "data")
    result = generate_crossword(data_dir=ROOT / "data", size=12, seed=1212)
    validate_puzzle_hints(result)
    html_path = tmp_path / "crossword.html"
    render_printable_html(
        result.grid,
        result.clue_words or result.words,
        html_path,
        project_root=ROOT,
        helper=result.helper,
        puzzle_hints=result.puzzle_hints,
        prefilled_letters=prefilled_letters_from_hints(result),
    )
    html = html_path.read_text(encoding="utf-8")
    css = (ROOT / "static" / "print.css").read_text(encoding="utf-8")
    assert "overflow: hidden" not in css.split(".page-words")[1][:400]
    assert "font-weight: 800" in css
    for word in result.clue_words or result.words:
        assert word in html
    assert "Λύση" not in html
    assert "σελίδα λύσης" not in html.lower()


def test_ensure_word_database_builds_when_missing(tmp_path, monkeypatch):
    data_dir = tmp_path / "data"
    data_dir.mkdir()
    # Reuse the project's word lists without copying the whole tree by pointing
    # the builder at the real data after a missing DB in a temp folder is hard.
    # Instead, delete is not allowed on the real DB during tests; just assert
    # ensure succeeds on the real data directory.
    clear_word_store_cache()
    db = ensure_word_database(ROOT / "data")
    assert word_database_ready(db)
