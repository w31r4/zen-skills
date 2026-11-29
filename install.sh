#!/usr/bin/env bash
set -euo pipefail

REPO_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
SKILLS_DIR="${REPO_DIR}/skills"
TARGET="both"

usage() {
  cat <<'EOF'
Usage: ./install.sh [--target agents|codex|both]

Symlink all skills under ./skills into ~/.agents/skills and/or ~/.codex/skills.
Existing non-symlink directories are backed up to <name>.bak.<timestamp>.
EOF
}

while [[ $# -gt 0 ]]; do
  case "$1" in
    --target)
      if [[ $# -lt 2 ]]; then
        echo "Missing value for --target" >&2
        exit 1
      fi
      TARGET="$2"
      shift 2
      ;;
    -h|--help)
      usage
      exit 0
      ;;
    *)
      echo "Unknown option: $1" >&2
      usage >&2
      exit 1
      ;;
  esac
done

TARGET_DIRS=()
case "$TARGET" in
  agents)
    TARGET_DIRS=("${HOME}/.agents/skills")
    ;;
  codex)
    TARGET_DIRS=("${HOME}/.codex/skills")
    ;;
  both)
    TARGET_DIRS=("${HOME}/.agents/skills" "${HOME}/.codex/skills")
    ;;
  *)
    echo "Invalid --target '$TARGET' (expected: agents, codex, or both)" >&2
    exit 1
    ;;
esac

timestamp="$(date +%Y%m%d%H%M%S)"

for dest_root in "${TARGET_DIRS[@]}"; do
  mkdir -p "$dest_root"
  for src in "${SKILLS_DIR}"/*; do
    [[ -d "$src" ]] || continue
    name="$(basename "$src")"
    dst="${dest_root}/${name}"

    if [[ -L "$dst" ]]; then
      current="$(readlink "$dst")"
      if [[ "$current" == "$src" ]]; then
        echo "[skip] ${dst} -> ${src}"
        continue
      fi
      ln -sfn "$src" "$dst"
      echo "[update] ${dst} -> ${src}"
    elif [[ -e "$dst" ]]; then
      backup="${dst}.bak.${timestamp}"
      mv "$dst" "$backup"
      ln -s "$src" "$dst"
      echo "[backup+link] moved existing to ${backup}; linked ${dst} -> ${src}"
    else
      ln -s "$src" "$dst"
      echo "[link] ${dst} -> ${src}"
    fi
  done
done
