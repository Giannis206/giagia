"""Validation rules for crossword patterns and solutions."""

from __future__ import annotations

from collections import Counter, deque

from crossword.grid import BLACK, WHITE, Grid
from crossword.slots import MIN_SLOT_LENGTH, Slot, extract_slots, slots_by_cell


def validate_pattern(grid: Grid, slots: list[Slot] | None = None) -> None:
    """Validate black/white pattern before filling."""
    if slots is None:
        slots = extract_slots(grid)

    _validate_slot_lengths(slots)
    _validate_intersections(slots)
    _validate_connected_white_cells(grid)
    _validate_checked_cells(grid, slots)
    _validate_no_orphan_letters(grid, slots)


_GREEK_LETTERS = set("ΑΒΓΔΕΖΗΘΙΚΛΜΝΞΟΠΡΣΤΥΦΧΨΩ")


def iter_letter_runs(grid: Grid) -> list[tuple[str, int, int, str]]:
    """Every across/down white-cell run, including length 1 and 2."""
    runs: list[tuple[str, int, int, str]] = []
    size = grid.size

    for row in range(size):
        col = 0
        while col < size:
            if not grid.is_white(row, col):
                col += 1
                continue
            start = col
            letters: list[str] = []
            while col < size and grid.is_white(row, col):
                letters.append(grid.get(row, col))
                col += 1
            runs.append(("across", row, start, "".join(letters)))

    for col in range(size):
        row = 0
        while row < size:
            if not grid.is_white(row, col):
                row += 1
                continue
            start = row
            letters = []
            while row < size and grid.is_white(row, col):
                letters.append(grid.get(row, col))
                row += 1
            runs.append(("down", start, col, "".join(letters)))
    return runs


def validate_filled_grid(
    grid: Grid,
    dictionary: dict[int, set[str]],
    slots: list[Slot] | None = None,
) -> None:
    """Refuse a grid unless every across/down run is a real dictionary word.

    Checks:
    - pattern rules (connected, fully checked, min slot length 3)
    - every white cell holds one Greek capital letter
    - every across and down run of length >= 2 is a dictionary word
    - no unchecked fragments
    - crossing letters agree because both runs read the same cells
    """
    if slots is None:
        slots = extract_slots(grid)
    validate_pattern(grid, slots)

    for row in range(grid.size):
        for col in range(grid.size):
            val = grid.get(row, col)
            if grid.is_black(row, col):
                if val != BLACK:
                    raise ValueError(f"Black cell ({row}, {col}) is not empty")
                continue
            if val not in _GREEK_LETTERS:
                raise ValueError(
                    f"White cell ({row}, {col}) is unfilled or not a Greek letter: {val!r}"
                )

    slot_words = {(slot.direction, slot.row, slot.col, slot.read(grid)) for slot in slots}

    for direction, row, col, word in iter_letter_runs(grid):
        if len(word) < 2:
            raise ValueError(
                f"Unchecked fragment at {direction} ({row}, {col}): {word!r}"
            )
        if len(word) < MIN_SLOT_LENGTH:
            raise ValueError(
                f"Invalid short run {direction} ({row}, {col}): {word!r}"
            )
        if any(ch not in _GREEK_LETTERS for ch in word):
            raise ValueError(
                f"Run {direction} ({row}, {col}) contains invalid letters: {word!r}"
            )
        if word not in dictionary.get(len(word), set()):
            raise ValueError(
                f"Run {direction} ({row}, {col}) is not a dictionary word: {word}"
            )
        if (direction, row, col, word) not in slot_words:
            raise ValueError(
                f"Run {direction} ({row}, {col}) is missing from extracted slots: {word}"
            )

    extracted = {(slot.direction, slot.row, slot.col) for slot in slots}
    for direction, row, col, word in iter_letter_runs(grid):
        if (direction, row, col) not in extracted:
            raise ValueError(
                f"Extracted slots missed {direction} run at ({row}, {col}): {word}"
            )

    cell_slots = slots_by_cell(slots)
    for cell, crossing in cell_slots.items():
        letters = {slot.read(grid)[slot.cells.index(cell)] for slot in crossing}
        if len(letters) != 1:
            raise ValueError(f"Crossing letters disagree at {cell}: {letters}")
        if grid.get(*cell) not in letters:
            raise ValueError(f"Crossing letter mismatch at {cell}")


def validate_solution(
    grid: Grid,
    slots: list[Slot],
    dictionary: dict[int, set[str]],
    *,
    allow_reuse: bool = False,
    strict_starting_letters: bool = False,
) -> None:
    """Validate a fully filled crossword."""
    validate_filled_grid(grid, dictionary, slots)

    used_words: list[str] = []
    for slot in slots:
        word = slot.read(grid)
        if len(word) != slot.length:
            raise ValueError(
                f"Slot {slot.slot_id} ({slot.direction}) has wrong length: "
                f"{len(word)} != {slot.length}"
            )
        if any(ch in (WHITE, BLACK) for ch in word):
            raise ValueError(
                f"Slot {slot.slot_id} ({slot.direction}) contains unfilled cells"
            )
        if word not in dictionary.get(slot.length, set()):
            raise ValueError(
                f"Slot {slot.slot_id} ({slot.direction}) is not a dictionary word: {word}"
            )
        used_words.append(word)

    if not allow_reuse:
        counts = Counter(used_words)
        duplicates = [w for w, n in counts.items() if n > 1]
        if duplicates:
            raise ValueError(f"Duplicate words used: {', '.join(sorted(duplicates))}")

    validate_starting_letter_distribution(
        used_words,
        strict=strict_starting_letters,
    )


MAX_STARTING_LETTER_RATIO = 0.40
EXTREME_STARTING_LETTER_RATIO = 0.55
BIAS_DEBUG_RATIO = 0.35


def starting_letter_stats(words: list[str]) -> dict[str, int]:
    """Count how many words start with each Greek letter."""
    return dict(Counter(w[0] for w in words if w))


def starting_letter_bias_report(
    words: list[str],
    *,
    max_ratio: float = MAX_STARTING_LETTER_RATIO,
    debug_ratio: float = BIAS_DEBUG_RATIO,
) -> dict:
    """Summarize starting-letter distribution for debug / rejection."""
    if not words:
        return {
            "biased": False,
            "debug_flag": False,
            "dominant_letter": "",
            "dominant_ratio": 0.0,
            "distribution": {},
        }
    counts = Counter(w[0] for w in words if w)
    letter, count = counts.most_common(1)[0]
    ratio = count / len(words)
    dist = dict(sorted(counts.items()))
    return {
        "biased": ratio > max_ratio,
        "debug_flag": ratio > debug_ratio,
        "dominant_letter": letter,
        "dominant_ratio": ratio,
        "distribution": dist,
    }


def validate_starting_letter_distribution(
    words: list[str],
    *,
    max_ratio: float = MAX_STARTING_LETTER_RATIO,
    strict: bool = False,
) -> None:
    """Reject only in strict mode, or for extreme bias (>55%) in any mode."""
    if not words:
        return
    counts = Counter(w[0] for w in words if w)
    if not counts:
        return
    letter, count = counts.most_common(1)[0]
    ratio = count / len(words)
    threshold = max_ratio if strict else EXTREME_STARTING_LETTER_RATIO
    if ratio > threshold:
        raise ValueError(
            f"Starting letter bias: '{letter}' starts {count}/{len(words)} words ({ratio:.0%})"
        )


def _validate_slot_lengths(slots: list[Slot]) -> None:
    for slot in slots:
        if slot.length < MIN_SLOT_LENGTH:
            raise ValueError(
                f"Slot {slot.slot_id} ({slot.direction}) is too short: {slot.length}"
            )


def _validate_intersections(slots: list[Slot]) -> None:
    cell_slots = slots_by_cell(slots)
    for cell, crossing in cell_slots.items():
        directions = [slot.direction for slot in crossing]
        if directions.count("across") > 1 or directions.count("down") > 1:
            raise ValueError(f"Cell {cell} belongs to multiple slots in same direction")


def _validate_connected_white_cells(grid: Grid) -> None:
    white_cells = [(r, c) for r in range(grid.size) for c in range(grid.size) if grid.is_white(r, c)]
    if not white_cells:
        raise ValueError("Grid has no white cells")

    start = white_cells[0]
    seen = {start}
    queue: deque[tuple[int, int]] = deque([start])
    while queue:
        r, c = queue.popleft()
        for dr, dc in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            nr, nc = r + dr, c + dc
            if 0 <= nr < grid.size and 0 <= nc < grid.size and grid.is_white(nr, nc):
                if (nr, nc) not in seen:
                    seen.add((nr, nc))
                    queue.append((nr, nc))

    if len(seen) != len(white_cells):
        raise ValueError("White cells are not all connected")


def _validate_checked_cells(grid: Grid, slots: list[Slot]) -> None:
    """Every white cell must belong to at least one across and one down slot."""
    cell_slots = slots_by_cell(slots)
    for r in range(grid.size):
        for c in range(grid.size):
            if not grid.is_white(r, c):
                continue
            crossing = cell_slots.get((r, c), [])
            has_across = any(s.direction == "across" for s in crossing)
            has_down = any(s.direction == "down" for s in crossing)
            if not has_across or not has_down:
                raise ValueError(
                    f"White cell ({r}, {c}) is not checked (across={has_across}, down={has_down})"
                )


def _validate_no_orphan_letters(grid: Grid, slots: list[Slot]) -> None:
    """No stray letters outside slots; unfilled cells must be WHITE/EMPTY only."""
    slot_cells = {cell for slot in slots for cell in slot.cells}
    for r in range(grid.size):
        for c in range(grid.size):
            val = grid.get(r, c)
            if val in (BLACK, WHITE):
                continue
            if (r, c) not in slot_cells:
                raise ValueError(f"Orphan letter '{val}' at ({r}, {c}) outside any slot")
