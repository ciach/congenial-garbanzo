# local-lector

Local-only text lector using Coqui TTS and a Rich terminal UI.

## Goals

- Runs fully on your machine.
- Uses local model files only (no model-name based fetching).
- Shows progress and clear error messages.

## Prerequisites

- Python 3.10 or 3.11 (`TTS==0.22.0` is not compatible with Python 3.12+)
- `uv` installed: <https://docs.astral.sh/uv/>
- A local Coqui model directory containing at least:
  - `config.json`
  - one model weights file (`*.pth`)

## Install

```bash
uv sync --python 3.11
```

## Usage

### From inline text

```bash
uv run local-lector \
  --text "Hello from local Coqui TTS" \
  --model-dir /path/to/local-model \
  --output /tmp/hello.wav
```

### From text file

```bash
uv run local-lector \
  --text-file ./sample.txt \
  --model-dir /path/to/local-model \
  --output ./out.wav
```

### Optional model flags

```bash
uv run local-lector \
  --text-file ./sample.txt \
  --model-dir /path/to/local-model \
  --model-file /path/to/local-model/model.pth \
  --config-file /path/to/local-model/config.json \
  --speaker speaker_0 \
  --language en \
  --speed 1.0 \
  --output ./out.wav
```

## Notes

- `--model-dir` must point to existing local files.
- If multiple `*.pth` files exist, pass `--model-file` explicitly.
- Text files must be UTF-8.

## Voice Notes (Bootstrap Testing)

- Tested single-speaker English models (`ljspeech` variants and `sam`) are female-leaning or did not meet target business quality.
- For male voices, use a multi-speaker model and pick a speaker id.
- Recommended bootstrap path for male voice search:

```bash
TORCH_FORCE_NO_WEIGHTS_ONLY_LOAD=1 uv run tts \
  --model_name "tts_models/en/vctk/vits" \
  --list_speaker_idxs true
```

```bash
TORCH_FORCE_NO_WEIGHTS_ONLY_LOAD=1 uv run tts \
  --text "Your test sentence." \
  --model_name "tts_models/en/vctk/vits" \
  --speaker_idx p273 \
  --out_path ./male_try_p273.wav
```
