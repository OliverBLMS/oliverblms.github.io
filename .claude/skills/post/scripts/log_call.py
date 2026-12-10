#!/usr/bin/env python3
"""Raw call list for the /post researcher.

As a PreToolUse hook (no arguments; scoped to the researcher in its frontmatter):
  reads the hook JSON from stdin, appends one line per WebSearch/WebFetch call
  to work/.research-calls.jsonl, and denies (exit 2, reason on stderr) a fetch to
  a blocked scholarly library or any call carrying an email pattern.
  A hook bug never stops research: unreadable input is logged and allowed.

As a helper for the brief stage:
  python .claude/skills/post/scripts/log_call.py reset
      delete the staging file before a researcher run
  python .claude/skills/post/scripts/log_call.py collect <slug> <mode>
      append the staging file to work/<slug>/research-calls.jsonl behind a run
      separator line, then delete it. <mode> is brief, redo or add-fact.

Standard library only (Python 3.10+).
"""
from __future__ import annotations

import json
import os
import re
import sys
from datetime import datetime
from pathlib import Path
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parents[4]   # scripts → post → skills → .claude → repo
STAGING = "work/.research-calls.jsonl"

BLOCKED_HOSTS = (
    "scholar.google.com", "jstor.org", "ssrn.com", "dl.acm.org",
    "ieeexplore.ieee.org", "semanticscholar.org",
)
EMAIL = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")
EMAIL_PARAM = re.compile(r"mailto|[?&](?:email|mailto)=", re.I)


def blocked_host(url: str) -> str | None:
    """The blocked library a URL points at, or None."""
    try:
        host = (urlsplit(url).hostname or "").lower()
    except ValueError:
        return None
    for h in BLOCKED_HOSTS:
        if host == h or host.endswith("." + h):
            return h
    return None


def privacy_problem(text: str) -> str | None:
    """Why a query, URL or prompt may not be sent, or None."""
    if EMAIL.search(text or ""):
        return "contains an email address"
    if EMAIL_PARAM.search(text or ""):
        return "contains a mailto or email parameter"
    return None


def screen(tool: str, tin: dict) -> str | None:
    """The reason to deny a call, or None to allow it."""
    for field in ("query", "url", "prompt"):
        why = privacy_problem(str(tin.get(field, "")))
        if why:
            return f"privacy: {field} {why}. Never send an email address or personal information."
    if tool == "WebFetch":
        lib = blocked_host(str(tin.get("url", "")))
        if lib:
            return (f"blocked library ({lib}). Take the DOI or title to OpenAlex, "
                    f"Crossref or arXiv instead.")
    return None


def now() -> str:
    return datetime.now().astimezone().isoformat(timespec="seconds")


def root_dir(data: dict | None = None) -> Path:
    env = os.environ.get("CLAUDE_PROJECT_DIR")
    if env:
        return Path(env)
    if data and data.get("cwd"):
        return Path(data["cwd"])
    return ROOT


def append(path: Path, rec: dict):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a", encoding="utf-8") as f:
        f.write(json.dumps(rec, ensure_ascii=False) + "\n")


def hook():
    raw = sys.stdin.read()
    try:
        data = json.loads(raw)
        tool = data["tool_name"]
        tin = data.get("tool_input") or {}
    except (ValueError, KeyError, TypeError) as e:
        append(root_dir() / STAGING, {"ts": now(), "error": f"unreadable hook input: {e}",
                                      "raw": raw[:500]})
        sys.exit(0)
    rec = {"ts": now(), "tool": tool}
    if tool == "WebSearch":
        rec["query"] = tin.get("query", "")
    else:
        rec["url"] = tin.get("url", "")
        rec["prompt"] = tin.get("prompt", "")
    reason = screen(tool, tin)
    rec["decision"] = "deny" if reason else "allow"
    if reason:
        rec["reason"] = reason
    append(root_dir(data) / STAGING, rec)
    if reason:
        print(f"Denied by the research rules: {reason}", file=sys.stderr)
        sys.exit(2)
    sys.exit(0)


def reset():
    p = ROOT / STAGING
    if p.exists():
        p.unlink()
    print("Staging file cleared.")


def collect(slug: str, mode: str):
    staging = ROOT / STAGING
    target = ROOT / "work" / slug / "research-calls.jsonl"
    if not (ROOT / "work" / slug).is_dir():
        print(f"log_call.py: no work/{slug}/ folder", file=sys.stderr)
        sys.exit(2)
    runs = 0
    if target.exists():
        for line in target.read_text(encoding="utf-8").splitlines():
            try:
                if "run" in json.loads(line):
                    runs += 1
            except ValueError:
                pass
    lines = staging.read_text(encoding="utf-8").splitlines() if staging.exists() else []
    append(target, {"run": runs + 1, "mode": mode, "date": now()[:10]})
    with target.open("a", encoding="utf-8") as f:
        for line in lines:
            if line.strip():
                f.write(line + "\n")
    if staging.exists():
        staging.unlink()
    if lines:
        print(f"Run {runs + 1} ({mode}): {len(lines)} calls added to work/{slug}/research-calls.jsonl.")
    else:
        print(f"Run {runs + 1} ({mode}): no calls recorded. The hook didn't run, "
              f"or the researcher made no web calls.")


def main():
    args = sys.argv[1:]
    if not args:
        hook()
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except AttributeError:
        pass
    if args == ["reset"]:
        reset()
    elif len(args) == 3 and args[0] == "collect" and args[2] in ("brief", "redo", "add-fact"):
        collect(args[1], args[2])
    else:
        print(__doc__, file=sys.stderr)
        sys.exit(2)


if __name__ == "__main__":
    main()
