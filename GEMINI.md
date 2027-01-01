# kaphtor

The shared agent guide lives in [AGENTS.md](AGENTS.md). Read it before making any change: it specifies setup, commands,
repository layout, editorial conventions, compound-name methodology, and hard boundaries.

## Gemini / Antigravity notes

- **Skills:** `.claude-plugin/` does not auto-load in Gemini or Antigravity. Read
  [skills/linear-a-decipherment/SKILL.md](skills/linear-a-decipherment/SKILL.md) or
  [skills/ancient-near-east-research/SKILL.md](skills/ancient-near-east-research/SKILL.md) directly when a task fits.
- **Cretan Hieroglyphic work:** Read [docs/cretan-hieroglyphic-guide.md](docs/cretan-hieroglyphic-guide.md) before
  analyzing CH signs or proposing readings; update `cretan_hieroglyphic_missing_sound_values.json`,
  `cretan_hieroglyphic_translations.json`, `MANIFEST.json`, and `_index.md` in lockstep.
- **Model test suites:** `pyproject.toml` sets `testpaths = ["tests"]`, so `kaphtor gate` and default `pytest` do not
  run the probabilistic model suites. When modifying `models/`, run them explicitly:
  - Linear A (`Tests A–M`): `PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=models/language-id-kernel uv run --no-sync python -m pytest -q models/language-id-kernel/tests/`
  - Cypro-Minoan (`CM-G/E/O/B/I/H`): `PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=models/cypro-minoan-kernel uv run --no-sync python -m pytest -q models/cypro-minoan-kernel/tests/`
  - Cretan Hieroglyphic (`CH-I/L`): `PYTHONDONTWRITEBYTECODE=1 uv run --no-sync python -m pytest -q tests/linear_a/test_cretan_hieroglyphic_kernel.py`
- **T3 anti-circularity firewall:** Linear A kernels never read `lexicon.json`, `translations.json`, `onomasticon.json`,
  or Cypro-Minoan datasets; Cypro-Minoan kernels never read `data/linear-a/` or `models/language-id-kernel/`.
- **Gate & layout rules:** Stage new files before running `uv run --no-sync kaphtor gate` (pre-commit inspects tracked
  files only). Adding any new top-level file requires updating `.pre-commit-config.yaml` and `.wiki/settings.json`.
  Write scratch outputs and caches to `--out` or `$XDG_CACHE_HOME/kaphtor/`, never into `data/` or `wiki/`.
- **Repo hygiene:** Never commit absolute or home-folder paths (use `tools/paths.py` or `KAPHTOR_DATA`), internal source
  identifiers, or AI model credits/co-author trailers (enforced by `.pre-commit-config.yaml`). Keep corpus prose
  timeless and attribute project readings to `"di Mino"`.
