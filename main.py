#!/usr/bin/env python3
"""Your Wallet the Day After Payday: One Honest Line (make.fun, $2, free).

Three original candidates were drafted in-session; only the sharpest ships:

1. "Yesterday I was rich enough to tip $20; today my wallet holds $6.43, a
   loyalty card with 9 of 10 stamps, and the confidence to check my balance
   twice hoping rent was a rumor."
   Rejected: the rent-as-rumor twist is good, but the loyalty-card detail
   dilutes it and the ending explains the joke instead of landing it.
2. "Payday put $2,147 in my wallet; 26 hours later rent ($1,450), three
   forgotten subscriptions ($47.96) and one celebratory ramen ($38) left me
   $611.04 and acting like that is a savings account."
   Rejected: the arithmetic is the most specific of the three, but $611.04
   remaining is not honestly broke, so the sting never arrives.
3. CHOSEN: "At midnight I held $2,317.42; by breakfast, rent, a $19.99 app I
   swore I'd cancelled, and a $64.18 grocery run for 'just milk' left me
   guarding $11.43 like a family heirloom."
   Wallet's-eye voice, exact amounts at both ends of the collapse, two
   universally recognised ambushes (the un-cancelled app, the 'just milk'
   grocery run), and the punchline saved for the last three words.

The program pins the chosen line with deterministic gates, prints it, and
writes it to entry.txt under $MAKEFUN_OUTPUT_DIR (falling back to the
directory beside this file), then reads it back byte-exact.
"""

import os
import stat
import sys
from pathlib import Path

ENTRY = (
    "At midnight I held $2,317.42; by breakfast, rent, a $19.99 app I "
    "swore I'd cancelled, and a $64.18 grocery run for 'just milk' left "
    "me guarding $11.43 like a family heirloom."
)

# The beats must appear in this order: midnight wealth, the three ambushes,
# the tiny remainder, the punchline last.
BEATS = (
    "At midnight I held $2,317.42",
    "by breakfast, rent,",
    "a $19.99 app I swore I'd cancelled",
    "a $64.18 grocery run for 'just milk'",
    "guarding $11.43",
    "like a family heirloom.",
)

AMOUNTS = ("$2,317.42", "$19.99", "$64.18", "$11.43")

# Pinned counts for the chosen line (revision 1: counted, then locked).
EXPECTED_CHARS = 174
EXPECTED_WORDS = 31
# The collapse in one ratio: what is left is under half a percent of
# what midnight held, which is what makes the heirloom joke honest.
OPENING_BALANCE = 2317.42
CLOSING_BALANCE = 11.43

BANNED = (
    "money doesn't grow on trees",
    "broke as a joke",
    "living paycheck to paycheck",
    "easy come, easy go",
    "where did it all go",
)


def validate(entry: str) -> None:
    """Pin the line's shape so a stray edit cannot silently change it."""
    assert entry == ENTRY, "entry text drifted from the chosen line"
    assert "\n" not in entry, "must be exactly one line"
    assert entry.endswith("."), "must end with a full stop"
    assert "?" not in entry and "!" not in entry, "one declarative sentence"
    assert entry.count(";") == 1, "one semicolon hinge: midnight vs breakfast"
    assert entry.count("'just milk'") == 1, "the quoted errand appears once"
    for amount in AMOUNTS:
        assert entry.count(amount) == 1, f"amount {amount} must appear once"
    positions = [entry.index(beat) for beat in BEATS]
    assert positions == sorted(positions), "beats must stay in order"
    assert entry.index("family heirloom") > len(entry) - 25, "punchline last"
    lowered = entry.lower()
    for phrase in BANNED:
        assert phrase not in lowered, f"banned generic phrase: {phrase}"
    # Revision 2: enforce the pinned counts and the collapse ratio.
    assert len(entry) == EXPECTED_CHARS, f"{len(entry)} chars != {EXPECTED_CHARS}"
    assert len(entry.split()) == EXPECTED_WORDS, "word count drifted"
    assert CLOSING_BALANCE / OPENING_BALANCE < 0.005, "collapse must be total"
    assert f"${OPENING_BALANCE:,.2f}" in entry, "opening balance mismatch"
    assert f"${CLOSING_BALANCE:,.2f}" in entry, "closing balance mismatch"


def main() -> int:
    validate(ENTRY)
    payload = (ENTRY + "\n").encode("utf-8")

    out_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR") or Path(__file__).parent)
    out_dir.mkdir(parents=True, exist_ok=True)
    out_path = out_dir / "entry.txt"
    out_path.write_bytes(payload)
    os.chmod(out_path, 0o644)

    read_back = out_path.read_bytes()
    assert read_back == payload, "entry.txt read-back is not byte-exact"
    mode = stat.S_IMODE(out_path.stat().st_mode)
    assert mode == 0o644, f"entry.txt mode {oct(mode)} != 0o644"

    print(ENTRY)
    return 0


if __name__ == "__main__":
    sys.exit(main())
