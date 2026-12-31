"""Dictionary normalization, blocklist, and common-word checks."""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from crossword.dictionary import normalize_word, rejection_reason
from crossword.blocklist import is_blocked_word


def test_latin_letters_are_rejected_not_stripped():
    assert normalize_word("oύτε") == ""
    assert normalize_word("είvαι") == ""
    assert normalize_word("ούτε") == "ΟΥΤΕ"


def test_repeated_letter_words_are_kept():
    for word in ("ΘΑΛΑΣΣΑ", "ΜΑΜΑ", "ΚΟΚΚΙΝΟ", "ΠΑΠΠΟΥΣ", "ΑΝΑΝΑΣ"):
        assert rejection_reason(word) is None, word


def test_blocklist_rejects_profanity_and_junk():
    for word in ("ΧΕΣΕ", "ΝΕΓΡΑ", "ΥΤΕ", "ΛΦΑ", "ΕΙΜΠΕΛ"):
        assert is_blocked_word(word)
        assert rejection_reason(word) == "blocked word"
