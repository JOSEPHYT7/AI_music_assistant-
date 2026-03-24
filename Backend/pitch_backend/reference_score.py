"""
Use an existing score (MusicXML) to improve accuracy: extract key and tempo
and use them for sheet generation and key detection.
"""

from pathlib import Path
from typing import Optional, Dict

def read_reference_musicxml(musicxml_path: str) -> Dict:
    """
    Read key and tempo from an existing MusicXML score.
    Returns dict with key_name, root, scale, bpm (if found).
    """
    try:
        from music21 import converter
    except ImportError:
        raise ImportError("music21 is required for reference score. Install: pip install music21")
    path = Path(musicxml_path)
    if not path.exists():
        raise FileNotFoundError(f"Reference score not found: {musicxml_path}")
    score = converter.parse(str(path))
    out = {}
    # Key: first key signature or Key in the score
    try:
        key_el = score.flat.getElementsByClass("KeySignature")
        if not key_el:
            key_el = score.flat.getElementsByClass("Key")
        if key_el:
            key = key_el[0]
            root = "C"
            if hasattr(key, "tonic") and key.tonic is not None:
                root = getattr(key.tonic, "name", str(key.tonic)) or "C"
            else:
                root = str(key).split()[0] if str(key) else "C"
            out["root"] = root
            mode = getattr(key, "mode", None)
            out["scale"] = "minor" if (mode and "minor" in str(mode).lower()) else "major"
            out["key_name"] = f"{out['root']} {out['scale']}"
    except Exception:
        pass
    # Tempo (BPM): first metronome mark
    try:
        from music21 import tempo
        tempos = score.flat.getElementsByClass(tempo.MetronomeMark)
        if tempos:
            mm = tempos[0]
            if mm.number and mm.number > 0:
                out["bpm"] = float(mm.number)
    except Exception:
        pass
    return out
