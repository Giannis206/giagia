"""Profanity, offensive terms, and junk fragments kept out of puzzles."""

from __future__ import annotations

# Normalized uppercase Greek, no accents, final Σ.
BLOCKED_WORDS: frozenset[str] = frozenset(
    {
        # Profanity / sexual
        "ΧΕΣΕ",
        "ΧΕΣΩ",
        "ΧΕΣΕΙ",
        "ΧΕΣΕΙΣ",
        "ΧΕΣΤΗΚΑ",
        "ΕΧΕΣΕ",
        "ΠΟΥΤΑ",
        "ΠΟΥΤΑΝΑ",
        "ΠΟΥΤΑΝΕΣ",
        "ΠΟΥΤΣΑ",
        "ΠΟΥΤΣΟΣ",
        "ΜΑΛΑΚΑ",
        "ΜΑΛΑΚΑΣ",
        "ΜΑΛΑΚΕΣ",
        "ΜΑΛΑΚΙΑ",
        "ΜΑΛΑΚΙΕΣ",
        "ΓΑΜΩ",
        "ΓΑΜΗΣΕ",
        "ΓΑΜΗΣΟΥ",
        "ΓΑΜΗΜΕΝΟΣ",
        "ΓΑΜΗΜΕΝΗ",
        "ΓΑΜΗΣΙ",
        "ΑΡΧΙΔΙ",
        "ΑΡΧΙΔΙΑ",
        "ΜΟΥΝΙ",
        "ΜΟΥΝΙΑ",
        "ΚΩΛΟΣ",
        "ΚΩΛΟ",
        "ΣΚΑΤΑ",
        "ΣΚΑΤΟ",
        "ΚΑΥΛΙ",
        "ΚΑΥΛΑ",
        "ΠΕΟΣ",
        "ΠΟΡΝΗ",
        "ΠΟΡΝΟΣ",
        "ΠΟΡΝΟ",
        "ΠΟΡΝΕΙΑ",
        "ΠΟΥΣΤΗΣ",
        "ΣΕΞ",
        "ΣΕΞΙ",
        "ΒΙΑΣΜΟΣ",
        # Offensive / slur
        "ΝΕΓΡΑ",
        "ΝΕΓΡΟΣ",
        "ΝΕΓΡΟΙ",
        "ΝΕΓΡΕΣ",
        "ΝΕΓΡΑΚΙ",
        # Fragments produced by bad OCR / Latin stripping / truncation
        "ΥΤΕ",
        "ΛΦΑ",
        "ΣΥΜ",
        "ΝΝΑΣ",
        "ΕΙΜΠΕΛ",
        "ΜΕΙΜΠΕΛ",
        "ΜΜΕ",
        "ΝΝΑ",
        "ΕΙΑΙ",
    }
)

_BLOCKED_PREFIXES: tuple[str, ...] = (
    "ΠΟΥΤΑΝ",
    "ΜΑΛΑΚΙ",
    "ΓΑΜΗΜ",
    "ΓΑΜΗΣ",
    "ΑΡΧΙΔ",
    "ΝΕΓΡ",
)


def is_blocked_word(word: str) -> bool:
    if not word:
        return False
    if word in BLOCKED_WORDS:
        return True
    return any(word.startswith(prefix) for prefix in _BLOCKED_PREFIXES)
