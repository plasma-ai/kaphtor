"""Live side-by-side diff & scratchpad server for terminal agents.

Zero external dependencies (Python 3 stdlib only):
- Automatically tails active agent transcript JSONL logs (`transcript_full.jsonl`)
  for every `edit_file` and `write_file` call across any path on disk.
- Accepts explicit agent/CLI sync via HTTP (`POST /api/event`, `PUT /api/scratchpad`)
  and watches the local `scratchpad.md` file for two-way live edits.
- Pushes updates instantly to companion windows via Server-Sent Events (SSE).

Attribution: di Mino
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import queue
import signal
import threading
import time
from datetime import UTC, datetime
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlparse

from .diff_engine import build_diff_payload

APP_DIR = Path(__file__).resolve().parent
DEFAULT_DATA_DIR = Path(
    os.environ.get("XDG_STATE_HOME", str(Path.home() / ".local" / "state"))
) / "kaphtor-scratchpad"
DEFAULT_BRAIN_DIR = Path(
    os.environ.get("SCRATCHPAD_BRAIN_DIR", str(Path.home() / ".gemini" / "antigravity-cli" / "brain"))
)
DEFAULT_PORT = 4317
DEFAULT_BACKFILL = 40
INITIAL_TAIL_BYTES = 4_000_000
MAX_EVENTS = 250


def utc_now_iso() -> str:
    return datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ")


def extract_tool_events(raw_line: str, session_id: str) -> list[dict]:
    """Parse one `transcript_full.jsonl` line into normalized diff events."""
    raw_line = raw_line.strip()
    if not raw_line:
        return []
    try:
        record = json.loads(raw_line)
    except json.JSONDecodeError:
        return []

    tool_calls = record.get("tool_calls")
    if not isinstance(tool_calls, list) or not tool_calls:
        return []

    created_at = record.get("created_at") or utc_now_iso()
    step_index = record.get("step_index", 0)
    model = str(record.get("model") or "")
    out: list[dict] = []

    for tc_idx, tc in enumerate(tool_calls):
        name = tc.get("name")
        args = tc.get("args") or {}
        if name not in ("edit_file", "write_file") or not isinstance(args, dict):
            continue
        path = str(args.get("Path") or "")
        if not path:
            continue
        sig = f"{session_id}:{step_index}:{tc_idx}:{name}:{path}"
        ev_id = "ag-" + hashlib.sha1(sig.encode("utf-8")).hexdigest()[:12]

        if name == "edit_file":
            out.append(
                build_diff_payload(
                    kind="edit",
                    path=path,
                    before=str(args.get("Target") or ""),
                    after=str(args.get("Replacement") or ""),
                    timestamp=created_at,
                    source="transcript",
                    event_id=ev_id,
                    session_id=session_id,
                    model=model,
                )
            )
        elif name == "write_file":
            content = str(args.get("Content") or "")
            is_append = bool(args.get("Append"))
            is_overwrite = bool(args.get("Overwrite"))
            kind = "append" if is_append else "write"
            summary = "appended" if is_append else ("overwrote file" if is_overwrite else "created file")
            out.append(
                build_diff_payload(
                    kind=kind,
                    path=path,
                    before="",
                    after=content,
                    summary=summary,
                    timestamp=created_at,
                    source="transcript",
                    event_id=ev_id,
                    session_id=session_id,
                    model=model,
                )
            )
    return out


class EventBroker:
    """Thread-safe Server-Sent Events broadcaster."""

    def __init__(self) -> None:
        self._lock = threading.Lock()
        self._clients: set[queue.Queue[str]] = set()

    def subscribe(self) -> queue.Queue[str]:
        q: queue.Queue[str] = queue.Queue(maxsize=200)
        with self._lock:
            self._clients.add(q)
        return q

    def unsubscribe(self, q: queue.Queue[str]) -> None:
        with self._lock:
            self._clients.discard(q)

    def publish(self, event_type: str, payload: dict) -> None:
        frame = f"event: {event_type}\ndata: {json.dumps(payload, ensure_ascii=False)}\n\n"
        with self._lock:
            dead: list[queue.Queue[str]] = []
            for q in self._clients:
                try:
                    q.put_nowait(frame)
                except queue.Full:
                    dead.append(q)
            for q in dead:
                self._clients.discard(q)


class ScratchpadStore:
    """In-memory + JSONL event store, scratchpad.md sync, and transcript tailer."""

    def __init__(
        self,
        data_dir: Path = DEFAULT_DATA_DIR,
        brain_dir: Path = DEFAULT_BRAIN_DIR,
        backfill: int = DEFAULT_BACKFILL,
        session_mode: str = "auto",
    ) -> None:
        self.data_dir = Path(data_dir)
        self.data_dir.mkdir(parents=True, exist_ok=True)
        self.brain_dir = Path(brain_dir)
        self.backfill = backfill
        self.events_file = self.data_dir / "events.jsonl"
        self.scratchpad_file = self.data_dir / "scratchpad.md"
        self.agents_file = self.data_dir / "agents.json"
        self.broker = EventBroker()

        self._lock = threading.Lock()
        self._events: list[dict] = []
        self._seen_ids: set[str] = set()
        self._agents: dict[str, dict] = {}
        self._session_mode = session_mode
        self._active_session: str = ""
        self._file_offsets: dict[str, int] = {}
        self._scratchpad_mtime: float = 0.0
        self._stop = threading.Event()
        self._thread: threading.Thread | None = None

        self._load_agents()
        self._init_scratchpad_file()
        self._load_manual_events()
        self.sync_transcripts(initial=True)

    def _load_agents(self) -> None:
        if not self.agents_file.exists():
            return
        try:
            data = json.loads(self.agents_file.read_text(encoding="utf-8"))
            if isinstance(data, dict):
                self._agents = {str(k): v for k, v in data.items() if isinstance(v, dict)}
        except (OSError, json.JSONDecodeError):
            pass

    def _save_agents(self) -> None:
        with self._lock:
            snap = dict(self._agents)
        self.agents_file.write_text(json.dumps(snap, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    def _resolve_session_id(self, requested: str) -> str:
        """Resolve an exact session id, an 8-char prefix, or default to the active session."""
        req = (requested or "").strip()
        sessions = self.list_sessions()
        if not req:
            return self._active_session or (sessions[0]["id"] if sessions else "default")
        for s in sessions:
            if s["id"] == req or s["id"].startswith(req):
                return s["id"]
        return req

    def register_agent(
        self,
        *,
        name: str,
        session_id: str = "",
        role: str = "",
        model: str = "",
        color: str = "",
    ) -> dict:
        """Bind a human-readable agent name and optional role/model to a session and retro-tag its events."""
        clean_name = name.strip()
        if not clean_name:
            raise ValueError("agent name must be non-empty")
        resolved = self._resolve_session_id(session_id)
        entry = {
            "session_id": resolved,
            "name": clean_name,
            "role": role.strip(),
            "model": model.strip(),
            "color": color.strip(),
            "updated_at": utc_now_iso(),
        }
        with self._lock:
            self._agents[resolved] = entry
            for ev in self._events:
                if ev.get("session_id") == resolved and not ev.get("author_explicit"):
                    ev["author"] = clean_name
                    ev["author_role"] = entry["role"]
                    if entry["model"] and not ev.get("model"):
                        ev["model"] = entry["model"]
            agents_snap = dict(self._agents)
        self._save_agents()
        self.broker.publish("agents", {"agents": agents_snap, "updated": entry})
        return entry

    def _apply_agent_identity(self, ev: dict) -> None:
        """Fill in author/author_role/model from the session registry when not explicitly set on the event."""
        if ev.get("author"):
            return
        sid = ev.get("session_id") or ""
        info = self._agents.get(sid)
        if info:
            ev["author"] = info.get("name", "")
            ev["author_role"] = info.get("role", "")
            if info.get("model") and not ev.get("model"):
                ev["model"] = info["model"]

    def _init_scratchpad_file(self) -> None:
        if not self.scratchpad_file.exists():
            self.scratchpad_file.write_text(
                "# Agent Scratchpad\n\n"
                "Two-way synced Markdown notes between you and your terminal agent.\n"
                "- Edit here or let the agent sync via `scratchpad pad --append \"...\"`.\n"
                "- Switch to **Diffs** to watch every file edit live with word-level highlights.\n",
                encoding="utf-8",
            )
        self._scratchpad_mtime = self.scratchpad_file.stat().st_mtime

    def _load_manual_events(self) -> None:
        if not self.events_file.exists():
            return
        rows: list[dict] = []
        for line in self.events_file.read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if not line:
                continue
            try:
                ev = json.loads(line)
                if ev.get("id"):
                    rows.append(ev)
            except json.JSONDecodeError:
                continue
        with self._lock:
            for ev in rows[-MAX_EVENTS:]:
                if ev["id"] not in self._seen_ids:
                    self._seen_ids.add(ev["id"])
                    self._events.append(ev)

    def list_sessions(self) -> list[dict]:
        """Return available transcript sessions sorted by most recently modified."""
        if not self.brain_dir.exists():
            return []
        found: list[tuple[float, str, Path]] = []
        for log_path in self.brain_dir.glob("*/.system_generated/logs/transcript_full.jsonl"):
            try:
                st = log_path.stat()
            except OSError:
                continue
            conv_id = log_path.parents[2].name
            found.append((st.st_mtime, conv_id, log_path))
        found.sort(key=lambda x: x[0], reverse=True)
        return [
            {
                "id": cid,
                "short_id": cid[:8],
                "agent": self._agents.get(cid, {}).get("name", ""),
                "role": self._agents.get(cid, {}).get("role", ""),
                "updated_at": datetime.fromtimestamp(mtime, UTC).strftime("%Y-%m-%dT%H:%M:%SZ"),
                "path": str(lp),
            }
            for mtime, cid, lp in found[:15]
        ]

    def _target_session_logs(self) -> list[tuple[str, Path]]:
        sessions = self.list_sessions()
        if not sessions:
            return []
        with self._lock:
            mode = self._session_mode
        if mode != "auto":
            for s in sessions:
                if s["id"] == mode:
                    return [(s["id"], Path(s["path"]))]
            direct = self.brain_dir / mode / ".system_generated" / "logs" / "transcript_full.jsonl"
            if direct.exists():
                return [(mode, direct)]
        # Auto mode tails the 5 most recently active sessions so edits in any open terminal appear live.
        return [(s["id"], Path(s["path"])) for s in sessions[:5]]

    def _append_event(self, ev: dict, *, persist: bool = False, broadcast: bool = True) -> bool:
        ev_id = ev.get("id") or (
            "ev-" + hashlib.sha1(f"{time.time_ns()}:{ev.get('path')}".encode()).hexdigest()[:12]
        )
        ev["id"] = ev_id
        with self._lock:
            if ev_id in self._seen_ids:
                return False
            self._apply_agent_identity(ev)
            self._seen_ids.add(ev_id)
            self._events.append(ev)
            self._events.sort(key=lambda e: e.get("timestamp") or "")
            if len(self._events) > MAX_EVENTS:
                dropped = self._events[:-MAX_EVENTS]
                self._events = self._events[-MAX_EVENTS:]
                for d in dropped:
                    self._seen_ids.discard(d["id"])
        if persist:
            with self.events_file.open("a", encoding="utf-8") as fh:
                fh.write(json.dumps(ev, ensure_ascii=False) + "\n")
        if broadcast:
            self.broker.publish("event", ev)
        return True

    def sync_transcripts(self, initial: bool = False) -> None:
        """Read any newly appended edit_file/write_file tool calls from active transcripts."""
        targets = self._target_session_logs()
        if not targets:
            return
        primary_id = targets[0][0]
        with self._lock:
            self._active_session = primary_id

        initial_batch: list[dict] = []
        for session_id, log_path in targets:
            key = str(log_path)
            try:
                size = log_path.stat().st_size
            except OSError:
                continue

            offset = self._file_offsets.get(key)
            if offset is None or offset > size:
                collected: list[dict] = []
                try:
                    with log_path.open("rb") as fh:
                        if size > INITIAL_TAIL_BYTES:
                            fh.seek(size - INITIAL_TAIL_BYTES)
                            fh.readline()  # align to next full JSONL line
                        for raw in fh:
                            if b'"edit_file"' not in raw and b'"write_file"' not in raw:
                                continue
                            collected.extend(extract_tool_events(raw.decode("utf-8", errors="replace"), session_id))
                        self._file_offsets[key] = fh.tell()
                except OSError:
                    continue
                initial_batch.extend(collected[-self.backfill :])
                continue

            if size == offset:
                continue

            try:
                with log_path.open("rb") as fh:
                    fh.seek(offset)
                    data = fh.read()
                    last_nl = data.rfind(b"\n")
                    if last_nl == -1:
                        continue
                    chunk = data[: last_nl + 1]
                    self._file_offsets[key] = offset + len(chunk)
            except OSError:
                continue

            for raw in chunk.splitlines():
                if b'"edit_file"' not in raw and b'"write_file"' not in raw:
                    continue
                for ev in extract_tool_events(raw.decode("utf-8", errors="replace"), session_id):
                    self._append_event(ev, persist=False, broadcast=True)

        if initial_batch:
            initial_batch.sort(key=lambda e: e.get("timestamp") or "")
            for ev in initial_batch[-self.backfill :]:
                self._append_event(ev, persist=False, broadcast=not initial)

    def sync_scratchpad_disk(self) -> None:
        try:
            mtime = self.scratchpad_file.stat().st_mtime
        except OSError:
            return
        if mtime != self._scratchpad_mtime:
            self._scratchpad_mtime = mtime
            self.broker.publish("scratchpad", {"content": self.get_scratchpad(), "updated_at": utc_now_iso()})

    def start_watcher(self, interval: float = 0.5) -> None:
        if self._thread and self._thread.is_alive():
            return

        def loop() -> None:
            last_ping = time.monotonic()
            while not self._stop.is_set():
                try:
                    self.sync_transcripts(initial=False)
                    self.sync_scratchpad_disk()
                    now = time.monotonic()
                    if now - last_ping >= 20.0:
                        self.broker.publish("ping", {"ts": utc_now_iso()})
                        last_ping = now
                except (OSError, ValueError) as exc:
                    if os.environ.get("SCRATCHPAD_DEBUG"):
                        print(f"scratchpad watcher error: {exc}", flush=True)
                self._stop.wait(interval)

        self._thread = threading.Thread(target=loop, name="scratchpad-watcher", daemon=True)
        self._thread.start()

    def stop_watcher(self) -> None:
        self._stop.set()
        if self._thread and self._thread.is_alive():
            self._thread.join(timeout=2.0)

    def get_scratchpad(self) -> str:
        try:
            return self.scratchpad_file.read_text(encoding="utf-8")
        except OSError:
            return ""

    def set_scratchpad(self, content: str, mode: str = "replace", author: str = "") -> str:
        if mode == "append":
            existing = self.get_scratchpad()
            sep = "" if (not existing or existing.endswith("\n\n")) else ("\n" if existing.endswith("\n") else "\n\n")
            new_content = existing + sep + content
        else:
            new_content = content
        self.scratchpad_file.write_text(new_content, encoding="utf-8")
        self._scratchpad_mtime = self.scratchpad_file.stat().st_mtime
        self.broker.publish(
            "scratchpad",
            {"content": new_content, "updated_at": utc_now_iso(), "author": author.strip()},
        )
        return new_content

    def push_manual_event(self, payload: dict) -> dict:
        kind = str(payload.get("kind") or ("note" if not payload.get("path") else "edit"))
        req_sid = str(payload.get("session_id") or "")
        sid = self._resolve_session_id(req_sid) if req_sid else self._active_session
        author = str(payload.get("author") or "").strip()
        author_role = str(payload.get("author_role") or "").strip()
        model = str(payload.get("model") or "").strip()
        ev = build_diff_payload(
            kind=kind,
            path=str(payload.get("path") or ""),
            before=str(payload.get("before") or ""),
            after=str(payload.get("after") or payload.get("body") or ""),
            title=str(payload.get("title") or ""),
            summary=str(payload.get("summary") or ""),
            timestamp=str(payload.get("timestamp") or utc_now_iso()),
            source=str(payload.get("source") or "sync"),
            event_id=str(payload.get("id") or ""),
            session_id=sid,
            author=author,
            author_role=author_role,
            model=model,
        )
        if author:
            ev["author_explicit"] = True
        self._append_event(ev, persist=True, broadcast=True)
        return ev

    def set_session(self, session_id: str) -> dict:
        with self._lock:
            self._session_mode = session_id or "auto"
            manual = [e for e in self._events if e.get("source") != "transcript"]
            self._events = manual
            self._seen_ids = {e["id"] for e in manual}
            self._file_offsets.clear()
            self._active_session = ""
        self.sync_transcripts(initial=True)
        state = self.get_state()
        self.broker.publish("reload", {"session_id": state["active_session"], "mode": state["session_mode"]})
        return state

    def clear_events(self, clear_manual_disk: bool = False) -> None:
        with self._lock:
            self._events.clear()
            self._seen_ids.clear()
        if clear_manual_disk and self.events_file.exists():
            self.events_file.write_text("", encoding="utf-8")
        self.broker.publish("clear", {"ts": utc_now_iso()})

    def get_state(self) -> dict:
        with self._lock:
            events = list(self._events)
            active_session = self._active_session
            session_mode = self._session_mode
            agents = dict(self._agents)
        return {
            "active_session": active_session,
            "session_mode": session_mode,
            "sessions": self.list_sessions(),
            "agents": agents,
            "events": events,
            "scratchpad": self.get_scratchpad(),
            "scratchpad_path": str(self.scratchpad_file),
        }


def make_handler(store: ScratchpadStore, ui_path: Path):
    class Handler(BaseHTTPRequestHandler):
        protocol_version = "HTTP/1.1"

        def log_message(self, fmt: str, *args) -> None:
            if os.environ.get("SCRATCHPAD_DEBUG"):
                super().log_message(fmt, *args)

        def _send_json(self, data: dict, status: int = HTTPStatus.OK) -> None:
            body = json.dumps(data, ensure_ascii=False).encode("utf-8")
            self.send_response(status)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            self.wfile.write(body)

        def _read_json(self) -> dict:
            length = int(self.headers.get("Content-Length", "0") or "0")
            raw = self.rfile.read(length) if length > 0 else b"{}"
            return json.loads(raw.decode("utf-8"))

        def do_GET(self) -> None:
            route = urlparse(self.path).path

            if route in ("/", "/index.html"):
                body = ui_path.read_bytes()
                self.send_response(HTTPStatus.OK)
                self.send_header("Content-Type", "text/html; charset=utf-8")
                self.send_header("Content-Length", str(len(body)))
                self.send_header("Cache-Control", "no-store")
                self.end_headers()
                self.wfile.write(body)
                return

            if route == "/api/health":
                self._send_json({"ok": True, "pid": os.getpid(), "active_session": store._active_session})
                return

            if route == "/api/state":
                self._send_json(store.get_state())
                return

            if route == "/api/scratchpad":
                self._send_json({"content": store.get_scratchpad(), "path": str(store.scratchpad_file)})
                return

            if route == "/api/stream":
                self.send_response(HTTPStatus.OK)
                self.send_header("Content-Type", "text/event-stream; charset=utf-8")
                self.send_header("Cache-Control", "no-cache")
                self.send_header("Connection", "keep-alive")
                self.end_headers()
                q = store.broker.subscribe()
                try:
                    hello = f"event: hello\ndata: {json.dumps({'ts': utc_now_iso()})}\n\n"
                    self.wfile.write(hello.encode("utf-8"))
                    self.wfile.flush()
                    while True:
                        try:
                            frame = q.get(timeout=25.0)
                        except queue.Empty:
                            frame = ": keepalive\n\n"
                        self.wfile.write(frame.encode("utf-8"))
                        self.wfile.flush()
                except (BrokenPipeError, ConnectionResetError, OSError):
                    pass
                finally:
                    store.broker.unsubscribe(q)
                return

            self._send_json({"error": "not found"}, HTTPStatus.NOT_FOUND)

        def do_POST(self) -> None:
            route = urlparse(self.path).path
            try:
                body = self._read_json()
            except json.JSONDecodeError as exc:
                self._send_json({"error": f"invalid JSON: {exc}"}, HTTPStatus.BAD_REQUEST)
                return

            if route == "/api/event":
                ev = store.push_manual_event(body)
                self._send_json({"ok": True, "event": ev}, HTTPStatus.CREATED)
                return

            if route == "/api/agent":
                try:
                    entry = store.register_agent(
                        name=str(body.get("name") or ""),
                        session_id=str(body.get("session_id") or ""),
                        role=str(body.get("role") or ""),
                        model=str(body.get("model") or ""),
                        color=str(body.get("color") or ""),
                    )
                except ValueError as exc:
                    self._send_json({"error": str(exc)}, HTTPStatus.BAD_REQUEST)
                    return
                self._send_json({"ok": True, "agent": entry})
                return

            if route == "/api/session":
                session_id = str(body.get("session_id") or "auto")
                state = store.set_session(session_id)
                self._send_json({"ok": True, "active_session": state["active_session"], "mode": state["session_mode"]})
                return

            if route == "/api/clear":
                store.clear_events(clear_manual_disk=bool(body.get("clear_disk")))
                self._send_json({"ok": True})
                return

            self._send_json({"error": "not found"}, HTTPStatus.NOT_FOUND)

        def do_PUT(self) -> None:
            if urlparse(self.path).path != "/api/scratchpad":
                self._send_json({"error": "not found"}, HTTPStatus.NOT_FOUND)
                return
            try:
                body = self._read_json()
            except json.JSONDecodeError as exc:
                self._send_json({"error": f"invalid JSON: {exc}"}, HTTPStatus.BAD_REQUEST)
                return
            content = str(body.get("content", ""))
            mode = str(body.get("mode") or "replace")
            author = str(body.get("author") or "")
            updated = store.set_scratchpad(content, mode=mode, author=author)
            self._send_json({"ok": True, "content": updated, "path": str(store.scratchpad_file)})

    return Handler


def create_server(
    *,
    host: str = "127.0.0.1",
    port: int = DEFAULT_PORT,
    data_dir: Path = DEFAULT_DATA_DIR,
    brain_dir: Path = DEFAULT_BRAIN_DIR,
    backfill: int = DEFAULT_BACKFILL,
    session_mode: str = "auto",
    start_watcher: bool = True,
) -> tuple[ThreadingHTTPServer, ScratchpadStore]:
    store = ScratchpadStore(
        data_dir=data_dir,
        brain_dir=brain_dir,
        backfill=backfill,
        session_mode=session_mode,
    )
    if start_watcher:
        store.start_watcher()
    ui_path = APP_DIR / "ui.html"
    handler_cls = make_handler(store, ui_path)

    class ReusableThreadingHTTPServer(ThreadingHTTPServer):
        allow_reuse_address = True
        daemon_threads = True

    httpd = ReusableThreadingHTTPServer((host, port), handler_cls)
    return httpd, store


def serve_forever(args: argparse.Namespace) -> int:
    httpd, store = create_server(
        host=args.host,
        port=args.port,
        data_dir=args.data_dir,
        brain_dir=args.brain_dir,
        backfill=args.backfill,
        session_mode=args.session,
    )
    pid_file = args.data_dir / "server.pid"
    pid_file.write_text(str(os.getpid()), encoding="utf-8")

    def shutdown_handler(*_args) -> None:
        threading.Thread(target=httpd.shutdown, daemon=True).start()

    signal.signal(signal.SIGTERM, shutdown_handler)
    signal.signal(signal.SIGINT, shutdown_handler)

    print(f"kaphtor scratchpad listening on http://{args.host}:{args.port} (session={args.session})", flush=True)
    try:
        httpd.serve_forever(poll_interval=0.25)
    finally:
        store.stop_watcher()
        httpd.server_close()
        try:
            if pid_file.exists() and pid_file.read_text(encoding="utf-8").strip() == str(os.getpid()):
                pid_file.unlink()
        except OSError:
            pass
    return 0
