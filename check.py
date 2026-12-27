"""Check every seal in this folder. Python 3.8 or later, nothing to install.

    python3 check.py            the numbers, the chain and every opened envelope
    python3 check.py --seal 1   print the seal of envelope 1

It does not check the signed times; the README shows how, with openssl.
"""

import hashlib
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent


def rows(name):
    path = HERE / name
    if not path.exists():
        return []
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line]


def check(seals, opened):
    """Everything that is wrong, one line each."""
    wrong, prev, by_n = [], "0" * 64, {}
    for i, s in enumerate(seals, start=1):
        if s["n"] != i:
            wrong.append(f"line {i} of seals.jsonl has the number {s['n']}")
        if s["prev"] != prev:
            wrong.append(f"seal {s['n']} does not hold the one before it")
        prev = s["seal"]
        by_n[s["n"]] = s
    seen = set()
    for o in opened:
        n = o["n"]
        if n in seen:
            wrong.append(f"envelope {n} was opened twice")
            continue
        seen.add(n)
        if n not in by_n:
            wrong.append(f"envelope {n} was opened but never sealed")
        elif hashlib.sha256(o["text"].encode("utf-8")).hexdigest() != by_n[n]["seal"]:
            wrong.append(f"envelope {n}: the text does not give the seal")
        else:
            inside = json.loads(o["text"])
            if inside["n"] != n or inside["prev"] != by_n[n]["prev"]:
                wrong.append(f"envelope {n}: the text belongs to another envelope")
    return wrong


def main(args):
    seals, opened = rows("seals.jsonl"), rows("opened.jsonl")
    if len(args) == 2 and args[0] == "--seal":
        found = [s["seal"] for s in seals if str(s["n"]) == args[1]]
        if not found:
            print(f"there is no envelope {args[1]}", file=sys.stderr)
            return 1
        print(found[0])
        return 0
    if args:
        print(__doc__, file=sys.stderr)
        return 2
    if not seals:
        print("No trade has been sealed yet.")
        return 0
    wrong = check(seals, opened)
    for line in wrong:
        print("WRONG:", line)
    closed = sorted({s["n"] for s in seals} - {o["n"] for o in opened})
    print(f"{len(seals)} sealed, {len(opened)} opened, {len(wrong)} wrong.")
    if closed:
        print("Not opened yet:", ", ".join(map(str, closed)))
    return 1 if wrong else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
