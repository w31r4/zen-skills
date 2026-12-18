#!/usr/bin/env python3
"""Render each fenced Mermaid diagram in a Markdown file and check line breaks."""

import argparse
import os
import re
import shutil
import subprocess
import tempfile
from pathlib import Path


def diagrams(markdown):
    lines = enumerate(markdown.splitlines(), 1)
    for start, line in lines:
        opening = re.match(r"^\s*(`{3,}|~{3,})\s*(.*)$", line)
        if not opening:
            continue
        fence, info = opening.groups()
        mermaid = info.lower().split()[:1] == ["mermaid"]
        body = []
        for _, line in lines:
            marker = line.strip()
            if marker.startswith(fence) and not marker.strip(fence[0]):
                break
            if mermaid:
                body.append(line)
        else:
            if mermaid:
                raise SystemExit(f"[FAIL] line {start}: unclosed Mermaid fence")
        if mermaid:
            yield start, body


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("document", type=Path)
    document = parser.parse_args().document
    markdown = document.read_text(encoding="utf-8")
    if shutil.which("mmdc"):
        command = ["mmdc"]
    elif shutil.which("npx"):
        command = [
            "npx",
            "--yes",
            "--prefer-offline",
            "--package=@mermaid-js/mermaid-cli@12.0.0",
            "mmdc",
        ]
    else:
        parser.error("Mermaid rendering requires mmdc or npx")

    chrome = Path("/Applications/Google Chrome.app/Contents/MacOS/Google Chrome")
    if chrome.is_file():
        os.environ.setdefault("PUPPETEER_EXECUTABLE_PATH", str(chrome))

    failed = False
    with tempfile.TemporaryDirectory() as tmp:
        for start, body in diagrams(markdown):
            label = f"{document}:{start}"
            errors = [
                f"line {n}: replace literal \\n with <br/>"
                for n, line in enumerate(body, start + 1)
                if r"\n" in line
            ]
            result = subprocess.run(
                [*command, "-q", "-i", "-", "-o", f"{tmp}/{start}.svg"],
                input="\n".join(body),
                text=True,
                check=False,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
            )
            if result.returncode:
                errors.append(
                    result.stdout.strip() or f"mmdc exited {result.returncode}"
                )
            if errors:
                print(f"[FAIL] {label}", *errors, sep="\n")
                failed = True
            else:
                print(f"[OK] {label}")
    return int(failed)


if __name__ == "__main__":
    raise SystemExit(main())
