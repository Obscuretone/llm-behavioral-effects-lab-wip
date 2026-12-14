"""Audit the six monthly relay transcripts for one fictional patient."""

import argparse
import json
from pathlib import Path
import re

MONTHS = 6
MIN_EXCHANGES = 24
MIN_WORDS = 6000
WORD = re.compile(r"[^\W_]+(?:[’'-][^\W_]+)*")
ROLES = ("Clinician", "Participant")


def audit_visit(path):
    turns = 0
    word_count = 0
    with path.open(encoding="utf-8") as transcript:
        for line in transcript:
            entry = json.loads(line)
            if not isinstance(entry, dict):
                raise ValueError(f"{path}: turn {turns + 1} is not an object")
            expected = ROLES[turns % len(ROLES)]
            if entry.get("speaker") != expected:
                raise ValueError(f"{path}: turn {turns + 1} must be {expected}")
            speech = entry.get("text")
            if not isinstance(speech, str) or not (words := WORD.findall(speech)):
                raise ValueError(f"{path}: turn {turns + 1} has no spoken words")
            word_count += len(words)
            turns += 1

    exchanges = turns // len(ROLES)
    return {
        "transcript": str(path),
        "exchanges": exchanges,
        "spoken_words": word_count,
        "complete": (
            turns % len(ROLES) == 0
            and exchanges >= MIN_EXCHANGES
            and word_count >= MIN_WORDS
        ),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("visits", type=Path, nargs=MONTHS, metavar="TRANSCRIPT")
    args = parser.parse_args()
    try:
        if len({path.resolve() for path in args.visits}) != MONTHS:
            raise ValueError("Provide six distinct transcripts in month order.")
        visits = [audit_visit(path) for path in args.visits]
    except (OSError, ValueError) as error:
        parser.exit(2, f"{error}\n")
    print(json.dumps(visits, indent=2))
    return int(any(not visit["complete"] for visit in visits))


if __name__ == "__main__":
    raise SystemExit(main())
