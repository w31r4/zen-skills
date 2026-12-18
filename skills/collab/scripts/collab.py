#!/usr/bin/env python3
"""Multi-agent CLI helper for live model discovery, review, battle, and worktree collaboration."""

from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import uuid
from contextlib import nullcontext
from datetime import datetime, timezone
from pathlib import Path
from tempfile import TemporaryDirectory

import tomllib

DEFAULT_AGENT = "pi"
DEFAULT_EFFORT = "high"
DEFAULT_MAX_ROUNDS = 2
SESSION_ID_RE = re.compile(r"^session id:\s*([0-9a-fA-F-]{36})\s*$", re.MULTILINE)
TOKENS_USED_RE = re.compile(r"tokens used\s*\n\s*([0-9,]+)", re.MULTILINE)
PI_MODEL_LINE_RE = re.compile(
    r"^(\S+)\s+(.+?)\s+(\S+)\s+(\S+)\s+(yes|no)\s+(yes|no)\s*$"
)


def _cache_dir() -> Path:
    override = os.environ.get("COLLAB_CACHE_DIR", "").strip()
    if override:
        p = Path(override).expanduser()
        p.mkdir(parents=True, exist_ok=True)
        return p
    for candidate in (
        Path.home() / ".cache" / "collab",
        Path("/tmp") / f"collab-cache-{os.getuid()}",
    ):
        try:
            candidate.mkdir(parents=True, exist_ok=True)
            return candidate
        except OSError:
            continue
    raise RuntimeError("Unable to create collab cache directory.")


def _read_prompt(args: argparse.Namespace) -> str:
    if getattr(args, "prompt_file", None):
        return Path(args.prompt_file).read_text(encoding="utf-8")
    if getattr(args, "prompt", None):
        return args.prompt
    raise ValueError("Either --prompt or --prompt-file is required.")


# --- Live CLI & Model Discovery ---


def _probe_pi(pi_bin: str) -> dict:
    exe = shutil.which(pi_bin)
    info: dict = {"available": bool(exe), "bin": exe or pi_bin, "models": []}
    if not exe:
        return info
    try:
        proc = subprocess.run([exe, "--list-models"], capture_output=True, text=True, timeout=15, check=False)
        if proc.returncode != 0:
            info["error"] = (proc.stderr or proc.stdout).strip()
            return info
        for line in proc.stdout.splitlines():
            s = line.strip()
            if not s or s.startswith("provider "):
                continue
            m = PI_MODEL_LINE_RE.match(s)
            if m:
                info["models"].append(
                    {
                        "provider": m.group(1),
                        "model": m.group(2).strip(),
                        "context": m.group(3),
                        "max_out": m.group(4),
                        "thinking": m.group(5) == "yes",
                        "images": m.group(6) == "yes",
                    }
                )
    except Exception as exc:  # noqa: BLE001
        info["error"] = str(exc)
    return info


def _probe_codex(codex_bin: str) -> dict:
    exe = shutil.which(codex_bin)
    info: dict = {
        "available": bool(exe),
        "bin": exe or codex_bin,
        "default_model": None,
        "default_provider": None,
        "default_effort": None,
        "models": [],
    }
    cfg_path = Path(os.environ.get("CODEX_HOME") or Path.home() / ".codex") / "config.toml"
    if cfg_path.is_file():
        try:
            cfg = tomllib.loads(cfg_path.read_text(encoding="utf-8"))
            info["default_model"] = cfg.get("model")
            info["default_provider"] = cfg.get("model_provider")
            info["default_effort"] = cfg.get("model_reasoning_effort")
            catalog_raw = cfg.get("model_catalog_json")
            if catalog_raw:
                cat_path = Path(catalog_raw).expanduser()
                if cat_path.is_file():
                    cat = json.loads(cat_path.read_text(encoding="utf-8"))
                    entries = cat.get("models", cat) if isinstance(cat, dict) else cat
                    if isinstance(entries, list):
                        for item in entries:
                            if isinstance(item, dict):
                                slug = item.get("slug") or item.get("id")
                                if slug:
                                    info["models"].append({"model": slug})
        except Exception as exc:  # noqa: BLE001
            info["error"] = str(exc)
    return info


def _probe_claude(claude_bin: str) -> dict:
    exe = shutil.which(claude_bin)
    info: dict = {
        "available": bool(exe),
        "bin": exe or claude_bin,
        "default_model": None,
        "aliases": {},
    }
    settings_path = Path.home() / ".claude" / "settings.json"
    if settings_path.is_file():
        try:
            cfg = json.loads(settings_path.read_text(encoding="utf-8"))
            info["default_model"] = cfg.get("model")
            env = cfg.get("env") or {}
            for alias in ("opus", "sonnet", "haiku", "fable"):
                key = f"ANTHROPIC_DEFAULT_{alias.upper()}_MODEL"
                if key in env:
                    info["aliases"][alias] = env[key]
        except Exception as exc:  # noqa: BLE001
            info["error"] = str(exc)
    return info


def probe_all(pi_bin: str, codex_bin: str, claude_bin: str) -> dict:
    return {
        "pi": _probe_pi(pi_bin),
        "codex": _probe_codex(codex_bin),
        "claude": _probe_claude(claude_bin),
    }


def cmd_list(args: argparse.Namespace) -> int:
    data = probe_all(args.pi_bin, args.codex_bin, args.claude_bin)
    if args.json:
        print(json.dumps(data, indent=2, ensure_ascii=False))
        return 0

    pi_info = data["pi"]
    print(f"[pi] available={pi_info['available']} ({pi_info['bin']})")
    for m in pi_info.get("models") or []:
        t_flag = "thinking" if m["thinking"] else "no-think"
        print(f"  - {m['provider']}/{m['model']} (ctx={m['context']}, {t_flag})")

    codex_info = data["codex"]
    print(
        f"\n[codex] available={codex_info['available']} ({codex_info['bin']}) "
        f"default={codex_info.get('default_model')} "
        f"provider={codex_info.get('default_provider')} "
        f"effort={codex_info.get('default_effort')}"
    )
    for m in codex_info.get("models") or []:
        print(f"  - {m['model']}")

    cl_info = data["claude"]
    print(
        f"\n[claude] available={cl_info['available']} ({cl_info['bin']}) "
        f"default={cl_info.get('default_model')}"
    )
    for alias, target in (cl_info.get("aliases") or {}).items():
        print(f"  - {alias} -> {target}")
    return 0


# --- Bounded Session Round Tracking ---


def _state_file() -> Path:
    return _cache_dir() / "session_rounds.json"


def _load_state() -> dict[str, dict]:
    p = _state_file()
    if not p.is_file():
        return {}
    try:
        raw = json.loads(p.read_text(encoding="utf-8"))
        return raw if isinstance(raw, dict) else {}
    except (OSError, ValueError):
        return {}


def _save_state(state: dict[str, dict]) -> None:
    p = _state_file()
    tmp = p.with_suffix(f".tmp.{os.getpid()}")
    tmp.write_text(json.dumps(state, indent=2, ensure_ascii=False, sort_keys=True) + "\n", encoding="utf-8")
    tmp.replace(p)


def _prior_checks(session_id: str, output_dir: Path) -> tuple[int, set[str]]:
    state = _load_state()
    entry = state.get(session_id) or {}
    known = {str(x) for x in (entry.get("outputs") or []) if x}
    inferred = int(entry.get("completed_checks") or 0)
    if output_dir.is_dir():
        for mf in output_dir.glob("*.meta.json"):
            try:
                m = json.loads(mf.read_text(encoding="utf-8"))
            except (OSError, ValueError):
                continue
            if (
                isinstance(m, dict)
                and m.get("session_id") == session_id
                and m.get("exit_code") == 0
                and m.get("sandbox") == "read-only"
            ):
                inferred = max(inferred, int(m.get("check_round") or 0))
                known.add(str(m.get("output_path") or mf))
    prior = max(inferred, len(known))
    if prior == 0 and entry.get("origin_mode") != "worktree":
        prior = 1
    return prior, known


def _record_check(
    session_id: str, completed: int, known: set[str], output_path: Path, origin_mode: str = "review"
) -> None:
    if not session_id:
        return
    state = _load_state()
    prev = state.get(session_id) or {}
    outputs = sorted(set(prev.get("outputs") or []) | known | {str(output_path)})
    state[session_id] = {
        "completed_checks": max(int(prev.get("completed_checks") or 0), completed, len(outputs)),
        "origin_mode": prev.get("origin_mode") or origin_mode,
        "outputs": outputs,
        "updated_at": datetime.now(timezone.utc).isoformat(),
    }
    _save_state(state)


# --- System Guards & Output Parsing ---


def _build_guard(mode: str, add_dirs: list[Path], read_only: bool) -> str:
    lines: list[str] = []
    if mode == "battle":
        lines.append(
            "READ-ONLY CRITIQUE MODE: Inspect strictly read-only without editing any file. "
            "Do not flatter or agree by default; lead with the strongest counterexamples, "
            "hidden costs, broken assumptions, or missing boundaries."
        )
    elif read_only:
        lines.append(
            "READ-ONLY REVIEW MODE: Perform a strictly read-only inspection. "
            "Never edit, write, create, delete, rename, stage, or commit any file. "
            "Use only read-only tools and non-mutating commands."
        )
    if add_dirs:
        lines.append("Additional read-only reference directories: " + ", ".join(str(p) for p in add_dirs))
    return "\n".join(lines)


def _parse_pi_ndjson(raw_log: str) -> tuple[str, int | None, str]:
    total_tokens = 0
    last_msg: dict | None = None
    agent_msgs: list[dict] = []
    for line in raw_log.splitlines():
        s = line.strip()
        if not s.startswith("{"):
            continue
        try:
            ev = json.loads(s)
        except ValueError:
            continue
        etype = ev.get("type")
        if etype == "turn_end":
            msg = ev.get("message")
            if isinstance(msg, dict) and msg.get("role") == "assistant":
                last_msg = msg
                tok = (msg.get("usage") or {}).get("totalTokens")
                if isinstance(tok, (int, float)):
                    total_tokens += int(tok)
        elif etype == "agent_end" and isinstance(ev.get("messages"), list):
            agent_msgs = [m for m in ev["messages"] if isinstance(m, dict)]

    final_msg = next((m for m in reversed(agent_msgs) if m.get("role") == "assistant"), last_msg)
    if final_msg is None:
        return "", (total_tokens or None), "No assistant response found in pi JSON stream."
    err = str(final_msg.get("errorMessage") or "").strip()
    if final_msg.get("stopReason") == "error" or err:
        return "", (total_tokens or None), err or "pi ended with stopReason=error."
    parts = [
        b.get("text", "")
        for b in (final_msg.get("content") or [])
        if isinstance(b, dict) and b.get("type") == "text"
    ]
    text = "\n".join(p for p in parts if p).strip()
    if not text:
        return "", (total_tokens or None), "Assistant response text was empty."
    return text, (total_tokens or None), ""


def _parse_claude_json(raw_log: str) -> tuple[str, str, int | None, str]:
    obj: dict | None = None
    for line in reversed(raw_log.splitlines()):
        s = line.strip()
        if not s.startswith("{"):
            continue
        try:
            cand = json.loads(s)
            if isinstance(cand, dict) and ("result" in cand or "type" in cand):
                obj = cand
                break
        except ValueError:
            continue
    if obj is None:
        return "", "", None, "No JSON result object found in claude output."
    sid = str(obj.get("session_id") or "")
    usage = obj.get("usage") or {}
    tok = None
    if isinstance(usage, dict):
        vals = [
            int(usage.get(k) or 0)
            for k in ("input_tokens", "cache_creation_input_tokens", "cache_read_input_tokens", "output_tokens")
        ]
        if any(vals):
            tok = sum(vals)
    result_text = str(obj.get("result") or "").strip()
    if obj.get("is_error"):
        return "", sid, tok, result_text or "claude returned is_error=true."
    if not result_text:
        return "", sid, tok, "claude returned empty result."
    return result_text, sid, tok, ""


def _write_meta(meta_path: Path, meta: dict) -> None:
    meta_path.write_text(json.dumps(meta, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


# --- Backend Executors ---


def _resolve_pi_provider(pi_bin: str, model: str | None, provider: str | None) -> str | None:
    if provider or not model:
        return provider
    info = _probe_pi(pi_bin)
    matches = {m["provider"] for m in info.get("models") or [] if m["model"] == model}
    if len(matches) == 1:
        return next(iter(matches))
    return None


def _run_pi(
    *,
    args: argparse.Namespace,
    prompt_text: str,
    cwd: Path,
    output_path: Path,
    session_id: str,
    read_only: bool,
    no_tools: bool,
    add_dirs: list[Path],
    extra_meta: dict,
) -> tuple[int, str]:
    output_path.parent.mkdir(parents=True, exist_ok=True)
    log_path = output_path.with_suffix(output_path.suffix + ".log")
    meta_path = output_path.with_suffix(output_path.suffix + ".meta.json")
    session_dir = _cache_dir() / "pi-sessions"
    session_dir.mkdir(parents=True, exist_ok=True)

    provider = _resolve_pi_provider(args.pi_bin, args.model, args.provider)
    cmd = [
        args.pi_bin,
        "-p",
        "--mode",
        "json",
        "--no-extensions",
        "--no-mcp",
        "--no-skills",
        "--no-themes",
        "--no-prompt-templates",
        "--no-context-files",
        "--session-dir",
        str(session_dir),
        "--session-id",
        session_id,
    ]
    if args.model:
        if provider:
            cmd.extend(["--provider", provider])
        cmd.extend(["--model", args.model])
    if args.effort:
        cmd.extend(["--thinking", args.effort])
    if no_tools:
        cmd.append("--no-tools")
    else:
        tools = "read,grep,find,ls,bash" if read_only else "read,grep,find,ls,bash,edit,write"
        cmd.extend(["--tools", tools])
    guard = _build_guard(extra_meta.get("mode", "review"), add_dirs, read_only)
    if guard:
        cmd.extend(["--append-system-prompt", guard])
    cmd.extend(["--", prompt_text])

    with log_path.open("w", encoding="utf-8") as lf:
        proc = subprocess.run(cmd, text=True, cwd=str(cwd), stdout=lf, stderr=subprocess.STDOUT, check=False)

    raw_log = log_path.read_text(encoding="utf-8", errors="replace")
    text, tokens_used, parse_err = _parse_pi_ndjson(raw_log)
    rc = proc.returncode if (proc.returncode != 0 or not parse_err) else 1
    if rc == 0 and text:
        output_path.write_text(text + "\n", encoding="utf-8")

    meta = {
        "agent": "pi",
        "provider": provider,
        "model": args.model,
        "effort": args.effort,
        "session_id": session_id,
        "session_dir": str(session_dir),
        "exit_code": rc,
        "tokens_used": tokens_used,
        "output_path": str(output_path),
        "log_path": str(log_path),
        **({"error": parse_err} if parse_err and rc != 0 else {}),
        **extra_meta,
    }
    _write_meta(meta_path, meta)
    if rc != 0:
        print(f"Error: pi exited {rc} ({parse_err}). Log: {log_path}", file=sys.stderr)
        return rc, session_id
    print(f"Success: {output_path} (agent=pi, session_id={session_id}, meta={meta_path})")
    return 0, session_id


def _run_codex(
    *,
    args: argparse.Namespace,
    prompt_text: str,
    cwd: Path,
    output_path: Path,
    read_only: bool,
    no_tools: bool,
    add_dirs: list[Path],
    resume_id: str | None,
    extra_meta: dict,
) -> tuple[int, str]:
    output_path.parent.mkdir(parents=True, exist_ok=True)
    log_path = output_path.with_suffix(output_path.suffix + ".log")
    meta_path = output_path.with_suffix(output_path.suffix + ".meta.json")
    model = args.model
    provider = "telos_litellm" if args.provider == "litellm" else args.provider

    cmd = [args.codex_bin, "exec", "-C", str(cwd)]
    if no_tools:
        defaults = _probe_codex(args.codex_bin)
        model = model or defaults["default_model"]
        provider = provider or defaults["default_provider"]
        # Codex's standard read-only sandbox still permits reading the repository.
        cmd.extend([
            "--skip-git-repo-check", "--ephemeral", "--ignore-user-config", "--strict-config",
            "-c", 'approval_policy="never"',
            "-c", 'default_permissions="collab"',
            "-c", 'permissions.collab.filesystem={":minimal"="read", ":workspace_roots"="read"}',
            "-c", "project_doc_max_bytes=0",
        ])
        for feature in ("shell_tool", "view_image", "apps", "plugins", "memories", "hooks"):
            cmd.extend(["--disable", feature])
    else:
        cmd.extend(["-s", "read-only" if read_only else "workspace-write"])

    # Codex --add-dir grants write access. Reference paths belong in the prompt.
    guard = _build_guard(extra_meta["mode"], add_dirs, read_only)
    if guard:
        prompt_text = f"{guard}\n\n{prompt_text}"
    if resume_id:
        cmd.extend(["resume", resume_id])
    if model:
        cmd.extend(["-m", model])
    if provider:
        cmd.extend(["-c", f'model_provider="{provider}"'])
    if args.effort:
        cmd.extend(["-c", f'model_reasoning_effort="{args.effort}"'])
    cmd.extend(["-c", f'model_reasoning_summary="{args.reasoning_summary}"', "-o", str(output_path), "-"])

    with log_path.open("w", encoding="utf-8") as lf:
        proc = subprocess.run(cmd, input=prompt_text, text=True, cwd=str(cwd), stdout=lf, stderr=subprocess.STDOUT, check=False)

    raw_log = log_path.read_text(encoding="utf-8", errors="replace")
    sid_m = SESSION_ID_RE.search(raw_log)
    tok_m = TOKENS_USED_RE.search(raw_log)
    sid = sid_m.group(1) if sid_m else (resume_id or "")
    tok = int(tok_m.group(1).replace(",", "")) if tok_m else None
    out_text = output_path.read_text(encoding="utf-8", errors="replace").strip() if output_path.is_file() else ""
    rc = proc.returncode
    err = ""
    if rc == 0 and not out_text:
        rc = 1
        err = "codex produced empty output."

    meta = {
        "agent": "codex",
        "provider": provider,
        "model": model,
        "effort": args.effort,
        "session_id": sid,
        "exit_code": rc,
        "tokens_used": tok,
        "output_path": str(output_path),
        "log_path": str(log_path),
        **({"error": err} if err else {}),
        **extra_meta,
    }
    _write_meta(meta_path, meta)
    if rc != 0:
        detail = f" ({err})" if err else ""
        print(f"Error: codex exited {rc}{detail}. Log: {log_path}", file=sys.stderr)
        return rc, sid
    print(f"Success: {output_path} (agent=codex, session_id={sid or 'unknown'}, meta={meta_path})")
    return 0, sid


def _run_claude(
    *,
    args: argparse.Namespace,
    prompt_text: str,
    cwd: Path,
    output_path: Path,
    read_only: bool,
    no_tools: bool,
    add_dirs: list[Path],
    extra_meta: dict,
) -> tuple[int, str]:
    output_path.parent.mkdir(parents=True, exist_ok=True)
    log_path = output_path.with_suffix(output_path.suffix + ".log")
    meta_path = output_path.with_suffix(output_path.suffix + ".meta.json")
    perm = "plan" if read_only else "acceptEdits"
    tools = "" if no_tools else ("Read,Grep,Glob,Bash" if read_only else "Read,Edit,Write,Bash,Grep,Glob")

    cmd = [
        args.claude_bin,
        "-p",
        "--output-format",
        "json",
        "--no-session-persistence",
        "--disable-slash-commands",
        "--strict-mcp-config",
        "--setting-sources",
        "user",
        "--permission-mode",
        perm,
        "--tools",
        tools,
    ]
    if args.model:
        cmd.extend(["--model", args.model])
    if args.effort:
        cmd.extend(["--effort", args.effort])
    for ad in add_dirs:
        cmd.extend(["--add-dir", str(ad)])
    guard = _build_guard(extra_meta.get("mode", "review"), add_dirs, read_only)
    if guard:
        cmd.extend(["--append-system-prompt", guard])
    cmd.extend(["--", prompt_text])

    with log_path.open("w", encoding="utf-8") as lf:
        proc = subprocess.run(cmd, text=True, cwd=str(cwd), stdout=lf, stderr=subprocess.STDOUT, check=False)

    raw_log = log_path.read_text(encoding="utf-8", errors="replace")
    text, sid, tok, parse_err = _parse_claude_json(raw_log)
    rc = proc.returncode if (proc.returncode != 0 or not parse_err) else 1
    if rc == 0 and text:
        output_path.write_text(text + "\n", encoding="utf-8")

    meta = {
        "agent": "claude",
        "provider": None,
        "model": args.model,
        "effort": args.effort,
        "session_id": sid,
        "exit_code": rc,
        "tokens_used": tok,
        "output_path": str(output_path),
        "log_path": str(log_path),
        **({"error": parse_err} if parse_err and rc != 0 else {}),
        **extra_meta,
    }
    _write_meta(meta_path, meta)
    if rc != 0:
        print(f"Error: claude exited {rc} ({parse_err}). Log: {log_path}", file=sys.stderr)
        return rc, sid
    print(f"Success: {output_path} (agent=claude, session_id={sid or 'unknown'}, meta={meta_path})")
    return 0, sid


def _dispatch(
    *,
    args: argparse.Namespace,
    prompt_text: str,
    cwd: Path,
    output_path: Path,
    read_only: bool,
    no_tools: bool,
    add_dirs: list[Path],
    resume_id: str | None,
    extra_meta: dict,
) -> tuple[int, str]:
    if args.agent == "pi":
        sid = resume_id or str(uuid.uuid4())
        return _run_pi(
            args=args,
            prompt_text=prompt_text,
            cwd=cwd,
            output_path=output_path,
            session_id=sid,
            read_only=read_only,
            no_tools=no_tools,
            add_dirs=add_dirs,
            extra_meta=extra_meta,
        )
    if args.agent == "codex":
        return _run_codex(
            args=args,
            prompt_text=prompt_text,
            cwd=cwd,
            output_path=output_path,
            read_only=read_only,
            no_tools=no_tools,
            add_dirs=add_dirs,
            resume_id=resume_id,
            extra_meta=extra_meta,
        )
    if resume_id:
        raise ValueError("claude runs ephemerally; start a new invocation instead of resume.")
    return _run_claude(
        args=args,
        prompt_text=prompt_text,
        cwd=cwd,
        output_path=output_path,
        read_only=read_only,
        no_tools=no_tools,
        add_dirs=add_dirs,
        extra_meta=extra_meta,
    )


# --- Subcommand Handlers ---


def cmd_review(args: argparse.Namespace) -> int:
    if args.max_rounds < 1:
        raise ValueError("--max-rounds must be >= 1.")
    cwd = Path(args.cd).resolve()
    output_path = Path(args.output).resolve()
    add_dirs = [Path(d).resolve() for d in (args.add_dir or [])]
    extra_meta = {
        "mode": "review",
        "sandbox": "read-only",
        "check_round": 1,
        "max_rounds": args.max_rounds,
    }
    rc, sid = _dispatch(
        args=args,
        prompt_text=_read_prompt(args),
        cwd=cwd,
        output_path=output_path,
        read_only=True,
        no_tools=False,
        add_dirs=add_dirs,
        resume_id=None,
        extra_meta=extra_meta,
    )
    if rc == 0 and sid:
        _record_check(sid, 1, {str(output_path)}, output_path, origin_mode="review")
    return rc


def cmd_battle(args: argparse.Namespace) -> int:
    if args.no_repo and args.add_dir:
        raise ValueError("--no-repo and --add-dir cannot be used together.")
    workdir = TemporaryDirectory(prefix="collab-") if args.no_repo else nullcontext(args.cd)
    with workdir as cwd:
        rc, _ = _dispatch(
            args=args,
            prompt_text=_read_prompt(args),
            cwd=Path(cwd).resolve(),
            output_path=Path(args.output).resolve(),
            read_only=True,
            no_tools=args.no_repo,
            add_dirs=[Path(d).resolve() for d in (args.add_dir or [])],
            resume_id=None,
            extra_meta={"mode": "battle", "sandbox": "read-only", "no_repo": args.no_repo},
        )
    return rc


def cmd_resume(args: argparse.Namespace) -> int:
    if args.max_rounds < 1:
        raise ValueError("--max-rounds must be >= 1.")
    cwd = Path(args.cd).resolve()
    output_path = Path(args.output).resolve()
    add_dirs = [Path(d).resolve() for d in (args.add_dir or [])]
    sandbox = "workspace-write" if args.writable else "read-only"
    extra_meta: dict = {"mode": "resume", "session_id": args.session_id, "sandbox": sandbox}
    prior = 0
    known: set[str] = set()
    if not args.writable:
        prior, known = _prior_checks(args.session_id, output_path.parent)
        if prior >= args.max_rounds:
            print(
                f"Error: session {args.session_id} already reached {prior}/{args.max_rounds} read-only rounds.",
                file=sys.stderr,
            )
            return 2
        extra_meta["check_round"] = prior + 1
        extra_meta["max_rounds"] = args.max_rounds

    rc, sid = _dispatch(
        args=args,
        prompt_text=_read_prompt(args),
        cwd=cwd,
        output_path=output_path,
        read_only=not args.writable,
        no_tools=False,
        add_dirs=add_dirs,
        resume_id=args.session_id,
        extra_meta=extra_meta,
    )
    if rc == 0 and not args.writable:
        _record_check(sid or args.session_id, prior + 1, known, output_path, origin_mode="review")
    return rc


def cmd_worktree(args: argparse.Namespace) -> int:
    cwd = Path(args.cd).resolve()
    output_path = Path(args.output).resolve()
    add_dirs = [Path(d).resolve() for d in (args.add_dir or [])]
    ts = datetime.now(timezone.utc).strftime("%Y%m%d%H%M%S")
    slug = re.sub(r"[^a-zA-Z0-9_-]+", "-", cwd.name).strip("-") or "repo"
    wt_path = Path("/tmp") / f"collab-worktree-{slug}-{ts}-{os.getpid()}"
    subprocess.run(["git", "worktree", "add", "--detach", str(wt_path), "HEAD"], cwd=str(cwd), check=True)
    print(f"Created worktree: {wt_path}")

    extra_meta = {"mode": "worktree", "sandbox": "workspace-write", "worktree_path": str(wt_path)}
    rc, sid = _dispatch(
        args=args,
        prompt_text=_read_prompt(args),
        cwd=wt_path,
        output_path=output_path,
        read_only=False,
        no_tools=False,
        add_dirs=add_dirs,
        resume_id=None,
        extra_meta=extra_meta,
    )
    if rc == 0 and sid:
        state = _load_state()
        state[sid] = {
            "completed_checks": 0,
            "origin_mode": "worktree",
            "worktree_path": str(wt_path),
            "outputs": [],
            "updated_at": datetime.now(timezone.utc).isoformat(),
        }
        _save_state(state)
    return rc


# --- CLI Parser ---


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Dynamic multi-agent CLI bridge for local pi / codex / claude."
    )
    parser.add_argument("--pi-bin", default=os.environ.get("PI_BIN", "pi"))
    parser.add_argument("--codex-bin", default=os.environ.get("CODEX_BIN", "codex"))
    parser.add_argument("--claude-bin", default=os.environ.get("CLAUDE_BIN", "claude"))
    sub = parser.add_subparsers(dest="subcommand", required=True)

    p_list = sub.add_parser("list", help="Probe installed CLI agents and their live models")
    p_list.add_argument("--json", action="store_true", help="Emit JSON")
    p_list.set_defaults(func=cmd_list)

    def add_run_args(p: argparse.ArgumentParser) -> None:
        p.add_argument("--agent", choices=["pi", "codex", "claude"], default=DEFAULT_AGENT)
        p.add_argument("--model", default=None, help="Model ID or alias (default: agent live default)")
        p.add_argument("--provider", default=None, help="Optional provider override (pi/codex)")
        p.add_argument("--effort", default=DEFAULT_EFFORT, help="Reasoning effort (default: high)")
        p.add_argument("--reasoning-summary", default="detailed", help="Codex reasoning summary mode")
        p.add_argument("--cd", default=".", help="Working directory (default: current directory)")
        p.add_argument("--add-dir", action="append", help="Additional read-only reference directory")
        p.add_argument("--output", required=True, help="Output Markdown path")
        grp = p.add_mutually_exclusive_group(required=True)
        grp.add_argument("--prompt", help="Inline prompt string")
        grp.add_argument("--prompt-file", help="Prompt text file path")

    p_rev = sub.add_parser("review", help="Run read-only code/architecture review")
    add_run_args(p_rev)
    p_rev.add_argument("--max-rounds", type=int, default=DEFAULT_MAX_ROUNDS)
    p_rev.set_defaults(func=cmd_review)

    p_bat = sub.add_parser("battle", help="Run cold-read adversarial critique / second opinion")
    add_run_args(p_bat)
    p_bat.add_argument("--no-repo", action="store_true", help="Run in an empty directory without filesystem tools or --add-dir")
    p_bat.set_defaults(func=cmd_battle)

    p_res = sub.add_parser("resume", help="Resume a pi/codex session by UUID (bounded read-only checks)")
    add_run_args(p_res)
    p_res.add_argument("--session-id", required=True)
    p_res.add_argument("--writable", action="store_true")
    p_res.add_argument("--max-rounds", type=int, default=DEFAULT_MAX_ROUNDS)
    p_res.set_defaults(func=cmd_resume)

    p_wt = sub.add_parser("worktree", help="Run collaborator in an isolated detached Git worktree")
    add_run_args(p_wt)
    p_wt.set_defaults(func=cmd_worktree)

    return parser


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()
    try:
        return args.func(args)
    except Exception as exc:  # noqa: BLE001
        print(f"Error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
