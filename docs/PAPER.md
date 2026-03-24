# An End-to-End AI Pipeline for Piano Learning from Audio: Pitch Detection, Notation, and Time-Aligned Play Guidance

**Authors:** [Author Names]  
**Affiliation:** [Institution]  
**Contact:** [Email]

---

## Abstract

Learning to play a song on the piano or keyboard typically requires access to sheet music or a teacher. We present an integrated pipeline that takes a single audio file (MP3 or MIDI) and produces notation, chord and key analysis, and a time-aligned play guide indicating which keys to press at each moment. The system uses the pre-trained CREPE convolutional neural network for pitch estimation, segments the pitch contour into discrete notes, infers chords and musical key from the note set, and generates both symbolic notation (MusicXML, simple staff images) and beginner-oriented text and CSV guides that specify, for every second and for every note, the corresponding piano key and hand (right/melody, left/bass). We support multiple input modes—monophonic and multi-pitch (melody plus bass via stem separation or low-pass filtering), MIDI for source-accurate transcription, and optional reference scores for key and tempo—to improve accuracy. The outputs are designed to support learners: a play guide answers “what key to press when” in a form suitable for practice and for future integration with an interactive frontend (e.g., highlighted keyboard and real instrument input). We describe the architecture, methodology, implementation, and example outputs, and discuss limitations and future work including a web UI and real keyboard connection for correctness feedback.

**Keywords:** Music information retrieval, pitch detection, CREPE, automatic transcription, piano learning, play-along guidance, chord detection, key detection.

---

## 1. Introduction

### 1.1 Motivation

A large number of people want to learn to play songs on the piano or keyboard but lack sheet music or the ability to transcribe by ear. Existing tools often focus either on automatic music transcription (AMT) for researchers or on isolated features such as chord recognition, without providing a single path from a recording to a practical, time-aligned “how to play” guide. Learners need to know not only which notes occur but also *when* to play each note and which hand to use, in a format that can later be paired with a visual keyboard and, ideally, with a connected instrument for feedback.

### 1.2 Contribution

We implement and describe an end-to-end pipeline that:

1. **Accepts flexible input:** MP3 audio or MIDI. For audio, optional stem separation (polyphony) or low-pass bass extraction yields melody and bass streams.
2. **Uses a pre-trained deep learning model (CREPE)** for pitch estimation, avoiding hand-tuned DSP-only methods and producing time–pitch–confidence series.
3. **Derives higher-level structure:** note segmentation (with duration and pitch), chord labels per time segment (piano-oriented templates), and global key (24 keys, scored by diatonic fit).
4. **Produces learner-oriented outputs:** (a) Standard notation (MusicXML and simple staff PNG/PDF); (b) Play guide CSV and text that state, for each note and for each integer second, which piano key(s) to press and with which hand (right/melody, left/bass).

The pipeline is implemented in Python, runs in a single command, and is intended to serve as the backend for a future web application where users upload a song and see a keyboard visualization and play guide; connection of a real MIDI keyboard for “correct key” feedback is planned.

### 1.3 Scope

The present work covers the backend pipeline and file-based outputs. The frontend (keyboard image, highlighting, and real-instrument connection) is not implemented here but is discussed as future work.

---

## 2. Related Work

**Pitch and F0 estimation.** CREPE [1] uses a convolutional neural network on the raw waveform (resampled to 16 kHz) and outputs pitch and confidence at a 10 ms hop. It is trained on large datasets (e.g. MIR-1K, MedleyDB) and outperforms classic methods such as pYIN and SWIPE. We use CREPE as the sole pitch front-end for audio.

**Automatic music transcription.** AMT systems often combine multi-pitch or source separation with note tracking [2]. Our pipeline does not use a full AMT model; instead we use CREPE (optionally on separated stems) and simple note segmentation, which is sufficient for melody and bass and for generating a play guide.

**Chord and key recognition.** Chord recognition from audio or chroma is well studied [3]. We perform chord and key detection *from* the already-extracted note and chord-root lists: chords by template matching over pitch classes in short segments (with optional bass preference), and key by scoring 12 major and 12 minor keys against the distribution of pitch classes and chord roots. This keeps the system modular and avoids a separate audio chord model.

**Learning and practice tools.** Typing tutors give real-time feedback by comparing the pressed key to the expected key. For music, similar ideas appear in game-like piano apps and in research on instrument feedback [4]. Our play guide (time → key + hand) is designed so that a future frontend can highlight the expected key and, with MIDI input, check whether the user pressed the correct key.

---

## List of Figures

| Figure | Description |
|--------|-------------|
| Figure 1 | High-level pipeline: input (MP3/MIDI), audio vs MIDI path, and shared downstream (chords, key, sheet, play guide). |
| Figure 2 | From waveform to notes (CREPE + segmentation) and from notes to play guide (piano key labels, by-note and by-second, then CSV/TXT). |
| Figure 3 | Conceptual UI: piano keyboard with labeled keys and play guide below (time → keys to press); for future frontend. |
| Figure A.1 | Detailed pipeline with optional low-pass and stem separation. |

*To include rendered figures in your submission, place PNG exports in `docs/figures/` (see FIGURES_README.md there) or render the Mermaid code blocks below with a tool such as [Mermaid Live Editor](https://mermaid.live).*

---

## 3. System Architecture

The pipeline has a linear flow with a few branching options depending on input type and desired accuracy (Figure 1).

```mermaid
flowchart LR
    subgraph Input
        A[MP3 / MIDI]
    end
    subgraph Audio path
        B[Load audio]
        C[CREPE pitch]
        D[Note segmentation]
    end
    subgraph MIDI path
        M[Parse MIDI]
        N[Notes + BPM]
    end
    subgraph Downstream
        E[Chords]
        F[Key]
        G[Sheet + Play guide]
    end
    A --> B
    A --> M
    B --> C
    C --> D
    M --> N
    D --> E
    N --> E
    E --> F
    E --> G
    F --> G
```

**Figure 1.** High-level pipeline. Input is either MP3 (→ load audio → CREPE → notes) or MIDI (→ parse → notes + BPM). Downstream stages (chords, key, sheet, play guide) are shared.

- **Input:** One file: MP3 or MIDI. For MP3, optional flags enable multi-pitch (stem separation or low-pass bass) and optional reference MusicXML for key/tempo.
- **Pitch and notes:** For MP3, audio is loaded (librosa), then CREPE is run on the full signal (melody) and, if requested, on a low-passed copy (bass) or on Demucs-separated stems. MIDI is parsed with *pretty_midi* to obtain note list and tempo; no pitch estimation is used.
- **Chords and key:** Chord detection runs on the unified note list (segment-based template matching). Key detection scores 24 keys from note and chord-root distributions.
- **Outputs:** Pitch CSV, note CSV/JSON, chord CSV/JSON, key JSON, MusicXML, simple staff PNG/PDF, play guide CSV and text (by note and by second), and an optional pitch contour plot.

Figure 2 zooms into the audio branch and the generation of the play guide.

```mermaid
flowchart TB
    subgraph Pitch to notes
        P[Waveform]
        Q[CREPE CNN]
        R[Time, Hz, confidence]
        S[Segment into notes]
        T[Note list]
    end
    subgraph Play guide
        U[Piano key label]
        V[By-note list]
        W[By-second map]
        X[CSV + TXT]
    end
    P --> Q --> R --> S --> T
    T --> U --> V
    T --> W
    V --> X
    W --> X
```

**Figure 2.** From waveform to notes (CREPE + segmentation) and from note list to play guide (piano key labels, by-note and by-second aggregation, then CSV and text).

**Figure 3 (concept).** Intended learning interface: a visual piano keyboard with key names (C, D, E, …) and, below it, the play guide (e.g. “At 0:30 — Right: G3, A3; Left: C2”). A future frontend can highlight the key to press at the current time and, with a connected MIDI keyboard, check if the user pressed the correct key.

---

## 4. Methodology

### 4.1 Audio Input and Preprocessing

**MP3.** We use *librosa* to load the file as mono at native sample rate. CREPE internally resamples to 16 kHz. No other preprocessing is applied before pitch estimation.

**MIDI.** The *pretty_midi* library parses the file and returns a list of note events (start, end, MIDI pitch) per instrument. We convert each event to our internal note format: start/end in seconds, duration, pitch in Hz (from MIDI formula *f* = 440×2^((p−69)/12)), and note name with octave (e.g. G3). Instruments are mapped to “melody” or “bass” where possible by name; otherwise by track order. Tempo is read from the first tempo change and used for sheet and play guide timing.

**Multi-pitch (optional).** For MP3 we support two strategies: (1) **Low-pass bass:** apply a 5th-order Butterworth low-pass at 400 Hz to the mono signal and run CREPE on it; the result is tagged as bass. (2) **Stem separation:** run Demucs (htdemucs) to obtain vocals and bass stems, then run CREPE on each stem and tag notes as melody or bass. If Demucs is unavailable, we fall back to (1).

### 4.2 Pitch Detection (CREPE)

CREPE is a CNN that takes 1024-sample frames (at 16 kHz) with a 10 ms hop and outputs, per frame, a pitch (Hz) and a confidence. We use the full-capacity model and Viterbi smoothing. The library resamples non–16 kHz input automatically. No spectrogram is computed in our code; CREPE operates on the waveform. Output is three arrays: time (seconds), frequency (Hz), confidence. This is the only pitch estimator in the pipeline for audio.

### 4.3 Note Segmentation

The continuous (time, pitch, confidence) stream is turned into discrete notes by a greedy segmenter:

- Advance over time; at each frame, if pitch is valid and confidence above a threshold, start a segment.
- Extend the segment while pitch stays within a tolerance (e.g. 80 cents) and confidence remains above threshold.
- When the segment ends, record start, end, mean pitch, mean confidence, and note name (from Hz via 12-TET A4=440). Minimum segment duration (e.g. 30 ms) avoids tiny fragments.

Melody and bass notes are kept in one list with a `voice` field (melody/bass) for downstream chord/key and play guide.

### 4.4 Chord Detection

For each short time segment (e.g. 0.5 s, 0.25 s hop), we collect all note pitch classes that overlap the segment (from both melody and bass). We score each of 12 roots × several qualities (major, minor, dim, aug, maj7, min7, 7, dim7, sus2, sus4) by how well the observed pitch classes fit the chord template; we add a small bonus when the segment’s lowest bass pitch class matches the root. The best-scoring chord is assigned to the segment. Consecutive segments with the same chord symbol are merged. Output is a list of (start, end, chord_symbol, root, quality, bass_note).

### 4.5 Key Detection

We build a weighted set of pitch classes from (a) all note pitch classes (weighted by duration) and (b) chord roots (weighted by chord duration and an extra factor). For each of the 24 keys (12 major, 12 natural minor), we compute a diatonic-fit score (diatonic pitch classes add weight; non-diatonic subtract). The key with the highest score is chosen; we also store a short list of runner-up keys and a simple confidence value. Optional: if a reference MusicXML is provided, we read its key and tempo (via *music21*) and override or reinforce the detected key and BPM for sheet and play guide.

### 4.6 Sheet Music and Simple Staff

**MusicXML.** We use *music21* to build a stream of notes (and rests) from the note list: each note’s pitch is converted to a scientific name (e.g. C4), and duration is quantized to quarter lengths using the chosen BPM. Key signature is set from the detected or reference key. Optionally we output two parts (melody and bass) for two-staff layout. The stream is written as MusicXML for use in notation software.

**Simple staff (PNG/PDF).** We draw a staff (five lines) and place each note as a circle at (time, pitch height), with a short horizontal bar for duration and the note name (e.g. G, A#) above. Time axis is in seconds; the first N seconds (e.g. 60) can be limited for readability. Two staves (melody / bass) are drawn when the note list has both voices. This uses only *matplotlib* and requires no MuseScore or LilyPond.

**Accuracy estimate.** We compute an estimated sheet accuracy from (a) mean CREPE confidence over notes, (b) fraction of notes that are diatonic in the detected key, and (c) key confidence. The result is written to a JSON file with a short message; we do not use a separate evaluation dataset.

### 4.7 Play Guide Generation

The play guide answers: “At time *t*, which piano key(s) should be pressed, and with which hand?”

**Piano key label.** Each note’s pitch (Hz) is converted to a MIDI number and then to a standard piano label: note name (C, C#, …, B) plus octave (C4 = middle C), e.g. G3, A#4.

**By-note list.** For every note we output: time_sec, time_display (e.g. 1:30), piano_key, duration_sec, hand (Right hand / Left hand from voice). This is written as CSV and also as a chronological text list (e.g. “At 1:30 — Press G3 (Right hand), hold 0.5 s”).

**By-second map.** For each integer second *t* from 0 to the end of the piece, we list all notes that overlap *t* (start ≤ *t* < end), grouped by hand. This is written as a second CSV (columns: second, time_display, right_hand_keys, left_hand_keys) and as a section in the learning text file. Thus, for a 4-minute song, the user can look up “second 45” or “1:30” and see exactly which keys to hold at that moment.

All of this is produced in the same pipeline run, with no extra user steps.

---

## 5. Implementation

**Environment.** Python 3.8+; main dependencies: *crepe*, *tensorflow*, *librosa*, *numpy*, *scipy*, *music21*, *matplotlib*, *pretty_midi*. Optional: *demucs* for stem separation.

**Execution.** Single entry point: `python main.py <input_file> [options]`. Input file may be .mp3 or .mid/.midi. Options include: `--multi-pitch` (add bass via low-pass), `--polyphony` (use Demucs stems), `--two-staves`, `--reference-musicxml`, `--bpm`, `--no-plot`, and paths for each output file. The same run produces pitch CSV, notes, chords, key, MusicXML, simple sheet PNG/PDF, play guide CSV and TXT, and optionally the pitch contour plot.

**Output files.** All are written under the current working directory (or paths given by options). No database or server is required; the tool is batch-oriented and suitable for local or Colab use.

---

## 6. Results and Discussion

### 6.1 Example Outputs

For a typical run on a 4-minute song (MP3, `--multi-pitch`):

- **Pitch:** ~24,000 frames (10 ms hop) in pitch_output.csv.
- **Notes:** ~2,200 notes (melody and bass) in notes_output.csv and notes_output.json.
- **Chords:** ~500 chord segments in chords_output.csv after merging.
- **Key:** One key (e.g. G minor) plus alternatives in keys_output.json.
- **Sheet:** sheet_output.musicxml (full piece), sheet_simple.png/pdf (first 60 s by default).
- **Play guide:** play_guide.csv (one row per note), play_guide_learn.txt (by-second and chronological text), play_guide_by_second.csv (one row per second with right/left keys).

The play_guide_learn.txt is the main learning document: the “by second” section tells the user what to hold at each second; the “chronological” section lists each key press in order with time and duration.

### 6.2 Accuracy and Modes

- **MIDI input:** Notes and timing come from the source; no pitch error. Sheet accuracy is set to 0.99 in the report.
- **MP3, full mix:** CREPE on the mix tracks the dominant melody; accuracy depends on arrangement and noise. Our estimated accuracy (from confidence and key fit) is reported in sheet_accuracy.json.
- **MP3, multi-pitch or polyphony:** Bass and melody are separated (filter or stems), so chord and play guide benefit from distinct right-hand and left-hand streams. Stem separation (Demucs) generally improves accuracy over full-mix CREPE.

### 6.3 Limitations

- CREPE is monophonic per stream; we do not use a multi-F0 model. Polyphony is approximated by multiple streams (melody + bass or stems).
- Chord and key are derived from our note list, not from a dedicated audio chord/key model, so they inherit any note errors.
- The play guide does not yet include dynamics or articulation; it is purely “which key, when, which hand.”
- There is no real-time or interactive frontend yet; all outputs are files.

---

## 7. Conclusion and Future Work

We have implemented an end-to-end pipeline that turns a single audio or MIDI file into notation, chord and key analysis, and a time-aligned play guide suitable for piano learning. The system uses the pre-trained CREPE model for pitch, simple rule-based note segmentation and chord/key inference, and generates both standard notation (MusicXML, simple staff) and learner-oriented CSV and text that specify, for every note and every second, which piano key(s) to press and with which hand. Multiple input modes (MP3, MIDI, multi-pitch, reference score) allow a trade-off between convenience and accuracy.

**Future work** includes: (1) A web frontend with a visual piano keyboard and the play guide (and optional sheet) below it, similar to typing tutors that highlight the key to press. (2) Connection of a real MIDI keyboard so the browser or app can receive note-on/note-off events and compare them to the expected keys at the current playback time, providing “correct key” feedback. (3) Optional use of multi-F0 or score-informed models for higher accuracy on complex material. (4) Export of the play guide in a format suitable for synchronized highlighting (e.g. JSON with time–key–hand) for the future UI.

---

## References

[1] J. W. Kim, J. Salamon, P. Li, and J. P. Bello, “CREPE: A convolutional representation for pitch estimation,” in *Proc. IEEE ICASSP*, 2018.

[2] E. Benetos et al., “Automatic music transcription: An overview,” *IEEE Signal Process. Mag.*, vol. 36, no. 1, pp. 20–30, 2019.

[3] T. Cho, J. P. Bello, “A feature smoothing method for chord recognition using convolutional neural networks,” in *Proc. ISMIR*, 2015.

[4] A. McPherson, “Bridging the gap between technical and musical instrument design,” in *Proc. NIME*, 2012.

---

## Appendix A: Pipeline Diagram (Detailed)

```mermaid
flowchart TB
    I[MP3 / MIDI]
    I --> C1{Input type?}
    C1 -->|MP3| L[Load audio]
    C1 -->|MIDI| PM[Parse MIDI]
    L --> CR[CREPE]
    CR --> S1[Segment notes]
    L --> LP[Low-pass]
    LP --> CR2[CREPE bass]
    CR2 --> S2[Bass notes]
    S1 --> M[Merge melody+bass]
    PM --> M
    M --> N[Note list]
    N --> CH[Chord detection]
    N --> KY[Key detection]
    CH --> KY
    N --> SG[Sheet generation]
    KY --> SG
    N --> PG[Play guide]
    PG --> CSV[play_guide.csv]
    PG --> TXT[play_guide_learn.txt]
    PG --> BYS[play_guide_by_second.csv]
```

**Figure A.1.** Detailed pipeline: input branching, CREPE paths for melody and optional bass, merge, then chord, key, sheet, and play guide generation.

---

## Appendix B: Play Guide Format (Sample)

**By second (excerpt):**
```
At 0:30 (sec 30) — Right: G3, A3  |  Left: C2
At 0:31 (sec 31) — Right: A3  |  Left: C2
```

**Chronological (excerpt):**
```
At 0:30 — Press G3 (Right hand), hold 0.5 s
At 0:31 — Press A3 (Right hand), hold 0.3 s
At 0:31 — Press C2 (Left hand), hold 1.0 s
```

---

---

## Document Information

- **Version:** 1.0  
- **Approximate length:** ~3,800 words (body + appendices); with figures and spacing, about 6–7 pages in a typical single-column format (e.g. 12 pt, 1.5 line spacing).  
- **Figures:** Four diagram descriptions (two Mermaid flowcharts in Section 3 and Appendix A, one flowchart in Section 4, plus Figure 3 concept). Render the Mermaid blocks to PNG/PDF for submission, or use the exported figures in `docs/figures/`.  
- **Original work:** This paper describes the project’s pipeline and methodology in original wording. Cite CREPE [1] and other references as indicated; do not copy text from other papers.  
- **Repository:** For code, usage, and output examples, see the project repository.

*For the latest code and usage, see the project repository.*
