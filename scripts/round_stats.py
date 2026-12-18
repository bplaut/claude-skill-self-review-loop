#!/usr/bin/env python3
"""Print one line of counts for a review round, and a warning when it accepted everything.

Usage: round_stats.py LOG [--round N] [--before FILE --after FILE]

A reviewer's findings are claims, and a round in which the author accepts all
of them is more often a round the author did not push back on than a round of
perfect findings. This counts the decision lines the skills write under a
`## Round N` heading (`- [accept] ...`, `- [reject] ...`) and, given two
copies of the spec, the growth in words from one to the other. It decides nothing: on a
warning the author re-reads that round's accepts.
"""

import argparse
import collections
import pathlib
import re
import sys

DECISIONS = ("accept", "reject", "escalate", "defer")
ACCEPTS_WITHOUT_A_REJECT = 5
GROWTH_LIMIT = 0.10


def rounds(log: pathlib.Path) -> dict:
    """Decision counts per round number, from the lines under each `## Round N` heading."""
    counts: dict = {}
    current = None
    for line in log.read_text().splitlines():
        heading = re.match(r"## Round (\d+)", line)
        if heading:
            current = int(heading.group(1))
            counts.setdefault(current, collections.Counter())
        elif re.match(r"## (Result|After exit)", line):
            # Only these end the rounds: a reviewer's pasted report has `##`
            # headings of its own inside a round.
            current = None
        elif current is not None:
            decision = re.match(r"\s*-\s*\[(%s)\b" % "|".join(DECISIONS), line)
            if decision:
                counts[current][decision.group(1)] += 1
    return counts


def report(log: pathlib.Path, round_number=None, before=None, after=None):
    """The line for one round (the last by default) and the warnings it raises."""
    counts = rounds(log)
    if not counts:
        raise SystemExit(f"{log}: no '## Round N' heading")
    number = max(counts) if round_number is None else round_number
    if number not in counts:
        raise SystemExit(f"{log}: no round {number}")
    found = counts[number]
    line = f"round {number}: " + ", ".join(f"{found[name]} {name}" for name in DECISIONS)
    warnings = []
    if found["accept"] >= ACCEPTS_WITHOUT_A_REJECT and found["reject"] == 0:
        warnings.append(
            f"WARNING: {found['accept']} accepts and no reject. Re-read each accept against the "
            "acceptance test before revising, and log which you reverse."
        )
    if before is not None and after is not None:
        was, now = len(before.read_text().split()), len(after.read_text().split())
        line += f"; {was} to {now} words"
        if was and (now - was) / was > GROWTH_LIMIT:
            warnings.append(
                f"WARNING: the last revision grew the spec {100 * (now - was) / was:.0f}%. Look for an accept "
                "that a deletion or a smaller fix would close."
            )
    return line, warnings


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("log", type=pathlib.Path)
    parser.add_argument("--round", type=int, dest="round_number")
    parser.add_argument("--before", type=pathlib.Path)
    parser.add_argument("--after", type=pathlib.Path)
    args = parser.parse_args()
    line, warnings = report(args.log, args.round_number, args.before, args.after)
    print(line)
    for warning in warnings:
        print(warning)
    return 0


if __name__ == "__main__":
    sys.exit(main())
