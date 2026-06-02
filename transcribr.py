#!/usr/bin/env python3
import argparse
import importlib
import importlib.util
import os
import subprocess
import sys
from pathlib import Path

VENV_DIR = Path(__file__).parent / ".venv"


def ensure_venv():
    """Re-execute inside a venv if we're not already in one."""
    if sys.prefix == sys.base_prefix and not str(sys.executable).startswith(str(VENV_DIR)):
        venv_python = VENV_DIR / "bin" / "python3"
        if not venv_python.exists():
            print("Creating virtual environment...", file=sys.stderr)
            subprocess.check_call([sys.executable, "-m", "venv", str(VENV_DIR)])
        os.execv(str(venv_python), [str(venv_python)] + sys.argv)


def ensure_dependencies():
    pkgs = []
    if importlib.util.find_spec("whisper") is None:
        pkgs.append("openai-whisper")
    if importlib.util.find_spec("imageio_ffmpeg") is None:
        pkgs.append("imageio-ffmpeg")
    if pkgs:
        print(f"Installing {', '.join(pkgs)}...", file=sys.stderr)
        subprocess.check_call([sys.executable, "-m", "pip", "install"] + pkgs)

    import imageio_ffmpeg
    ffmpeg_exe = Path(imageio_ffmpeg.get_ffmpeg_exe())
    ffmpeg_link = ffmpeg_exe.parent / "ffmpeg"
    if not ffmpeg_link.exists():
        ffmpeg_link.symlink_to(ffmpeg_exe)
    os.environ["PATH"] = str(ffmpeg_exe.parent) + os.pathsep + os.environ.get("PATH", "")

    import whisper
    return whisper


def transcribe(audio_path: Path, model_size: str, language: str | None = None) -> str:
    whisper = ensure_dependencies()

    print(f"Loading Whisper model '{model_size}'...", file=sys.stderr)
    model = whisper.load_model(model_size)

    print(f"Transcribing '{audio_path}'...", file=sys.stderr)
    result = model.transcribe(str(audio_path), fp16=False, verbose=True, language=language)

    return result["text"].strip()


def main():
    ensure_venv()
    parser = argparse.ArgumentParser(description="Transcribe audio using Whisper.")
    parser.add_argument("audio_file", help="Path to the audio file")
    parser.add_argument(
        "--model",
        default="small",
        choices=["tiny", "base", "small", "medium", "large"],
        help="Whisper model size (default: small)",
    )
    parser.add_argument(
        "--language",
        default=None,
        help="Language code, e.g. 'nl', 'en', 'de' (default: auto-detect)",
    )
    args = parser.parse_args()

    audio_path = Path(args.audio_file)
    if not audio_path.exists():
        print(f"Error: file not found: {audio_path}", file=sys.stderr)
        sys.exit(1)
    if not audio_path.is_file():
        print(f"Error: not a file: {audio_path}", file=sys.stderr)
        sys.exit(1)

    try:
        text = transcribe(audio_path, args.model, args.language)
    except Exception as e:
        print(f"Error during transcription: {e}", file=sys.stderr)
        sys.exit(1)

    output_path = audio_path.with_name(f"{audio_path.stem}_transcript.md")
    output_path.write_text(text, encoding="utf-8")
    print(f"Transcript saved to '{output_path}'", file=sys.stderr)


if __name__ == "__main__":
    main()
