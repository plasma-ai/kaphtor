# tools/scratchpad

A zero-dependency, side-by-side live diff feed and shared Markdown scratchpad built to sit beside your terminal while an agent edits files.

## Features

- **Automatic live diff stream:** Tails active agent transcript JSONL logs (`transcript_full.jsonl`) in real time and renders every `edit_file` and `write_file` call across any file on disk (inside or outside Git repositories).
- **Word-level + unified diffs:** Single-line JSON and prose edits default to Unicode-aware word-level diffs (folding long unchanged stretches into expandable chips so added/deleted words stand out immediately); multi-line code edits default to unified diffs. Every card can toggle between both views.
- **Two-way shared Markdown scratchpad:** Persisted at `$XDG_STATE_HOME/kaphtor-scratchpad/scratchpad.md` (default `~/.local/state/kaphtor-scratchpad/scratchpad.md`), editable in the companion window (Edit / Preview / Split) and writable by any agent or script with instant Server-Sent Events (SSE) push.
- **Explicit sync CLI & HTTP API:** Any agent or workflow (not only transcript-watched sessions) can push notes, explicit diffs, or Git working-tree diffs directly into the live feed.
- **Zero external dependencies:** Pure Python 3 stdlib server (`ThreadingHTTPServer`, `difflib`, SSE) and offline single-file HTML/CSS/JS UI—cleanly extractable as a standalone open-source tool.

## Quick Start

```bash
# Start background server (port 4317) and open a frameless Chrome --app companion window
uv run --no-sync python -m tools.scratchpad

# Or run in the foreground
uv run --no-sync python -m tools.scratchpad serve

# Check status or stop the background server
uv run --no-sync python -m tools.scratchpad status
uv run --no-sync python -m tools.scratchpad stop
```

## Sync Commands

```bash
# Push a Markdown note card to the live Diffs feed
uv run --no-sync python -m tools.scratchpad note "AB30 note" "Updated NI/FIC pathways."

# Append to or replace the shared Markdown scratchpad
uv run --no-sync python -m tools.scratchpad pad --append "## Next steps\n- Verify gate"
uv run --no-sync python -m tools.scratchpad pad --set "# Notes"

# Push an explicit before/after diff
uv run --no-sync python -m tools.scratchpad diff path/to/file.json --before "old" --after "new"

# Push all uncommitted tracked/untracked diffs from a Git repo
uv run --no-sync python -m tools.scratchpad git-diff .
```

## Kaphtor Revision, Vetting & Commit Workflow

Use the companion window alongside your terminal whenever revising `data/linear-a/`, updating sign readings, or preparing a pull request:

1. **Open beside your terminal:** Run `uv run --no-sync python -m tools.scratchpad` (or `scratchpad` if linked on `PATH`) and click **Mark Baseline** to focus on the current revision pass.
2. **Vet JSON & prose edits word-by-word:** Long single-line fields in `sign_values.json`, `lexicon.json`, `onomasticon.json`, and `translations.json` open in **Word Diff** mode with unchanged stretches folded, making added clauses, diacritics, and citations immediately legible.
3. **Record vetting notes & snapshots:** Use the **Scratchpad** tab (or `scratchpad note "Vetting" "..."` / `scratchpad git-diff .`) to keep open questions, rivals, and commit-message drafts synced beside the diff feed.
4. **Rebuild & gate before committing:** After editing `data/linear-a/`, rebuild generated wiki pages (`uv run --no-sync python -m tools.views.build --data data/linear-a --out wiki --write`) and verify `uv run --no-sync kaphtor gate` passes with zero issues before committing or opening a PR.

## Agent Self-Naming & Authorship (Gemini, Claude Code, Codex)

Any agent—Antigravity / Gemini, Claude Code, Codex, or a custom script—can register a display name and optional role/model so every card in the Diffs feed, author filter pills, and Scratchpad status bar clearly displays who made each change:

```bash
# Bind a name to an active session (retro-tags existing edits from that session live)
uv run --no-sync python -m tools.scratchpad name "Philologist" --role "Linear A" --model "gemini"
uv run --no-sync python -m tools.scratchpad name "Reviewer" --session c53d7c33 --model "claude"

# Or pass --agent / --role / --model (or set SCRATCHPAD_AGENT) on any sync command
uv run --no-sync python -m tools.scratchpad --agent "Codex" --model "codex" note "Gate" "1,906 passed."
uv run --no-sync python -m tools.scratchpad --agent "Philologist" pad --append "## Notes\n- Checked AB30"
uv run --no-sync python -m tools.scratchpad --agent "Deck Builder" git-diff .
```

You can also click **Name** beside the session dropdown in the companion window to label any active session directly, and click any `@author` pill on a card or in the toolbar to filter diffs by agent.

## HTTP API (Localhost Only)

| Endpoint | Method | Purpose |
| --- | --- | --- |
| `/` | `GET` | Companion web UI |
| `/api/state` | `GET` | Current events, sessions, agent registry, and `scratchpad.md` content |
| `/api/stream` | `GET` | Server-Sent Events stream (`event`, `scratchpad`, `agents`, `reload`, `clear`) |
| `/api/agent` | `POST` | Register `{name, session_id?, role?, model?, color?}` and retro-tag session events |
| `/api/event` | `POST` | Push `{kind, path, before, after, title, summary, author?, author_role?, model?}` |
| `/api/scratchpad` | `GET` / `PUT` | Read or write `{content, mode: "replace"|"append", author?}` |
| `/api/session` | `POST` | Switch watched session (`{session_id: "auto"|<id>}`) |
| `/api/clear` | `POST` | Clear feed (`{clear_disk: true|false}`) |
| `/api/health` | `GET` | Daemon liveness and active session |

## Configuration

- `SCRATCHPAD_PORT` — Port to bind on `127.0.0.1` (default `4317`).
- `SCRATCHPAD_AGENT` / `SCRATCHPAD_ROLE` / `SCRATCHPAD_MODEL` / `SCRATCHPAD_SESSION` — Default authorship identity for CLI sync calls.
- `SCRATCHPAD_BRAIN_DIR` — Directory holding `<session>/.system_generated/logs/transcript_full.jsonl` (default `~/.gemini/antigravity-cli/brain`).
- `XDG_STATE_HOME` — Base state directory for `kaphtor-scratchpad/{scratchpad.md,events.jsonl,agents.json,server.pid,server.log}`.
