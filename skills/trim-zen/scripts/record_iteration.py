#!/usr/bin/env python3
"""Append one accepted wording change to the local candidate log."""

import argparse
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--category",
        required=True,
        choices=(
            "translated-term",
            "metaphor",
            "abstract-noun",
            "abstraction-level",
            "false-positive",
            "wording",
        ),
    )
    for field in ("source", "before", "after", "evidence"):
        parser.add_argument(f"--{field}", required=True, type=str.strip)
    args = parser.parse_args()
    if not all(vars(args).values()) or args.before == args.after:
        parser.error("provide non-empty fields and two different phrases")

    key = json.dumps(
        [args.category, args.before, args.after],
        ensure_ascii=False,
        separators=(",", ":"),
    )
    fingerprint = hashlib.sha256(key.encode("utf-8")).hexdigest()
    state = Path.home() / ".platform/state"
    names = ("trim-zen", "zen-trim", "trim-cn-tech-doc")
    logs = [state / name / "self-iteration.jsonl" for name in names]
    path = next((log for log in logs if log.is_file()), logs[0])
    path.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
    with path.open("a+", encoding="utf-8") as log:
        log.seek(0)
        for line in log:
            if json.loads(line)["fingerprint"] == fingerprint:
                print(f"Already recorded {fingerprint}")
                return
        record = {
            **vars(args),
            "status": "candidate",
            "fingerprint": fingerprint,
            "created_at": datetime.now(timezone.utc).isoformat(),
        }
        log.write(json.dumps(record, ensure_ascii=False) + "\n")
    print(f"Recorded {fingerprint} in {path}")


if __name__ == "__main__":
    main()
