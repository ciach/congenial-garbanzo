# Change Log

All notable repository changes should be recorded here in chronological order.

## 2026-02-13

### Added
- Initialized Python project for `local-lector` with `uv`-compatible `pyproject.toml`.
- Added `.python-version` pin to `3.11` for Coqui TTS compatibility.
- Added package skeleton:
  - `src/local_lector/__init__.py`
  - `src/local_lector/__main__.py`
  - `src/local_lector/cli.py`
- Implemented local-only Coqui TTS CLI workflow:
  - input source validation (`--text` / `--text-file`)
  - local model/config resolution from `--model-dir`
  - output path validation
  - synthesis to file via `tts_to_file`
  - Rich progress/status/success/error panels
  - fail-fast error handling without fallback behavior
- Added usage documentation in `README.md`.
- Added repository ignore rules in `.gitignore`.
- Added tracking docs:
  - `docs/IMPLEMENTATION_PLAN.md`
  - `docs/CHANGELOG.md`

### Changed
- Updated Python requirement to `>=3.10,<3.12` because `TTS==0.22.0` does not support Python 3.12.
- Updated runtime plan notes to track `uv sync` compatibility work.
- Updated `README.md` prerequisites/install command to explicitly use Python 3.11 with `uv sync --python 3.11`.
- Updated implementation plan to include bootstrap-first workflow and model alias registry for offline use.
- Updated docs to reflect voice-testing outcome:
  - tested single-speaker options are female-leaning for current target
  - male voice path should use `tts_models/en/vctk/vits` speaker selection

### Fixed
- Completed dependency installation with `uv sync --python 3.11`.
- Verified CLI wiring with `uv run local-lector --help`.

### Notes
- Coqui model catalog was enumerated locally via `uv run tts --list_models`.
- English single-speaker candidates were validated with model metadata lookup:
  - `tts_models/en/ljspeech/tacotron2-DDC`
  - `tts_models/en/ljspeech/glow-tts`
  - `tts_models/en/ljspeech/vits`
  - `tts_models/en/sam/tacotron-DDC`
  - `tts_models/en/jenny/jenny`
- Bootstrap troubleshooting captured:
  - Invalid model id used: `tts_models/en/sam/tacotron2-DDC`.
  - Correct model id: `tts_models/en/sam/tacotron-DDC`.
  - Runtime dependency issue: `No espeak backend found`.
  - Ubuntu/Pop!_OS fix: install `espeak-ng` and `libespeak-ng1`, then verify with `espeak-ng --version`.
  - Runtime compatibility issue: `_pickle.UnpicklingError: Weights only load failed` due to PyTorch `weights_only` default behavior on newer versions.
  - Temporary trusted-source workaround: `TORCH_FORCE_NO_WEIGHTS_ONLY_LOAD=1 uv run tts ...`.
  - Planned hardening action: pin compatible `torch` and `torchaudio` versions for `TTS==0.22.0`.
- Male voice discovery notes captured:
  - `tts_models/en/vctk/vits` reports 109 speakers.
  - Multi-speaker speaker IDs can be listed with `--list_speaker_idxs`.
  - Business profile planning should use aliasing on top of selected `vctk` speaker IDs.

## Update Policy
- Append a new dated entry whenever code or structure changes.
- Keep entries concise and technical.
