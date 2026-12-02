**What this changes** (data, tools, models, or docs):

**Why** (evidence, issue, falsification, or test behind it):

**Sources** (siglum and page, or edition and line, for every new or changed reading):

**Vetting & checks**
- [ ] Reviewed diffs live (e.g. via `uv run --no-sync python -m tools.scratchpad` or `git diff`) before committing
- [ ] `uv run --no-sync kaphtor gate` passes (tests, pre-commit hooks, wiki build, census, stats, wiki lint, index coverage, licence audit)
- [ ] `wiki/` was updated only by `tools.views.build --write`, never by hand
- [ ] No copyrighted text is added verbatim; any dataset added carries a redistributable licence in its datasheet
- [ ] A new reading enters at tier 1, or any tier change names the exact test it passed (`docs/confidence.md`)
- [ ] Any model change preserves the T3 anti-circularity firewall and passes its suite under `models/`
