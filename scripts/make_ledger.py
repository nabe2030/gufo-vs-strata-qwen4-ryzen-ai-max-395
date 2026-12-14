#!/usr/bin/env python3
"""Make the synthetic invoice ledger used as the long request in scripts/mixed.py.

The ledger is a list of made-up invoices, one per line:

    Invoice 00000 | depot 42 | batch K7Q2MZ4P | units 17

followed by a question asking for the batch codes of three invoices, at
about 2%, 52% and 97% of the way through the list. All values come from a
seeded pseudo-random generator; nothing in it refers to real people,
companies or systems.

With the defaults this writes exactly the ledger used for the published
results: 19,623 invoices, about 515K tokens with the Qwen4 tokenizer
(the server reported 514,934 prompt tokens including the chat template),
prompt SHA-256 363c8b7d0611102388007d96bd0ef086a4558e5adec4d592627419a14156e541,
expected answer BMX7GPPK, D2LBKKHV, JYWJTM45.

For another size, change --rows (each invoice line is about 26 tokens with
the Qwen4 tokenizer). The random seed is --seed-base + --target, so keep
--target fixed if you only want a shorter or longer list of the same kind.

Usage:
  python3 make_ledger.py --out ledger.json
  python3 mixed.py --base-url http://localhost:8080 --fixture ledger.json --out-dir results/run1

Output (JSON): target, rows, invoice_ids, gold, prompt, sha256
(sha256 is the SHA-256 of the UTF-8 prompt). Uses only the Python
standard library.
"""
import argparse
import hashlib
import json
import random
from pathlib import Path

CODE_CHARS = "ABCDEFGHJKLMNPQRSTUVWXYZ23456789"  # no I, O, 0, 1
POSITIONS = (0.02, 0.52, 0.97)                  # where the asked invoices are


def make_ledger(target, rows, seed_base):
    rng = random.Random(seed_base + target)
    lines, codes = [], []
    for n in range(rows):
        code = "".join(rng.choice(CODE_CHARS) for _ in range(8))
        depot = rng.randrange(1, 90)
        units = rng.randrange(5, 85)
        lines.append(f"Invoice {n:05d} | depot {depot:02d} | batch {code} | units {units:02d}\n")
        codes.append(code)
    ids = [int((rows - 1) * p) for p in POSITIONS]
    prompt = ("Archive batch report. Each invoice has one batch code.\n"
              + "".join(lines)
              + "\nReturn only the batch codes for invoices "
              + ", ".join(f"{i:05d}" for i in ids)
              + ", in that order.")
    return dict(
        target=target,
        rows=rows,
        invoice_ids=ids,
        gold=[codes[i] for i in ids],
        prompt=prompt,
        sha256=hashlib.sha256(prompt.encode()).hexdigest(),
    )


def main():
    p = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    p.add_argument("--out", required=True, help="output JSON file")
    p.add_argument("--rows", type=int, default=19623,
                   help="number of invoices (default 19623, about 515K tokens)")
    p.add_argument("--target", type=int, default=515000,
                   help="size label, also part of the seed (default 515000)")
    p.add_argument("--seed-base", type=int, default=20261207,
                   help="seed = seed-base + target (default 20261207)")
    a = p.parse_args()
    if a.rows < 2:
        p.error("--rows must be at least 2")
    data = make_ledger(a.target, a.rows, a.seed_base)
    Path(a.out).write_text(json.dumps(data), encoding="utf-8")
    print(f"{a.out}: {data['rows']} invoices, {len(data['prompt'])} characters, "
          f"gold {', '.join(data['gold'])}, sha256 {data['sha256']}")


if __name__ == "__main__":
    main()
