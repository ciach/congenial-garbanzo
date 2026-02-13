# AGENTS.md

## Repository Purpose
`local-lector` is a local-only terminal text-to-speech tool using Coqui TTS and Rich UI components.

## Repository Structure
- `pyproject.toml`: project metadata, dependencies, and CLI entry point.
- `.python-version`: local interpreter pin for `uv` environments.
- `README.md`: setup and usage instructions.
- `src/local_lector/__init__.py`: package version metadata.
- `src/local_lector/__main__.py`: module runner entrypoint.
- `src/local_lector/cli.py`: primary CLI implementation and runtime workflow.
- `docs/IMPLEMENTATION_PLAN.md`: active implementation roadmap and status.
- `docs/CHANGELOG.md`: dated history of repository changes.

## Functional Overview
- CLI command: `local-lector`
- Input modes:
  - inline text via `--text`
  - file text via `--text-file` (UTF-8)
- TTS backend:
  - Coqui TTS (`TTS` package)
  - local model files only from filesystem paths
  - supports speaker selection via `--speaker` when model is multi-speaker
- Python runtime:
  - requires Python `>=3.10,<3.12` for `TTS==0.22.0`
- Output:
  - synthesized audio written to `--output`
- UX:
  - Rich progress/status display
  - Rich panel output for success and errors
- Error behavior:
  - fail-fast, explicit user-facing messages
  - no fallback runtime path

## Planned Enhancements
- Add bootstrap workflow for one-time model download/registration.
- Add friendly voice aliases to avoid requiring manual model paths on every run.
- Add business voice presets mapped to tested profiles (including male `vctk` speaker IDs).

## Maintenance Rules
- Whenever files are added/removed/moved, update `Repository Structure`.
- Whenever behavior changes, update `Functional Overview`.
- Whenever implementation work is performed, update:
  - `docs/IMPLEMENTATION_PLAN.md`
  - `docs/CHANGELOG.md`
- Keep this file concise and factual.
