# Implementation Plan: Local Coqui Lector

## Goal
Build a fully local text-to-speech lector using Coqui TTS, managed with `uv`, with a Rich-based terminal experience, strict local model loading, and clear fail-fast error handling.

## Scope
- Input text from CLI (`--text`) or UTF-8 text file (`--text-file`).
- Use bootstrap + offline operation:
  - bootstrap mode can fetch selected model(s) once
  - normal mode uses only local model files from disk
- Generate audio file output (`--output`).
- Display step-by-step progress and status in terminal via Rich.
- On any failure, exit cleanly with actionable error messaging (no fallback path).

## Milestones
1. Project bootstrap with `uv` and Python packaging.
2. CLI workflow for input validation, model resolution, synthesis, and output writing.
3. Rich TUI for progress, status, success, and error panels.
4. Documentation for setup and usage.
5. Tracking files and repo documentation policy (`docs/CHANGELOG.md` and `AGENTS.md`).
6. Runtime verification in a local environment where `uv sync` can access dependency caches.
7. Bootstrap workflow for one-time model acquisition and managed local model registry.

## Current Status
- [x] Milestone 1: Bootstrap complete.
- [x] Milestone 2: CLI implementation complete.
- [x] Milestone 3: Rich terminal UX complete.
- [x] Milestone 4: README usage docs complete.
- [x] Milestone 5: Tracking docs added.
- [ ] Milestone 6: Runtime verification in progress. `uv sync --python 3.11` now succeeds and CLI help command is verified; end-to-end synthesis with a real local model remains.
- [ ] Milestone 7: Planned. User requested bootstrap-first workflow and 1-2 English business voices; current tests indicate male voice should use multi-speaker `vctk` selection.

## Open Tasks
1. Implement bootstrap subcommand that downloads approved models into a managed local directory.
2. Implement voice registry aliases (for example `business_f1`, `business_m1`) so normal usage does not require manual model paths or speaker ids.
3. Execute end-to-end run for:
   - one preferred female single-speaker profile
   - one preferred male multi-speaker (`vctk`) profile
4. Add license and model provenance notes for business usage decisions.

## Notes
- Local-only behavior is enforced by accepting filesystem model paths and not using remote model name resolution.
- For each further code change, update both this plan and `docs/CHANGELOG.md` in the same commit/patch set.
- Candidate English model names confirmed from local Coqui catalog:
  - `tts_models/en/ljspeech/tacotron2-DDC`
  - `tts_models/en/ljspeech/glow-tts`
  - `tts_models/en/ljspeech/vits`
  - `tts_models/en/sam/tacotron-DDC`
  - `tts_models/en/jenny/jenny`
- Observed voice quality from testing:
  - `ljspeech` models are usable but female-leaning.
  - `sam` voice is perceived as more robotic/slower than target quality.
  - Best current male path is `tts_models/en/vctk/vits` with explicit `speaker_idx`.
- Troubleshooting notes from bootstrap testing:
  - `KeyError: 'tacotron2-DDC'` occurs if `sam` model name is typed incorrectly.
  - Correct `sam` model id is `tts_models/en/sam/tacotron-DDC` (not `tacotron2-DDC`).
  - Error `No espeak backend found` indicates missing OS dependency.
  - On Ubuntu/Pop!_OS install with:
    - `sudo apt update`
    - `sudo apt install -y espeak-ng libespeak-ng1`
  - Verify backend with `espeak-ng --version`.
  - PyTorch checkpoint load failure:
    - `_pickle.UnpicklingError: Weights only load failed`
    - Cause: newer PyTorch defaults `torch.load(..., weights_only=True)` while some Coqui checkpoints require full unpickling.
    - Quick trusted-source workaround for bootstrap runs:
      - `TORCH_FORCE_NO_WEIGHTS_ONLY_LOAD=1 uv run tts ...`
    - Durable fix to implement in project env:
      - pin compatible `torch`/`torchaudio` versions for `TTS==0.22.0`.
