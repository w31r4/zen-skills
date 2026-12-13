#!/usr/bin/env bash
set -euo pipefail

REPO="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
SKILLS_DIR="${REPO}/skills"
TARGET="all"
CHECK_ONLY=false

usage() {
  cat <<'EOF'
Usage: ./scripts/link-skills.sh [--check] [--target agents|codex|claude|pi|all]

Symlink every skill under ./skills into local harness skill directories:
  - ~/.agents/skills
  - ~/.codex/skills
  - ~/.claude/skills
  - ~/.pi/agent/skills

Non-symlink directories are backed up under /tmp/zen-skills-backups/<timestamp>/
(never inside harness skill folders). Use --check to detect drift without writing.
EOF
}

while [[ $# -gt 0 ]]; do
  case "$1" in
    --check)
      CHECK_ONLY=true
      shift
      ;;
    --target)
      [[ $# -ge 2 ]] || { echo "Missing value for --target" >&2; exit 1; }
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

DEST_NAMES=()
DEST_DIRS=()
add_target() {
  DEST_NAMES+=("$1")
  DEST_DIRS+=("$2")
}

case "$TARGET" in
  agents) add_target "agents" "${HOME}/.agents/skills" ;;
  codex)  add_target "codex"  "${HOME}/.codex/skills" ;;
  claude) add_target "claude" "${HOME}/.claude/skills" ;;
  pi)     add_target "pi"     "${HOME}/.pi/agent/skills" ;;
  both)
    add_target "agents" "${HOME}/.agents/skills"
    add_target "codex"  "${HOME}/.codex/skills"
    ;;
  all)
    add_target "agents" "${HOME}/.agents/skills"
    add_target "codex"  "${HOME}/.codex/skills"
    add_target "claude" "${HOME}/.claude/skills"
    add_target "pi"     "${HOME}/.pi/agent/skills"
    ;;
  *)
    echo "Invalid --target '$TARGET' (expected: agents, codex, claude, pi, or all)" >&2
    exit 1
    ;;
esac

# Collect managed skill directories (sorted deterministically)
skill_names=()
skill_srcs=()
while IFS= read -r skill_md; do
  src="$(dirname "$skill_md")"
  skill_names+=("$(basename "$src")")
  skill_srcs+=("$src")
done < <(find "$SKILLS_DIR" -mindepth 2 -maxdepth 2 -name "SKILL.md" | LC_ALL=C sort)

timestamp="$(date +%Y%m%d%H%M%S)"
backup_root="/tmp/zen-skills-backups/${timestamp}"
drift_count=0

for idx in "${!DEST_DIRS[@]}"; do
  h_name="${DEST_NAMES[$idx]}"
  dest="${DEST_DIRS[$idx]}"

  # Guard against symlinked destination resolving inside $REPO
  if [[ -L "$dest" ]]; then
    resolved="$(python3 -c 'import os,sys; print(os.path.realpath(sys.argv[1]))' "$dest")"
    case "$resolved" in
      "$REPO"|"$REPO"/*)
        echo "Error: ${dest} resolves inside ${REPO} (${resolved}). Remove the symlink first." >&2
        exit 1
        ;;
    esac
  fi

  if [[ "$CHECK_ONLY" == false ]]; then
    mkdir -p "$dest"
  elif [[ ! -d "$dest" ]]; then
    echo "[drift] missing destination dir: ${dest}"
    drift_count=$((drift_count + 1))
    continue
  fi

  # 1. Prune broken or orphaned symlinks pointing into any */zen-skills/skills/*
  for existing in "${dest}"/*; do
    [[ -L "$existing" ]] || continue
    link_target="$(readlink "$existing")"
    case "$link_target" in
      */zen-skills/skills/*)
        base="$(basename "$existing")"
        if [[ ! -d "${SKILLS_DIR}/${base}" ]]; then
          if [[ "$CHECK_ONLY" == true ]]; then
            echo "[drift] stale zen-skills link: ${existing} -> ${link_target}"
            drift_count=$((drift_count + 1))
          else
            rm "$existing"
            echo "[prune] removed stale link ${existing} -> ${link_target}"
          fi
        fi
        ;;
    esac
  done

  # 2. Ensure every managed skill is symlinked cleanly
  for i in "${!skill_names[@]}"; do
    name="${skill_names[$i]}"
    src="${skill_srcs[$i]}"
    dst="${dest}/${name}"

    if [[ -L "$dst" ]]; then
      current="$(readlink "$dst")"
      if [[ "$current" == "$src" ]]; then
        echo "[ok] ${dst} -> ${src}"
        continue
      fi
      if [[ "$CHECK_ONLY" == true ]]; then
        echo "[drift] outdated link ${dst} -> ${current} (expected ${src})"
        drift_count=$((drift_count + 1))
      else
        ln -sfn "$src" "$dst"
        echo "[update] ${dst} -> ${src}"
      fi
    elif [[ -e "$dst" ]]; then
      if [[ "$CHECK_ONLY" == true ]]; then
        echo "[drift] unlinked local directory/file ${dst} (expected symlink to ${src})"
        drift_count=$((drift_count + 1))
      else
        bdir="${backup_root}/${h_name}"
        mkdir -p "$bdir"
        mv "$dst" "${bdir}/${name}"
        ln -sfn "$src" "$dst"
        echo "[backup+link] moved ${dst} -> ${bdir}/${name}; linked ${dst} -> ${src}"
      fi
    else
      if [[ "$CHECK_ONLY" == true ]]; then
        echo "[drift] missing link ${dst} -> ${src}"
        drift_count=$((drift_count + 1))
      else
        ln -sfn "$src" "$dst"
        echo "[link] ${dst} -> ${src}"
      fi
    fi
  done
done

if [[ "$CHECK_ONLY" == true && "$drift_count" -gt 0 ]]; then
  echo "Detected ${drift_count} drift item(s). Run ./scripts/link-skills.sh to sync." >&2
  exit 1
fi
