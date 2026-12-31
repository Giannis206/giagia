"""Ensure the SQLite word database exists and contains words."""

from __future__ import annotations

import sqlite3
import sys
from pathlib import Path


def word_database_ready(db_path: Path) -> bool:
    """True when the DB exists and the words table has allowed entries."""
    if not db_path.exists() or db_path.stat().st_size < 512:
        return False
    try:
        conn = sqlite3.connect(f"file:{db_path}?mode=ro", uri=True)
    except sqlite3.Error:
        return False
    try:
        tables = {
            row[0]
            for row in conn.execute(
                "SELECT name FROM sqlite_master WHERE type='table'"
            )
        }
        if "words" not in tables:
            return False
        count = conn.execute(
            "SELECT COUNT(*) FROM words WHERE allowed = 1"
        ).fetchone()[0]
        return int(count) > 0
    except sqlite3.Error:
        return False
    finally:
        conn.close()


def ensure_word_database(data_dir: Path) -> Path:
    """Build data/greek_words.db when it is missing or empty."""
    data_dir = Path(data_dir)
    db_path = data_dir / "greek_words.db"
    if word_database_ready(db_path):
        return db_path

    from crossword.word_store import clear_word_store_cache

    clear_word_store_cache()
    if db_path.exists():
        db_path.unlink()

    import importlib.util

    root = Path(__file__).resolve().parent.parent
    spec = importlib.util.spec_from_file_location(
        "build_word_db", root / "scripts" / "build_word_db.py"
    )
    if spec is None or spec.loader is None:
        raise FileNotFoundError("Λείπει το scripts/build_word_db.py")
    module = importlib.util.module_from_spec(spec)
    sys.modules["build_word_db"] = module
    spec.loader.exec_module(module)

    print("Η βάση λέξεων λείπει — δημιουργείται αυτόματα...")
    rc = module.main(["--db", str(db_path), "--no-download"])
    if rc != 0 or not word_database_ready(db_path):
        raise FileNotFoundError(
            "Δεν ήταν δυνατή η δημιουργία της βάσης λέξεων. "
            "Ελέγξτε ότι υπάρχει ο φάκελος data/."
        )
    print(f"Η βάση λέξεων είναι έτοιμη: {db_path}")
    return db_path
