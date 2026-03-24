"""
Optional polyphonic pitch via stem separation (Demucs).

Splits audio into stems (vocals, bass, etc.) then runs CREPE on each stem
for multiple simultaneous pitch tracks. Improves accuracy over full-mix CREPE.
"""

import subprocess
import sys
from pathlib import Path
from typing import List, Optional, Tuple

import numpy as np


def separate_stems_demucs(audio_path: str, out_dir: str) -> Optional[Tuple[str, str]]:
    """
    Run Demucs to separate vocals and bass stems. Requires demucs CLI.
    Returns (path_to_vocals_wav, path_to_bass_wav) or None if Demucs unavailable.
    """
    path = Path(audio_path)
    if not path.exists():
        return None
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    # demucs -n htdemucs --two-stems=vocals input.mp3 -o out_dir
    # or default 4-stem; then we use out_dir/htdemucs/name/vocals.wav and bass.wav
    try:
        subprocess.run(
            [
                sys.executable, "-m", "demucs",
                "-n", "htdemucs",
                "--two-stems", "vocals",
                str(path.absolute()),
                "-o", str(out.absolute()),
            ],
            check=True,
            capture_output=True,
            timeout=600,
        )
    except (subprocess.CalledProcessError, FileNotFoundError, subprocess.TimeoutExpired):
        try:
            # Try 4-stem without --two-stems
            subprocess.run(
                [sys.executable, "-m", "demucs", "-n", "htdemucs", str(path.absolute()), "-o", str(out.absolute())],
                check=True,
                capture_output=True,
                timeout=600,
            )
        except (subprocess.CalledProcessError, FileNotFoundError, subprocess.TimeoutExpired):
            return None
    # Find output: out/htdemucs/songname/vocals.wav and bass.wav
    name = path.stem
    model_dir = out / "htdemucs" / name
    if not model_dir.exists():
        candidates = list((out / "htdemucs").iterdir()) if (out / "htdemucs").exists() else []
        if candidates:
            model_dir = candidates[0]
    vocals = model_dir / "vocals.wav"
    bass = model_dir / "bass.wav"
    if vocals.exists() and bass.exists():
        return (str(vocals), str(bass))
    if vocals.exists():
        return (str(vocals), None)
    return None


def load_wav_mono(wav_path: str):
    """Load a WAV file as mono float and sample rate."""
    try:
        import librosa
        y, sr = librosa.load(wav_path, sr=None, mono=True)
        return y, sr
    except Exception:
        return None, None
