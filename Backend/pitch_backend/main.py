#!/usr/bin/env python3
"""
Pitch detection backend using CREPE (pre-trained deep learning model).

Run:
    python main.py song.mp3
    python main.py song.mp3 --multi-pitch        # melody + bass notes
    python main.py song.mid                       # MIDI input = best accuracy (no pitch guess)
    python main.py song.mp3 --polyphony          # stem separation + CREPE per stem (better accuracy)
    python main.py song.mp3 --reference-musicxml score.xml  # use existing score for key/tempo

Output:
    pitch_output.csv   — time (s), pitch_hz, confidence
    pitch_contour.png  — optional plot (use --no-plot to skip)
    notes_output.csv   — note representation (start, end, pitch_hz, note_name, ...)
    notes_output.json  — same notes as JSON (with optional voice: melody/bass)
    chords_output.csv  — chord detection for piano/keyboard (start, end, chord_symbol, root, quality, bass_note)
    chords_output.json — same chords as JSON
    keys_output.json         — detected key (key_name, root, scale, confidence, alternatives)
    sheet_output.musicxml    — sheet music (optional: open in MuseScore/LilyPond)
    sheet_simple.png / .pdf  — simple staff with note names (no MuseScore; beginner-friendly)
    play_guide.csv           — when to press each key (time, piano_key, hand, duration)
    play_guide_learn.txt      — learning guide: by second + chronological (how to play the song)
    play_guide_by_second.csv  — for each second, which keys to hold (right/left hand)
    sheet_accuracy.json      — estimated sheet accuracy and tips (see ACCURACY_GUIDE.md)

DEEP LEARNING: This script uses CREPE, a convolutional neural network (CNN)
trained on large audio datasets (MIR-1K, Bach10, RWC-Synth, MedleyDB, etc.)
for monophonic pitch estimation. All pitch values are produced by the neural
network's forward pass—no autocorrelation, YIN, or other DSP-only methods.

WHY CREPE: CREPE operates on raw waveform and outperforms traditional
pitch trackers (e.g. pYIN, SWIPE). It provides pitch in Hz plus confidence
per frame, and is well-suited for Colab/local Python backends.
"""

import argparse
import csv
import sys
from pathlib import Path

import numpy as np

from notes import segment_into_notes, save_notes_csv, save_notes_json
from chords import detect_chords, merge_consecutive_same_chords, save_chords_csv, save_chords_json
from keys import detect_key, save_keys_json
from sheet_music import generate_sheet
from simple_sheet import render_simple_sheet
from play_guide import generate_play_guide
from play_guide_pdf import render_musical_sheet_pdf_with_sections, render_musical_sheet_png
from play_guide_docx import render_musical_sheet_docx

# ---------------------------------------------------------------------------
# Step 1: Load audio from .mp3 (librosa supports mp3 via audioread backend)
# ---------------------------------------------------------------------------
def load_audio(mp3_path: str):
    """Load .mp3 file as mono float array and sample rate."""
    try:
        import librosa
    except ImportError:
        print("librosa is required to load .mp3. Install: pip install librosa", file=sys.stderr)
        sys.exit(1)
    path = Path(mp3_path)
    if not path.exists():
        print(f"File not found: {mp3_path}", file=sys.stderr)
        sys.exit(1)
    if path.suffix.lower() != ".mp3":
        print("Input must be an .mp3 file.", file=sys.stderr)
        sys.exit(1)
    # Load as mono; sr=None keeps native rate (CREPE resamples to 16 kHz internally)
    y, sr = librosa.load(str(path), sr=None, mono=True)
    return y, sr


# ---------------------------------------------------------------------------
# Step 2 & 3: Run pre-trained CREPE model (DEEP LEARNING happens here)
# ---------------------------------------------------------------------------
def run_crepe(audio: np.ndarray, sample_rate: int, viterbi: bool = True):
    """
    Run the pre-trained CREPE CNN on the audio.
    CREPE resamples to 16 kHz if needed and runs the neural network.
    Returns: time (s), pitch (Hz), confidence.
    """
    try:
        import crepe
    except ImportError:
        print("crepe is required. Install: pip install crepe", file=sys.stderr)
        sys.exit(1)
    # Deep learning: crepe.predict runs the pre-trained CNN (TensorFlow/Keras).
    # No autocorrelation or YIN—pitch comes from the model's output layer.
    time, frequency, confidence, activation = crepe.predict(
        audio, sample_rate, viterbi=viterbi, model_capacity="full"
    )
    return time, frequency, confidence


# ---------------------------------------------------------------------------
# Multi-pitch: bass detection via low-pass + CREPE (same pre-trained model)
# ---------------------------------------------------------------------------
def extract_bass_audio(audio: np.ndarray, sample_rate: int, cutoff_hz: float = 400.0):
    """Low-pass filter to isolate bass; CREPE on this gives bass F0."""
    try:
        from scipy import signal
    except ImportError:
        print("scipy is required for --multi-pitch. Install: pip install scipy", file=sys.stderr)
        sys.exit(1)
    nyq = sample_rate / 2.0
    normalized_cutoff = min(cutoff_hz / nyq, 0.99)
    order = 5
    sos = signal.butter(order, normalized_cutoff, btype="low", output="sos")
    return signal.sosfiltfilt(sos, audio)


# ---------------------------------------------------------------------------
# Step 4 & 5: Save CSV and optional pitch contour plot
# ---------------------------------------------------------------------------
def save_csv(out_path: str, time: np.ndarray, pitch_hz: np.ndarray, confidence: np.ndarray):
    """Save results to pitch_output.csv: time, pitch_hz, confidence."""
    with open(out_path, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["time", "pitch_hz", "confidence"])
        for t, p, c in zip(time, pitch_hz, confidence):
            w.writerow([f"{t:.4f}", f"{float(p):.4f}", f"{float(c):.6f}"])
    print(f"Saved: {out_path}")


def plot_pitch_contour(
    out_path: str,
    time: np.ndarray,
    pitch_hz: np.ndarray,
    confidence: np.ndarray,
    title: str = "Pitch contour (CREPE)",
):
    """Optional: plot pitch (Hz) over time; mask low-confidence regions if desired."""
    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
    except ImportError:
        print("matplotlib not installed; skipping plot.", file=sys.stderr)
        return
    fig, ax = plt.subplots(figsize=(12, 4))
    # Unvoiced / very low confidence often reported as 0 Hz or NaN; filter for cleaner plot
    valid = (confidence > 0.1) & (pitch_hz > 0) & np.isfinite(pitch_hz)
    ax.plot(time[valid], pitch_hz[valid], color="steelblue", linewidth=0.8, label="pitch (Hz)")
    ax.set_xlabel("Time (s)")
    ax.set_ylabel("Pitch (Hz)")
    ax.set_title(title)
    ax.grid(True, alpha=0.3)
    ax.legend(loc="upper right")
    fig.tight_layout()
    fig.savefig(out_path, dpi=150)
    plt.close(fig)
    print(f"Saved plot: {out_path}")


def main():
    parser = argparse.ArgumentParser(
        description="Pitch detection from .mp3 using pre-trained CREPE (deep learning)."
    )
    parser.add_argument(
        "input_file",
        type=str,
        help="Path to input .mp3 or .mid/.midi file (MIDI gives best accuracy)",
    )
    parser.add_argument(
        "--no-plot",
        action="store_true",
        help="Do not generate pitch contour plot",
    )
    parser.add_argument(
        "--output-csv",
        type=str,
        default="pitch_output.csv",
        help="Output CSV path (default: pitch_output.csv)",
    )
    parser.add_argument(
        "--output-plot",
        type=str,
        default="pitch_contour.png",
        help="Output plot path (default: pitch_contour.png)",
    )
    parser.add_argument(
        "--multi-pitch",
        action="store_true",
        help="Also detect bass (low-pass + CREPE) and output melody + bass notes",
    )
    parser.add_argument(
        "--output-notes-csv",
        type=str,
        default="notes_output.csv",
        help="Output notes CSV (default: notes_output.csv)",
    )
    parser.add_argument(
        "--output-notes-json",
        type=str,
        default="notes_output.json",
        help="Output notes JSON (default: notes_output.json)",
    )
    parser.add_argument(
        "--output-chords-csv",
        type=str,
        default="chords_output.csv",
        help="Output chords CSV for piano/keyboard (default: chords_output.csv)",
    )
    parser.add_argument(
        "--output-chords-json",
        type=str,
        default="chords_output.json",
        help="Output chords JSON (default: chords_output.json)",
    )
    parser.add_argument(
        "--chord-segment-sec",
        type=float,
        default=0.5,
        help="Chord segment duration in seconds (default: 0.5)",
    )
    parser.add_argument(
        "--output-keys-json",
        type=str,
        default="keys_output.json",
        help="Output key detection JSON (default: keys_output.json)",
    )
    parser.add_argument(
        "--output-musicxml",
        type=str,
        default="sheet_output.musicxml",
        help="Output sheet music MusicXML (default: sheet_output.musicxml)",
    )
    parser.add_argument(
        "--output-sheet-accuracy-json",
        type=str,
        default="sheet_accuracy.json",
        help="Output sheet accuracy report JSON (default: sheet_accuracy.json)",
    )
    parser.add_argument(
        "--bpm",
        type=float,
        default=120.0,
        help="Tempo in BPM for sheet note durations (default: 120)",
    )
    parser.add_argument(
        "--two-staves",
        action="store_true",
        help="Write melody + bass on two staves (use with --multi-pitch or MIDI)",
    )
    parser.add_argument(
        "--polyphony",
        action="store_true",
        help="Use stem separation (Demucs) + CREPE per stem for better accuracy (requires: pip install demucs)",
    )
    parser.add_argument(
        "--reference-musicxml",
        type=str,
        default=None,
        metavar="PATH",
        help="Use existing MusicXML score for key and tempo (better sheet accuracy)",
    )
    parser.add_argument(
        "--output-simple-sheet-png",
        type=str,
        default="sheet_simple.png",
        help="Simple sheet image PNG (beginner-friendly, no MuseScore)",
    )
    parser.add_argument(
        "--output-simple-sheet-pdf",
        type=str,
        default="sheet_simple.pdf",
        help="Simple sheet PDF (beginner-friendly)",
    )
    parser.add_argument(
        "--output-simple-sheet-docx",
        type=str,
        default="sheet_simple.docx",
        help="Musical sheet as Word document (.docx)",
    )
    parser.add_argument(
        "--simple-sheet-seconds",
        type=float,
        default=60,
        help="Show first N seconds on simple sheet (default: 60)",
    )
    parser.add_argument(
        "--output-play-guide-csv",
        type=str,
        default="play_guide.csv",
        help="Play guide CSV: time, piano_key, duration, hand",
    )
    parser.add_argument(
        "--output-play-guide-learn",
        type=str,
        default="play_guide_learn.txt",
        help="Play guide learning text (by second + chronological)",
    )
    parser.add_argument(
        "--output-play-guide-by-second",
        type=str,
        default="play_guide_by_second.csv",
        help="Play guide by second: each second, which keys to hold",
    )
    parser.add_argument(
        "--output-dir",
        type=str,
        default="Output file",
        metavar="DIR",
        help="Put all output files in this folder (default: Output file)",
    )
    args = parser.parse_args()

    # Put all outputs in the output folder (created if missing)
    output_dir = Path(args.output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    for attr in (
        "output_csv", "output_plot", "output_notes_csv", "output_notes_json",
        "output_chords_csv", "output_chords_json", "output_keys_json",
        "output_musicxml", "output_sheet_accuracy_json",
        "output_simple_sheet_png", "output_simple_sheet_pdf", "output_simple_sheet_docx",
        "output_play_guide_csv", "output_play_guide_learn", "output_play_guide_by_second",
    ):
        val = getattr(args, attr, None)
        if val and not Path(val).is_absolute():
            setattr(args, attr, str(output_dir / Path(val).name))
    print(f"Output folder: {output_dir.resolve()}", file=sys.stderr)

    input_path = Path(args.input_file)
    if not input_path.exists():
        print(f"File not found: {args.input_file}", file=sys.stderr)
        sys.exit(1)
    suffix = input_path.suffix.lower()
    is_midi = suffix in (".mid", ".midi")
    is_mp3 = suffix == ".mp3"
    if not is_midi and not is_mp3:
        print("Input must be .mp3 or .mid/.midi", file=sys.stderr)
        sys.exit(1)

    all_notes = []
    chord_list = []
    key_result = {}
    time, pitch_hz, confidence = None, None, None
    audio, sr = None, None
    bpm_sheet = args.bpm
    source_mode = "audio"  # "audio" | "midi" | "polyphony"

    # ----- MIDI input: notes from MIDI (best accuracy) -----
    if is_midi:
        print("Loading MIDI (source accuracy for sheet)...")
        try:
            from midi_io import load_midi
            all_notes, bpm_midi, _ = load_midi(str(input_path))
            if bpm_midi and bpm_midi > 0:
                bpm_sheet = bpm_midi
            source_mode = "midi"
            print(f"Loaded {len(all_notes)} notes from MIDI, BPM={bpm_sheet:.0f}")
        except ImportError as e:
            print(f"MIDI support requires pretty_midi: pip install pretty_midi — {e}", file=sys.stderr)
            sys.exit(1)
        save_notes_csv(args.output_notes_csv, all_notes, voice=None)
        save_notes_json(args.output_notes_json, all_notes, voice=None)
        print("Generating play guide (when to press each key)...")
        generate_play_guide(all_notes, args.output_play_guide_csv, args.output_play_guide_learn, args.output_play_guide_by_second, title=f"How to play: {input_path.stem}")
        chord_list = detect_chords(all_notes, segment_hop_sec=args.chord_segment_sec / 2, segment_duration_sec=args.chord_segment_sec)
        chord_list = merge_consecutive_same_chords(chord_list)
        for c in chord_list:
            c.pop("bass_pc", None)
        save_chords_csv(args.output_chords_csv, chord_list)
        save_chords_json(args.output_chords_json, chord_list)
        key_result = detect_key(all_notes, chord_list, use_notes=True, use_chords=True, chord_weight=1.5)
        save_keys_json(args.output_keys_json, key_result)
        # Sheet with MIDI source = high accuracy
        try:
            generate_sheet(all_notes, key_result, args.output_musicxml, args.output_sheet_accuracy_json, chords=chord_list, bpm=bpm_sheet, two_staves=args.two_staves)
            # Override accuracy to reflect MIDI source
            import json
            with open(args.output_sheet_accuracy_json) as f:
                acc = json.load(f)
            acc["source"] = "midi"
            acc["estimated_accuracy"] = 0.99
            acc["message"] = "Notes from MIDI (no pitch guessing). Sheet reflects source accuracy. See ACCURACY_GUIDE.md."
            with open(args.output_sheet_accuracy_json, "w") as f:
                json.dump(acc, f, indent=2)
        except ImportError as e:
            print(f"Sheet generation skipped (install music21): {e}", file=sys.stderr)
        try:
            render_simple_sheet(all_notes, key_result, args.output_simple_sheet_png, args.output_simple_sheet_pdf, bpm=bpm_sheet, max_duration_sec=args.simple_sheet_seconds, two_staves=args.two_staves, title="Sheet (beginner-friendly) — no MuseScore needed")
        except Exception as e:
            print(f"Simple sheet skipped: {e}", file=sys.stderr)
        # Musical sheet PDF: keyboard at top + INTRO/VERSE/CHORUS note sequences (desired format)
        try:
            render_musical_sheet_pdf_with_sections(
                all_notes,
                args.output_simple_sheet_pdf,
                title=f"How to play — {input_path.stem}",
            )
        except Exception as e:
            print(f"Musical sheet PDF (keyboard + play guide) skipped: {e}", file=sys.stderr)
        # Musical sheet PNG (same format as reference: keyboard + sections) — overwrites staff PNG
        try:
            render_musical_sheet_png(
                all_notes,
                args.output_simple_sheet_png,
                title=f"How to play — {input_path.stem}",
            )
        except Exception as e:
            print(f"Musical sheet PNG skipped: {e}", file=sys.stderr)
        # Musical sheet DOCX (Word document)
        try:
            render_musical_sheet_docx(
                all_notes,
                args.output_simple_sheet_docx,
                title=f"How to play — {input_path.stem}",
            )
        except Exception as e:
            print(f"Musical sheet DOCX skipped: {e}", file=sys.stderr)
        print("Done.")
        return

    # ----- MP3: load audio -----
    print("Loading audio...")
    audio, sr = load_audio(str(input_path))
    print(f"Loaded: {len(audio)/sr:.2f} s, sr={sr} Hz")

    # ----- Polyphony: stem separation + CREPE per stem -----
    if args.polyphony:
        try:
            from stems import separate_stems_demucs, load_wav_mono
            out_stems = input_path.parent / "_stems" / input_path.stem
            stems = separate_stems_demucs(str(input_path), str(out_stems))
            if stems:
                vocals_path, bass_path = stems[0], (stems[1] if len(stems) > 1 else None)
                melody_notes = []
                bass_notes = []
                y_v, sr_v = load_wav_mono(vocals_path)
                if y_v is not None and sr_v:
                    print("Running CREPE on vocals stem...")
                    time_v, pitch_v, conf_v = run_crepe(y_v, sr_v, viterbi=True)
                    melody_notes = segment_into_notes(time_v, pitch_v, conf_v)
                    for n in melody_notes:
                        n["voice"] = "melody"
                if bass_path:
                    y_b, sr_b = load_wav_mono(bass_path)
                    if y_b is not None and sr_b:
                        print("Running CREPE on bass stem...")
                        time_b, pitch_b, conf_b = run_crepe(y_b, sr_b, viterbi=True)
                        bass_notes = segment_into_notes(time_b, pitch_b, conf_b, min_confidence=0.25)
                        for n in bass_notes:
                            n["voice"] = "bass"
                if melody_notes or bass_notes:
                    all_notes = list(melody_notes) + list(bass_notes)
                    all_notes.sort(key=lambda x: (x["start"], x.get("voice", "")))
                    source_mode = "polyphony"
                    if melody_notes:
                        save_csv(args.output_csv, time_v, pitch_v, conf_v)
                        time, pitch_hz, confidence = time_v, pitch_v, conf_v
                    elif bass_notes:
                        time, pitch_hz, confidence = time_b, pitch_b, conf_b
                        save_csv(args.output_csv, time_b, pitch_b, conf_b)
        except Exception as e:
            print(f"Polyphony (Demucs) failed, falling back to multi-pitch: {e}", file=sys.stderr)
            args.multi_pitch = True

    # ----- Default: CREPE on full (or multi-pitch bass) -----
    if not all_notes:
        print("Running CREPE (deep learning pitch detection)...")
        time, pitch_hz, confidence = run_crepe(audio, sr, viterbi=True)
        save_csv(args.output_csv, time, pitch_hz, confidence)
        melody_notes = segment_into_notes(time, pitch_hz, confidence)
        all_notes = list(melody_notes)
        if args.multi_pitch:
            print("Extracting bass band and running CREPE for bass pitch...")
            bass_audio = extract_bass_audio(audio, sr, cutoff_hz=400.0)
            time_b, pitch_b, conf_b = run_crepe(bass_audio, sr, viterbi=True)
            bass_notes = segment_into_notes(time_b, pitch_b, conf_b, min_confidence=0.25)
            for n in melody_notes:
                n["voice"] = "melody"
            for n in bass_notes:
                n["voice"] = "bass"
            all_notes = list(melody_notes) + list(bass_notes)
            all_notes.sort(key=lambda x: (x["start"], x.get("voice", "")))
        if time is None:
            time, pitch_hz, confidence = time_b, pitch_b, conf_b

    # Save notes
    save_notes_csv(args.output_notes_csv, all_notes, voice=None)
    save_notes_json(args.output_notes_json, all_notes, voice=None)

    # Play guide: at each time, which piano key(s) to press (for learning)
    print("Generating play guide (when to press each key)...")
    generate_play_guide(all_notes, args.output_play_guide_csv, args.output_play_guide_learn, args.output_play_guide_by_second, title=f"How to play: {input_path.stem}")

    # Chord detection
    print("Detecting chords from notes...")
    chord_list = detect_chords(all_notes, segment_hop_sec=args.chord_segment_sec / 2, segment_duration_sec=args.chord_segment_sec)
    chord_list = merge_consecutive_same_chords(chord_list)
    for c in chord_list:
        c.pop("bass_pc", None)
    save_chords_csv(args.output_chords_csv, chord_list)
    save_chords_json(args.output_chords_json, chord_list)

    # Key detection (optionally from reference score)
    print("Detecting key...")
    key_result = detect_key(all_notes, chord_list, use_notes=True, use_chords=True, chord_weight=1.5)
    if args.reference_musicxml:
        try:
            from reference_score import read_reference_musicxml
            ref = read_reference_musicxml(args.reference_musicxml)
            if ref.get("key_name"):
                key_result["key_name"] = ref["key_name"]
                key_result["root"] = ref.get("root", key_result.get("root"))
                key_result["scale"] = ref.get("scale", key_result.get("scale"))
                key_result["confidence"] = 1.0
            if ref.get("bpm"):
                bpm_sheet = ref["bpm"]
        except Exception as e:
            print(f"Reference score read failed: {e}", file=sys.stderr)
    save_keys_json(args.output_keys_json, key_result)

    # Sheet music
    print("Generating sheet music...")
    try:
        generate_sheet(all_notes, key_result, args.output_musicxml, args.output_sheet_accuracy_json, chords=chord_list, bpm=bpm_sheet, two_staves=args.two_staves)
        if source_mode == "polyphony":
            import json
            with open(args.output_sheet_accuracy_json) as f:
                acc = json.load(f)
            acc["source"] = "polyphony"
            acc["message"] = "Notes from stem separation + CREPE. Better accuracy than full mix. See ACCURACY_GUIDE.md."
            with open(args.output_sheet_accuracy_json, "w") as f:
                json.dump(acc, f, indent=2)
    except ImportError as e:
        print(f"Sheet generation skipped (install music21): {e}", file=sys.stderr)
    try:
        render_simple_sheet(all_notes, key_result, args.output_simple_sheet_png, args.output_simple_sheet_pdf, bpm=bpm_sheet, max_duration_sec=args.simple_sheet_seconds, two_staves=args.two_staves, title="Sheet (beginner-friendly) — no MuseScore needed")
    except Exception as e:
        print(f"Simple sheet skipped: {e}", file=sys.stderr)
    # Musical sheet PDF: piano keyboard at top + INTRO/VERSE/CHORUS note sequences (desired format)
    try:
        render_musical_sheet_pdf_with_sections(
            all_notes,
            args.output_simple_sheet_pdf,
            title=f"How to play — {input_path.stem}",
        )
    except Exception as e:
        print(f"Musical sheet PDF (keyboard + play guide) skipped: {e}", file=sys.stderr)
    # Musical sheet PNG (keyboard + sections format) — overwrites staff PNG for frontend display
    try:
        render_musical_sheet_png(
            all_notes,
            args.output_simple_sheet_png,
            title=f"How to play — {input_path.stem}",
        )
    except Exception as e:
        print(f"Musical sheet PNG skipped: {e}", file=sys.stderr)
    # Musical sheet DOCX (Word document)
    try:
        render_musical_sheet_docx(
            all_notes,
            args.output_simple_sheet_docx,
            title=f"How to play — {input_path.stem}",
        )
    except Exception as e:
        print(f"Musical sheet DOCX skipped: {e}", file=sys.stderr)

    # Optional pitch contour plot (audio only)
    if not args.no_plot and time is not None and pitch_hz is not None and confidence is not None:
        plot_pitch_contour(args.output_plot, time, pitch_hz, confidence, title=f"Pitch contour (CREPE) — {input_path.name}")

    print("Done.")


if __name__ == "__main__":
    main()
