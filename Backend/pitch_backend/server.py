"""
HTTP API for pitch_backend: upload audio/MIDI, get notes, chords, keys, sheet, play guide.

Run: uvicorn server:app --reload --host 0.0.0.0 --port 8000

Endpoints:
  POST /api/process-audio  — multipart file (audio or MIDI), returns full result (sync).
  GET  /api/health         — health check.
"""

import base64
import json
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

from pydantic import BaseModel
from fastapi import FastAPI, File, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware


class LyricsInput(BaseModel):
    lyrics: str = ""

app = FastAPI(title="Pitch Backend API", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

ALLOWED_EXTENSIONS = {".mp3", ".wav", ".mid", ".midi"}
SCRIPT_DIR = Path(__file__).resolve().parent
MAIN_PY = SCRIPT_DIR / "main.py"
# Persistent folder for API outputs (each run gets a subfolder)
OUTPUT_BASE_DIR = SCRIPT_DIR / "Output file"


def run_pipeline(input_path: Path, out_dir: Path) -> None:
    """Run main.py with input_path and write all outputs to out_dir."""
    out_dir.mkdir(parents=True, exist_ok=True)
    args = [
        sys.executable,
        str(MAIN_PY),
        str(input_path),
        "--no-plot",
        "--output-dir", str(out_dir),
    ]
    # 15 min timeout for long songs (CREPE + full pipeline can take 5–10+ min)
    result = subprocess.run(args, cwd=str(SCRIPT_DIR), capture_output=True, text=True, timeout=900)
    if result.returncode != 0:
        raise RuntimeError(f"Pipeline failed: {result.stderr or result.stdout}")


@app.get("/api/health")
def health():
    return {"status": "ok", "service": "pitch-backend"}


@app.post("/api/lyrics-to-notes")
async def lyrics_to_notes(body: LyricsInput):
    """
    Input: song lyrics (text). Output: piano keyboard image + for each line,
    the musical notes and chords (e.g. for Twinkle Twinkle).
    Body: { "lyrics": "Twinkle, twinkle, little star\\nHow I wonder..." }
    """
    lyrics = (body.lyrics or "").strip()
    if not lyrics:
        raise HTTPException(status_code=400, detail="lyrics is required")
    try:
        from lyrics_to_notes import lyrics_to_lines, get_keyboard_image_base64, detect_key_from_lyrics_lines
        lines = lyrics_to_lines(lyrics)
        keyboard_b64 = get_keyboard_image_base64()
        key = detect_key_from_lyrics_lines(lines)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
    return {"lines": lines, "keyboard_image_base64": keyboard_b64, "key": key}


@app.post("/api/process-audio")
async def process_audio(audio: UploadFile = File(...)):
    """Upload an audio (mp3/wav) or MIDI file; returns notes, chords, keys, play guide, sheet image/PDF."""
    suffix = Path(audio.filename or "").suffix.lower()
    if suffix not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=400,
            detail=f"Unsupported file type. Use one of: {', '.join(ALLOWED_EXTENSIONS)}",
        )

    with tempfile.TemporaryDirectory(prefix="pitch_") as tmpdir:
        out_dir = Path(tmpdir)
        input_path = out_dir / f"input{suffix}"
        content = await audio.read()
        input_path.write_bytes(content)

        try:
            run_pipeline(input_path, out_dir)
        except subprocess.TimeoutExpired:
            raise HTTPException(status_code=504, detail="Processing timeout")
        except Exception as e:
            raise HTTPException(status_code=500, detail=str(e))

        # Copy outputs to a persistent folder: output/<filename_stem>_<timestamp>/
        try:
            stem = input_path.stem
            timestamp = int(time.time())
            persist_dir = OUTPUT_BASE_DIR / f"{stem}_{timestamp}"
            persist_dir.mkdir(parents=True, exist_ok=True)
            for f in out_dir.iterdir():
                if f.is_file():
                    shutil.copy2(f, persist_dir / f.name)
        except Exception:
            pass  # don't fail the request if copy fails

        # Load JSON outputs
        notes = []
        if (out_dir / "notes_output.json").exists():
            notes = json.loads((out_dir / "notes_output.json").read_text(encoding="utf-8"))

        chords = []
        if (out_dir / "chords_output.json").exists():
            chords = json.loads((out_dir / "chords_output.json").read_text(encoding="utf-8"))

        keys = {}
        if (out_dir / "keys_output.json").exists():
            keys = json.loads((out_dir / "keys_output.json").read_text(encoding="utf-8"))

        play_guide = ""
        if (out_dir / "play_guide_learn.txt").exists():
            play_guide = (out_dir / "play_guide_learn.txt").read_text(encoding="utf-8")

        play_guide_csv = ""
        if (out_dir / "play_guide.csv").exists():
            play_guide_csv = (out_dir / "play_guide.csv").read_text(encoding="utf-8")

        sheet_accuracy = {}
        if (out_dir / "sheet_accuracy.json").exists():
            sheet_accuracy = json.loads((out_dir / "sheet_accuracy.json").read_text(encoding="utf-8"))

        sheet_png_b64 = None
        if (out_dir / "sheet_simple.png").exists():
            sheet_png_b64 = base64.b64encode((out_dir / "sheet_simple.png").read_bytes()).decode("ascii")

        sheet_pdf_b64 = None
        if (out_dir / "sheet_simple.pdf").exists():
            sheet_pdf_b64 = base64.b64encode((out_dir / "sheet_simple.pdf").read_bytes()).decode("ascii")

        sheet_docx_b64 = None
        if (out_dir / "sheet_simple.docx").exists():
            sheet_docx_b64 = base64.b64encode((out_dir / "sheet_simple.docx").read_bytes()).decode("ascii")

    return {
        "notes": notes,
        "chords": chords,
        "key": keys,
        "play_guide": play_guide,
        "play_guide_csv": play_guide_csv,
        "sheet_accuracy": sheet_accuracy,
        "sheet_image_base64": sheet_png_b64,
        "sheet_pdf_base64": sheet_pdf_b64,
        "sheet_docx_base64": sheet_docx_b64,
    }
