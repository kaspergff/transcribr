# transcribr

A zero-setup CLI tool that transcribes audio files locally using [OpenAI Whisper](https://github.com/openai/whisper).

No installation required — just run the script. It automatically creates a virtual environment and installs its own dependencies on first run.

## Usage

```bash
python transcribr.py <audio_file> [--model MODEL] [--language LANGUAGE]
```

The transcript is saved as a Markdown file next to the input file:

```
recording.mp3  →  recording_transcript.md
```

### Options

| Option | Default | Description |
|---|---|---|
| `--model` | `small` | Whisper model size: `tiny`, `base`, `small`, `medium`, `large` |
| `--language` | auto-detect | Language code, e.g. `nl`, `en`, `de` |

### Examples

```bash
# Transcribe with auto-detected language
python transcribr.py meeting.mp3

# Dutch audio, larger model for better accuracy
python transcribr.py vergadering.m4a --model medium --language nl

# English, fast tiny model
python transcribr.py podcast.wav --model tiny --language en
```

## Model sizes

Larger models are more accurate but slower and require more memory:

| Model | VRAM | Speed |
|---|---|---|
| `tiny` | ~1 GB | fastest |
| `base` | ~1 GB | fast |
| `small` | ~2 GB | balanced |
| `medium` | ~5 GB | accurate |
| `large` | ~10 GB | most accurate |

## Requirements

- Python 3.9+
- No other manual installation needed — dependencies are bootstrapped automatically

## How it works

On first run, `transcribr.py` creates a `.venv` directory alongside itself, installs `openai-whisper` and `imageio-ffmpeg` into it, and re-executes itself inside the virtual environment. Subsequent runs skip directly to transcription.
