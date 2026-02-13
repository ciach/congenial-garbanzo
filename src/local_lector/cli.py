from __future__ import annotations

import argparse
import os
from pathlib import Path
from typing import Optional

from rich.console import Console
from rich.panel import Panel
from rich.progress import (
    BarColumn,
    Progress,
    SpinnerColumn,
    TextColumn,
    TimeElapsedColumn,
)


class LectorError(RuntimeError):
    """User-facing, actionable error for CLI workflow."""


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="local-lector",
        description="Local-only text lector using a local Coqui TTS model.",
    )

    input_group = parser.add_mutually_exclusive_group(required=True)
    input_group.add_argument("--text", help="Text to synthesize.")
    input_group.add_argument("--text-file", type=Path, help="Path to UTF-8 text file.")

    parser.add_argument(
        "--model-dir",
        type=Path,
        required=True,
        help=(
            "Directory containing local Coqui model files. "
            "Must contain config.json and a model .pth file."
        ),
    )
    parser.add_argument(
        "--model-file",
        type=Path,
        help="Optional model file path. Defaults to the single .pth file in --model-dir.",
    )
    parser.add_argument(
        "--config-file",
        type=Path,
        help="Optional config file path. Defaults to --model-dir/config.json.",
    )
    parser.add_argument(
        "--output",
        type=Path,
        required=True,
        help="Output audio file path (for example, output.wav).",
    )
    parser.add_argument(
        "--speaker",
        help="Speaker ID/name for multi-speaker models.",
    )
    parser.add_argument(
        "--language",
        help="Language code for multilingual models.",
    )
    parser.add_argument(
        "--speed",
        type=float,
        default=1.0,
        help="Speech speed multiplier (default: 1.0).",
    )
    parser.add_argument(
        "--gpu",
        action="store_true",
        help="Enable GPU inference if available.",
    )

    return parser


def _load_text(args: argparse.Namespace) -> str:
    if args.text:
        text = args.text.strip()
    else:
        if not args.text_file.exists() or not args.text_file.is_file():
            raise LectorError(f"Text file not found: {args.text_file}")
        try:
            text = args.text_file.read_text(encoding="utf-8").strip()
        except UnicodeDecodeError as exc:
            raise LectorError(
                f"Text file must be UTF-8 encoded: {args.text_file}"
            ) from exc

    if not text:
        raise LectorError("Input text is empty. Provide non-empty text to synthesize.")
    return text


def _resolve_model_files(
    model_dir: Path,
    model_file: Optional[Path],
    config_file: Optional[Path],
) -> tuple[Path, Path]:
    if not model_dir.exists() or not model_dir.is_dir():
        raise LectorError(f"Model directory not found: {model_dir}")

    config = config_file or (model_dir / "config.json")
    if not config.exists() or not config.is_file():
        raise LectorError(
            "Could not find config file. Provide --config-file or place config.json in --model-dir."
        )

    if model_file is not None:
        model = model_file
    else:
        candidates = sorted(model_dir.glob("*.pth"))
        if not candidates:
            raise LectorError(
                "Could not find model weights (.pth). Provide --model-file or add one .pth file in --model-dir."
            )
        if len(candidates) > 1:
            raise LectorError(
                "Multiple .pth files found. Please choose one with --model-file."
            )
        model = candidates[0]

    if not model.exists() or not model.is_file():
        raise LectorError(f"Model file not found: {model}")

    return model.resolve(), config.resolve()


def _validate_output_path(output_path: Path) -> Path:
    if output_path.is_dir():
        raise LectorError(f"Output path is a directory, expected a file: {output_path}")

    parent = output_path.parent
    if not parent.exists():
        raise LectorError(
            f"Output directory does not exist: {parent}. Create it first and retry."
        )

    return output_path.resolve()


def _render_error(console: Console, title: str, detail: str) -> None:
    console.print(
        Panel.fit(
            f"[bold]{title}[/bold]\n\n{detail}",
            title="[red]Error[/red]",
            border_style="red",
        )
    )


def _run(args: argparse.Namespace, console: Console) -> int:
    progress = Progress(
        SpinnerColumn(),
        TextColumn("[progress.description]{task.description}"),
        BarColumn(),
        TimeElapsedColumn(),
        console=console,
    )

    with progress:
        task = progress.add_task("Validating inputs", total=4)

        text = _load_text(args)
        progress.update(task, advance=1)

        model_path, config_path = _resolve_model_files(
            model_dir=args.model_dir,
            model_file=args.model_file,
            config_file=args.config_file,
        )
        progress.update(task, advance=1, description="Preparing output")

        output_path = _validate_output_path(args.output)
        progress.update(task, advance=1, description="Loading Coqui model")

        # Local-only mode: model_name is intentionally not used to avoid any remote fetch.
        os.environ.setdefault("COQUI_TOS_AGREED", "1")

        try:
            from TTS.api import TTS
        except Exception as exc:  # pragma: no cover - import errors are environment-specific
            raise LectorError(
                "Unable to import Coqui TTS. Install dependencies with `uv sync` and retry."
            ) from exc

        try:
            tts = TTS(
                model_path=str(model_path),
                config_path=str(config_path),
                progress_bar=False,
                gpu=args.gpu,
            )
        except Exception as exc:
            raise LectorError(
                "Failed to initialize the local model. Verify model/config compatibility and retry."
            ) from exc

        progress.update(task, advance=1, description="Synthesizing audio")

        kwargs: dict[str, object] = {
            "text": text,
            "file_path": str(output_path),
            "speed": args.speed,
            "split_sentences": True,
        }
        if args.speaker:
            kwargs["speaker"] = args.speaker
        if args.language:
            kwargs["language"] = args.language

        with console.status("[bold cyan]Generating audio locally...[/bold cyan]", spinner="dots"):
            try:
                tts.tts_to_file(**kwargs)
            except Exception as exc:
                raise LectorError(
                    "Synthesis failed. Check speaker/language options and ensure the model supports them."
                ) from exc

    console.print(
        Panel.fit(
            "[bold green]Done[/bold green]\n"
            f"Saved audio: [cyan]{output_path}[/cyan]\n"
            "Execution stayed local by using only filesystem model paths.",
            title="Local Lector",
            border_style="green",
        )
    )
    return 0


def main() -> int:
    console = Console()
    parser = build_parser()
    args = parser.parse_args()

    try:
        return _run(args, console)
    except LectorError as exc:
        _render_error(console, "Local lector stopped", str(exc))
        return 1
    except KeyboardInterrupt:
        _render_error(console, "Interrupted", "Execution was canceled by user input (Ctrl+C).")
        return 130


if __name__ == "__main__":
    raise SystemExit(main())
