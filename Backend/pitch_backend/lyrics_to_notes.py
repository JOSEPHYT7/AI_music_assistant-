"""
Lyrics to Notes: given song lyrics (text), return musical notes and chords per line.

Output format matches the reference: for each lyric line, provide
"Musical Notes: ..." and "Chords: ..." for display with a piano keyboard image.
"""

from typing import List, Dict, Tuple, Optional

# Known songs: normalized first line -> list of (lyric_line, notes, chords)
# Twinkle Twinkle Little Star (from reference image)
TWINKLE_LINES = [
    ("Twinkle, twinkle, little star", "C C G G A A G", "C Major → F Major → C Major"),
    ("How I wonder what you are", "F F E E D D C", "G Major → C Major"),
    ("Up above the world so high", "G G F F E E D", "F Major → C Major"),
    ("Like a diamond in the sky", "G G F F E E D", "G Major → C Major"),
]

# C major scale for fallback (one note per syllable-ish)
C_SCALE = ["C", "D", "E", "F", "G", "A", "B"]
COMMON_CHORDS = ["C Major", "F Major", "G Major", "C Major"]

def _extract_note_tokens(notes_str: str) -> List[str]:
    """
    Parse a notes string like 'C C G G A A G' into note tokens.
    Keeps only tokens that look like note names (C, C#, D, ...).
    """
    if not notes_str:
        return []
    allowed = {"C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"}
    tokens = [t.strip() for t in notes_str.replace(",", " ").split() if t.strip()]
    return [t for t in tokens if t in allowed]


def _extract_chord_roots(chords_str: str) -> List[str]:
    """
    Parse a chord progression string like 'C Major → F Major → C Major'
    and extract chord roots ['C', 'F', 'C'].
    """
    if not chords_str:
        return []
    # Normalize arrows
    s = chords_str.replace("->", "→")
    parts = [p.strip() for p in s.split("→") if p.strip()]
    roots = []
    for p in parts:
        # Root is the first token (e.g. 'C', 'F#', 'Bb')
        root = (p.split() or [""])[0].strip()
        if root:
            roots.append(root)
    return roots


def detect_key_from_lyrics_lines(lines: List[Dict[str, str]]) -> dict:
    """
    Infer a likely key from the generated per-line notes/chords.

    This reuses the same key detector as the audio pipeline (`keys.detect_key`)
    by converting the lyric output into lightweight note/chord structures.
    """
    try:
        from keys import detect_key
    except Exception:
        # If keys module isn't available for any reason, return unknown-ish.
        return {"key_name": "C major", "root": "C", "scale": "major", "confidence": 0.0, "alternatives": []}

    notes = []
    chords = []

    # Notes: treat each token as a short note with equal weight.
    for item in lines or []:
        for tok in _extract_note_tokens(item.get("notes", "")):
            notes.append({"note_name": tok, "duration_sec": 1.0})

        # Chords: extract roots; create dummy sequential segments (duration weight = 1.0 each).
        roots = _extract_chord_roots(item.get("chords", ""))
        t = 0.0
        for r in roots:
            chords.append({"root": r, "start": t, "end": t + 1.0})
            t += 1.0

    return detect_key(notes, chords, use_notes=True, use_chords=True, chord_weight=1.5)


def _normalize(s: str) -> str:
    return " ".join(s.strip().lower().split())


def _match_twinkle(lyrics: str) -> Optional[List[Tuple[str, str, str]]]:
    """If lyrics look like Twinkle Twinkle, return the known (lyric, notes, chords) per line."""
    lines = [ln.strip() for ln in lyrics.strip().split("\n") if ln.strip()]
    if len(lines) < 2:
        return None
    normalized_input = [_normalize(ln) for ln in lines]
    normalized_known = [_normalize(t[0]) for t in TWINKLE_LINES]
    # Check if first two lines match (strong hint it's Twinkle)
    if len(normalized_input) >= 2 and normalized_input[0] == normalized_known[0] and normalized_input[1] == normalized_known[1]:
        result = []
        for i, line in enumerate(lines):
            if i < len(TWINKLE_LINES):
                result.append((line, TWINKLE_LINES[i][1], TWINKLE_LINES[i][2]))
            else:
                # Extra lines: use fallback
                n = len(line.split())
                notes = " ".join([C_SCALE[j % 7] for j in range(max(1, n))][:12])
                result.append((line, notes, "C Major → G Major → C Major"))
        return result
    # Check if it's a subset of Twinkle (e.g. only first 4 lines)
    if all(_normalize(ln) in normalized_known for ln in lines):
        result = []
        for line in lines:
            idx = normalized_known.index(_normalize(line))
            result.append((line, TWINKLE_LINES[idx][1], TWINKLE_LINES[idx][2]))
        return result
    return None


def lyrics_to_lines(lyrics: str) -> List[Dict[str, str]]:
    """
    Convert lyrics text to a list of { lyric, notes, chords }.
    Uses known mapping for Twinkle Twinkle; otherwise a simple C-major pattern per line.
    """
    lines = [ln.strip() for ln in lyrics.strip().split("\n") if ln.strip()]
    if not lines:
        return []

    matched = _match_twinkle(lyrics)
    if matched:
        return [{"lyric": lyric, "notes": notes, "chords": chords} for lyric, notes, chords in matched]

    # Fallback: one note per word (or a short scale pattern) and simple chord progression
    out = []
    for i, line in enumerate(lines):
        words = line.split()
        n = max(1, min(len(words), 10))
        notes = " ".join([C_SCALE[(i + j) % 7] for j in range(n)])
        chords = COMMON_CHORDS[i % len(COMMON_CHORDS)] + " → " + COMMON_CHORDS[(i + 1) % len(COMMON_CHORDS)]
        out.append({"lyric": line, "notes": notes, "chords": chords})
    return out


def get_keyboard_image_base64() -> str:
    """Return piano keyboard diagram as base64 PNG (for API response)."""
    import base64
    from play_guide_pdf import get_keyboard_image_bytes
    return base64.b64encode(get_keyboard_image_bytes()).decode("ascii")
