"""Unit tests for tools.scratchpad (diff engine, transcript tailer, and HTTP sync API)."""

from __future__ import annotations

import json
import threading
import urllib.request
from pathlib import Path

import pytest

from tools.scratchpad.diff_engine import build_diff_payload, word_diff_segments
from tools.scratchpad.server import create_server, extract_tool_events


@pytest.mark.unit
def test_word_diff_highlights_appended_sentence_in_single_line_json():
    before = '        "note": "Commodity identity CONFIRMED on four lines."'
    after = '        "note": "Commodity identity CONFIRMED on four lines. Two pathways reconcile NI/FIC."'
    segs = word_diff_segments(before, after)
    added = "".join(s["text"] for s in segs if s["op"] == "add")
    deleted = "".join(s["text"] for s in segs if s["op"] == "del")
    assert "Two pathways reconcile NI/FIC." in added
    assert deleted == ""

    payload = build_diff_payload(kind="edit", path="/repo/kaphtor/data/sign_values.json", before=before, after=after)
    assert payload["default_view"] == "word"
    assert payload["stats"]["words_added"] >= 4
    assert payload["stats"]["words_removed"] == 0


@pytest.mark.unit
def test_multiline_edit_defaults_to_unified_diff():
    before = "\n".join(f"line {i}" for i in range(10))
    after = "\n".join(f"line {i}" if i != 5 else "line FIVE" for i in range(10))
    payload = build_diff_payload(kind="edit", path="/repo/kaphtor/tools/example.py", before=before, after=after)
    assert payload["default_view"] == "unified"
    assert payload["stats"]["lines_added"] == 1
    assert payload["stats"]["lines_removed"] == 1
    assert any(r["op"] == "add" and r["text"] == "line FIVE" for r in payload["unified_diff"])
    assert any(r["op"] == "del" and r["text"] == "line 5" for r in payload["unified_diff"])


@pytest.mark.unit
def test_extract_tool_events_parses_edit_and_write():
    line = json.dumps(
        {
            "step_index": 7,
            "created_at": "2026-12-02T12:00:00Z",
            "tool_calls": [
                {
                    "name": "edit_file",
                    "args": {
                        "Path": "/tmp/demo/kaphtor/file.txt",
                        "Target": "hello world",
                        "Replacement": "hello Crete",
                    },
                },
                {
                    "name": "write_file",
                    "args": {
                        "Path": "/tmp/demo/kaphtor/new.md",
                        "Content": "# Title\nbody\n",
                        "Overwrite": False,
                    },
                },
                {
                    "name": "read_file",
                    "args": {"Path": "/tmp/demo/kaphtor/ignored.txt"},
                },
            ],
        }
    )
    events = extract_tool_events(line, "sess-12345678")
    assert len(events) == 2
    assert events[0]["kind"] == "edit"
    assert events[0]["stats"]["words_added"] == 1
    assert events[0]["stats"]["words_removed"] == 1
    assert events[1]["kind"] == "write"
    assert events[1]["summary"] == "created file"


@pytest.mark.unit
def test_server_tails_transcript_and_handles_sync_api(tmp_path: Path):
    brain = tmp_path / "brain"
    log_dir = brain / "conv-abc12345" / ".system_generated" / "logs"
    log_dir.mkdir(parents=True)
    log_file = log_dir / "transcript_full.jsonl"
    log_file.write_text(
        json.dumps(
            {
                "step_index": 1,
                "created_at": "2026-12-02T12:00:00Z",
                "tool_calls": [
                    {
                        "name": "edit_file",
                        "args": {
                            "Path": "/workspace/kaphtor/a.txt",
                            "Target": "alpha",
                            "Replacement": "alpha beta",
                        },
                    }
                ],
            }
        )
        + "\n",
        encoding="utf-8",
    )

    httpd, store = create_server(
        host="127.0.0.1",
        port=0,
        data_dir=tmp_path / "state",
        brain_dir=brain,
        backfill=20,
        start_watcher=False,
    )
    port = httpd.server_address[1]
    thread = threading.Thread(target=httpd.serve_forever, kwargs={"poll_interval": 0.05}, daemon=True)
    thread.start()
    try:
        base = f"http://127.0.0.1:{port}"
        with urllib.request.urlopen(f"{base}/api/state", timeout=2.0) as resp:
            state = json.loads(resp.read().decode("utf-8"))
        assert state["active_session"] == "conv-abc12345"
        assert len(state["events"]) == 1
        assert state["events"][0]["title"] == "a.txt"

        # Append a second edit to the transcript and trigger incremental sync
        with log_file.open("a", encoding="utf-8") as fh:
            fh.write(
                json.dumps(
                    {
                        "step_index": 2,
                        "created_at": "2026-12-02T12:01:00Z",
                        "tool_calls": [
                            {
                                "name": "write_file",
                                "args": {"Path": "/workspace/kaphtor/b.md", "Content": "# Hi\n"},
                            }
                        ],
                    }
                )
                + "\n"
            )
        store.sync_transcripts(initial=False)

        # Push a manual note event via POST /api/event
        req = urllib.request.Request(
            f"{base}/api/event",
            data=json.dumps({"kind": "note", "title": "Check", "after": "All green"}).encode("utf-8"),
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        with urllib.request.urlopen(req, timeout=2.0) as resp:
            created = json.loads(resp.read().decode("utf-8"))
        assert created["ok"] is True

        # Update scratchpad via PUT /api/scratchpad
        req2 = urllib.request.Request(
            f"{base}/api/scratchpad",
            data=json.dumps({"content": "## Live Note", "mode": "append"}).encode("utf-8"),
            headers={"Content-Type": "application/json"},
            method="PUT",
        )
        with urllib.request.urlopen(req2, timeout=2.0) as resp:
            pad = json.loads(resp.read().decode("utf-8"))
        assert "## Live Note" in pad["content"]

        with urllib.request.urlopen(f"{base}/api/state", timeout=2.0) as resp:
            state2 = json.loads(resp.read().decode("utf-8"))
        assert len(state2["events"]) == 3
        assert [e["title"] for e in state2["events"]] == ["a.txt", "b.md", "Check"]

        # Register an agent name for the session and verify existing events are retro-tagged
        req3 = urllib.request.Request(
            f"{base}/api/agent",
            data=json.dumps(
                {"session_id": "conv-abc", "name": "Philologist", "role": "Linear A", "model": "gemini"}
            ).encode("utf-8"),
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        with urllib.request.urlopen(req3, timeout=2.0) as resp:
            reg = json.loads(resp.read().decode("utf-8"))
        assert reg["ok"] is True
        assert reg["agent"]["session_id"] == "conv-abc12345"

        # Push an explicit event from another model/agent and verify its author is preserved
        req4 = urllib.request.Request(
            f"{base}/api/event",
            data=json.dumps(
                {
                    "kind": "note",
                    "title": "Audit",
                    "after": "Verified",
                    "author": "Codex Reviewer",
                    "model": "codex",
                }
            ).encode("utf-8"),
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        with urllib.request.urlopen(req4, timeout=2.0) as resp:
            assert json.loads(resp.read().decode("utf-8"))["ok"] is True

        with urllib.request.urlopen(f"{base}/api/state", timeout=2.0) as resp:
            state3 = json.loads(resp.read().decode("utf-8"))
        by_title = {e["title"]: e for e in state3["events"]}
        assert by_title["a.txt"]["author"] == "Philologist"
        assert by_title["a.txt"]["author_role"] == "Linear A"
        assert by_title["Audit"]["author"] == "Codex Reviewer"
        assert by_title["Audit"]["model"] == "codex"
        assert state3["agents"]["conv-abc12345"]["name"] == "Philologist"
    finally:
        httpd.shutdown()
        httpd.server_close()
