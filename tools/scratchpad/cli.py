"""CLI launcher and sync client for tools.scratchpad.

Usage:
    python3 -m tools.scratchpad                 # start daemon if needed + open companion window
    python3 -m tools.scratchpad open            # same as above
    python3 -m tools.scratchpad serve           # run server in foreground
    python3 -m tools.scratchpad status          # show daemon health and active session
    python3 -m tools.scratchpad stop            # stop background daemon
    python3 -m tools.scratchpad name NAME       # bind an agent display name to the active (or --session) session
    python3 -m tools.scratchpad note TITLE BODY # push a note card to the live diff feed
    python3 -m tools.scratchpad pad --append T  # append or replace the shared Markdown scratchpad
    python3 -m tools.scratchpad diff PATH --before A --after B
    python3 -m tools.scratchpad git-diff [REPO] # push uncommitted git diffs from REPO into the feed

Attribution: di Mino
"""

from __future__ import annotations

import argparse
import json
import os
import shutil
import signal
import subprocess
import sys
import time
import urllib.error
import urllib.request
import webbrowser
from pathlib import Path

from .server import (
    DEFAULT_BACKFILL,
    DEFAULT_BRAIN_DIR,
    DEFAULT_DATA_DIR,
    DEFAULT_PORT,
    serve_forever,
)


def base_url(host: str, port: int) -> str:
    return f"http://{host}:{port}"


def api_request(url: str, *, method: str = "GET", payload: dict | None = None, timeout: float = 2.0) -> dict:
    data = json.dumps(payload, ensure_ascii=False).encode("utf-8") if payload is not None else None
    headers = {"Content-Type": "application/json; charset=utf-8"} if data is not None else {}
    req = urllib.request.Request(url, data=data, headers=headers, method=method)
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return json.loads(resp.read().decode("utf-8"))


def is_running(host: str, port: int) -> dict | None:
    try:
        return api_request(f"{base_url(host, port)}/api/health", timeout=0.8)
    except (urllib.error.URLError, TimeoutError, OSError, json.JSONDecodeError):
        return None


def ensure_daemon(host: str, port: int, data_dir: Path, brain_dir: Path, backfill: int, session: str) -> dict:
    health = is_running(host, port)
    if health:
        return health
    data_dir.mkdir(parents=True, exist_ok=True)
    log_file = data_dir / "server.log"
    repo_root = Path(__file__).resolve().parents[2]
    cmd = [
        sys.executable,
        "-m",
        "tools.scratchpad",
        "--host",
        host,
        "--port",
        str(port),
        "--data-dir",
        str(data_dir),
        "--brain-dir",
        str(brain_dir),
        "serve",
        "--backfill",
        str(backfill),
        "--session",
        session,
    ]
    with log_file.open("ab") as lf:
        subprocess.Popen(
            cmd,
            cwd=str(repo_root),
            stdin=subprocess.DEVNULL,
            stdout=lf,
            stderr=lf,
            start_new_session=True,
        )
    for _ in range(80):
        time.sleep(0.1)
        health = is_running(host, port)
        if health:
            return health
    raise RuntimeError(f"scratchpad server failed to start on {base_url(host, port)}; see {log_file}")


def open_companion_window(url: str, *, browser_only: bool = False) -> str:
    """Open URL as a frameless Chrome/Chromium --app window on macOS/Linux, else default browser."""
    if not browser_only:
        chrome_candidates = [
            "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
            "/Applications/Chromium.app/Contents/MacOS/Chromium",
            "/Applications/Brave Browser.app/Contents/MacOS/Brave Browser",
            shutil.which("google-chrome") or "",
            shutil.which("chromium") or "",
        ]
        for exe in chrome_candidates:
            if exe and Path(exe).exists():
                subprocess.Popen(
                    [
                        exe,
                        f"--app={url}",
                        "--window-size=640,980",
                    ],
                    stdin=subprocess.DEVNULL,
                    stdout=subprocess.DEVNULL,
                    stderr=subprocess.DEVNULL,
                    start_new_session=True,
                )
                return f"app:{Path(exe).name}"
    webbrowser.open(url)
    return "browser"


def stop_daemon(host: str, port: int, data_dir: Path) -> int:
    pid: int | None = None
    health = is_running(host, port)
    if health and isinstance(health.get("pid"), int):
        pid = health["pid"]
    else:
        pid_file = data_dir / "server.pid"
        if pid_file.exists():
            try:
                pid = int(pid_file.read_text(encoding="utf-8").strip())
            except ValueError:
                pid = None
    if pid is None:
        print("scratchpad server is not running")
        return 0
    try:
        os.kill(pid, signal.SIGTERM)
    except ProcessLookupError:
        print("scratchpad server is not running")
        return 0
    for _ in range(20):
        time.sleep(0.1)
        if not is_running(host, port):
            print(f"stopped scratchpad server (pid {pid})")
            return 0
    print(f"sent SIGTERM to pid {pid}")
    return 0


def push_git_diff(
    repo: Path,
    host: str,
    port: int,
    *,
    author: str = "",
    role: str = "",
    model: str = "",
    session_id: str = "",
) -> int:
    """Push current uncommitted tracked diffs in `repo` into the live scratchpad feed."""
    res = subprocess.run(
        ["git", "-C", str(repo), "status", "--porcelain"],
        capture_output=True,
        text=True,
        check=False,
    )
    if res.returncode != 0:
        print(res.stderr.strip() or f"not a git repository: {repo}", file=sys.stderr)
        return 1
    pushed = 0
    for line in res.stdout.splitlines():
        if len(line) < 4:
            continue
        status = line[:2]
        rel = line[3:].strip().strip('"')
        full = (repo / rel).resolve()
        if not full.is_file():
            continue
        if status == "??":
            before = ""
            kind = "write"
        else:
            head_show = subprocess.run(
                ["git", "-C", str(repo), "show", f"HEAD:{rel}"],
                capture_output=True,
                text=True,
                check=False,
            )
            before = head_show.stdout if head_show.returncode == 0 else ""
            kind = "edit" if before else "write"
        try:
            after = full.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            continue
        if before == after:
            continue
        api_request(
            f"{base_url(host, port)}/api/event",
            method="POST",
            payload={
                "kind": kind,
                "path": str(full),
                "before": before,
                "after": after,
                "summary": f"git working tree ({status.strip()})",
                "source": "git-diff",
                "author": author,
                "author_role": role,
                "model": model,
                "session_id": session_id,
            },
        )
        pushed += 1
    print(f"pushed {pushed} file diff(s) from {repo}")
    return 0


def build_parser() -> argparse.ArgumentParser:
    ap = argparse.ArgumentParser(prog="scratchpad", description="Live side-by-side diff & scratchpad companion")
    ap.add_argument("--host", default="127.0.0.1")
    ap.add_argument("--port", type=int, default=int(os.environ.get("SCRATCHPAD_PORT", DEFAULT_PORT)))
    ap.add_argument("--data-dir", type=Path, default=DEFAULT_DATA_DIR)
    ap.add_argument("--brain-dir", type=Path, default=DEFAULT_BRAIN_DIR)
    ap.add_argument(
        "--agent",
        default=os.environ.get("SCRATCHPAD_AGENT", ""),
        help="Display name for agent authorship (default: $SCRATCHPAD_AGENT)",
    )
    ap.add_argument(
        "--role",
        default=os.environ.get("SCRATCHPAD_ROLE", ""),
        help="Optional agent role label (default: $SCRATCHPAD_ROLE)",
    )
    ap.add_argument(
        "--model",
        default=os.environ.get("SCRATCHPAD_MODEL", ""),
        help="Optional model identifier, e.g. gemini, claude, codex (default: $SCRATCHPAD_MODEL)",
    )
    sub = ap.add_subparsers(dest="cmd")

    p_open = sub.add_parser("open", help="Start background daemon if needed and open the companion window")
    p_open.add_argument("--browser", action="store_true", help="Open in default browser tab instead of --app window")
    p_open.add_argument("--no-open", action="store_true", help="Only ensure daemon is running; print URL")
    p_open.add_argument("--backfill", type=int, default=DEFAULT_BACKFILL)
    p_open.add_argument("--session", default="auto")

    p_serve = sub.add_parser("serve", help="Run the server in the foreground")
    p_serve.add_argument("--backfill", type=int, default=DEFAULT_BACKFILL)
    p_serve.add_argument("--session", default="auto")

    sub.add_parser("status", help="Check daemon status")
    sub.add_parser("stop", help="Stop background daemon")

    p_name = sub.add_parser("name", help="Name the current or specified agent session for authorship badges")
    p_name.add_argument("name", help="Display name (e.g. 'Philologist', 'Deck Builder', 'Codex Reviewer')")
    p_name.add_argument("--session", default=os.environ.get("SCRATCHPAD_SESSION", ""), help="Session ID or prefix")
    p_name.add_argument("--role", dest="agent_role", default="", help="Optional role label")
    p_name.add_argument("--model", dest="agent_model", default="", help="Optional model name")
    p_name.add_argument("--color", default="", help="Optional CSS hex color for the author badge")

    p_note = sub.add_parser("note", help="Push a Markdown note card to the live feed")
    p_note.add_argument("title")
    p_note.add_argument("body", nargs="?", default="", help="Markdown body (reads stdin if omitted)")
    p_note.add_argument("--path", default="", help="Optional associated file path")
    p_note.add_argument("--session", default=os.environ.get("SCRATCHPAD_SESSION", ""), help="Optional session ID")

    p_pad = sub.add_parser("pad", help="Read, replace, or append to the shared Markdown scratchpad")
    mode = p_pad.add_mutually_exclusive_group()
    mode.add_argument("--append", metavar="TEXT", help="Append TEXT to scratchpad.md")
    mode.add_argument("--set", metavar="TEXT", help="Replace scratchpad.md with TEXT")

    p_diff = sub.add_parser("diff", help="Push an explicit before/after diff card")
    p_diff.add_argument("path")
    p_diff.add_argument("--before", default="")
    p_diff.add_argument("--after", default="")
    p_diff.add_argument("--summary", default="")
    p_diff.add_argument("--session", default=os.environ.get("SCRATCHPAD_SESSION", ""), help="Optional session ID")

    p_git = sub.add_parser("git-diff", help="Push current uncommitted git diffs from a repository")
    p_git.add_argument("repo", nargs="?", default=".", help="Path to git repository (default: .)")
    p_git.add_argument("--session", default=os.environ.get("SCRATCHPAD_SESSION", ""), help="Optional session ID")

    return ap


def main(argv: list[str] | None = None) -> int:
    ap = build_parser()
    args = ap.parse_args(argv)
    cmd = args.cmd or "open"

    if cmd == "serve":
        return serve_forever(args)

    if cmd == "status":
        health = is_running(args.host, args.port)
        if not health:
            print(f"stopped ({base_url(args.host, args.port)})")
            return 1
        print(
            f"running on {base_url(args.host, args.port)} "
            f"(pid={health.get('pid')}, session={health.get('active_session') or 'none'})"
        )
        return 0

    if cmd == "stop":
        return stop_daemon(args.host, args.port, args.data_dir)

    if cmd == "open":
        backfill = getattr(args, "backfill", DEFAULT_BACKFILL)
        session = getattr(args, "session", "auto")
        ensure_daemon(args.host, args.port, args.data_dir, args.brain_dir, backfill, session)
        url = base_url(args.host, args.port)
        if not getattr(args, "no_open", False):
            opened = open_companion_window(url, browser_only=getattr(args, "browser", False))
            print(f"opened {url} ({opened})")
        else:
            print(url)
        return 0

    # Sync commands auto-start daemon if needed
    ensure_daemon(args.host, args.port, args.data_dir, args.brain_dir, DEFAULT_BACKFILL, "auto")
    url = base_url(args.host, args.port)

    if cmd == "name":
        res = api_request(
            f"{url}/api/agent",
            method="POST",
            payload={
                "name": args.name,
                "session_id": args.session,
                "role": args.agent_role or args.role,
                "model": args.agent_model or args.model,
                "color": args.color,
            },
        )
        ag = res["agent"]
        print(f"named session {ag['session_id'][:8]} as {ag['name']}" + (f" ({ag['role']})" if ag.get("role") else ""))
        return 0

    if cmd == "note":
        body = args.body if args.body else sys.stdin.read()
        res = api_request(
            f"{url}/api/event",
            method="POST",
            payload={
                "kind": "note",
                "title": args.title,
                "after": body,
                "path": args.path,
                "source": "cli",
                "author": args.agent,
                "author_role": args.role,
                "model": args.model,
                "session_id": args.session,
            },
        )
        print(f"synced note {res['event']['id']}: {args.title}")
        return 0

    if cmd == "pad":
        if args.append is not None:
            api_request(
                f"{url}/api/scratchpad",
                method="PUT",
                payload={"content": args.append, "mode": "append", "author": args.agent},
            )
            print("appended to scratchpad")
        elif args.set is not None:
            api_request(
                f"{url}/api/scratchpad",
                method="PUT",
                payload={"content": args.set, "mode": "replace", "author": args.agent},
            )
            print("updated scratchpad")
        else:
            res = api_request(f"{url}/api/scratchpad")
            print(res.get("content", ""), end="")
        return 0

    if cmd == "diff":
        res = api_request(
            f"{url}/api/event",
            method="POST",
            payload={
                "kind": "edit" if args.before else "write",
                "path": str(Path(args.path).resolve()),
                "before": args.before,
                "after": args.after,
                "summary": args.summary,
                "source": "cli",
                "author": args.agent,
                "author_role": args.role,
                "model": args.model,
                "session_id": args.session,
            },
        )
        print(f"synced diff {res['event']['id']}: {args.path}")
        return 0

    if cmd == "git-diff":
        return push_git_diff(
            Path(args.repo).resolve(),
            args.host,
            args.port,
            author=args.agent,
            role=args.role,
            model=args.model,
            session_id=args.session,
        )

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
