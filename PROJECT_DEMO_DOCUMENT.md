# AI Music Assistant — Project Demonstration Document

This document explains the full process (in simple words) of how our project converts a **song input** into a **musical sheet** using the **CREPE deep-learning model** for pitch detection, followed by **note representation**, **chord detection**, **key detection**, and finally **sheet generation** (including the format with a **keyboard image on top** and **note sequences at the bottom**).

It is written so an average non‑technical reviewer can follow it end‑to‑end.

---

## 1) What the user does (simple)

1. The user selects and uploads a **song file** (example: MP3/WAV).
2. The system processes the audio and produces:
   - The **main melody notes** (what notes are being played/sung)
   - The **chords** (the harmony behind the notes)
   - The **key** (example: “C major”)
   - A **musical sheet** that helps you play it:
     - **Top**: a piano keyboard map (C–B keys)
     - **Bottom**: song sections (INTRO / VERSE / CHORUS…) with the note names to press

---

## 2) Big picture pipeline (one glance)

The end‑to‑end flow is shown in the image below.

**Pipeline image:** `assets/docs_project_flow.png`

---

## 3) Key idea: what is “pitch” and why we need it?

- **Pitch** is “how high or low a sound is.”
  - A deep bass note = low pitch
  - A whistle or high vocal note = high pitch

In music, pitch is usually described in two common ways:
- **Frequency (Hz)**: a scientific measurement (example: 440 Hz = the note A4)
- **Note name**: a musician-friendly label (example: A4, C#4, G3)

Our project first finds pitch as **frequency (Hz)** over time, then converts it into **note names** and a playable musical sheet.

---

## 4) Step-by-step explanation (song → musical sheet)

### Step A — Song input and preprocessing (making audio “clean” for analysis)

Songs can come in many formats (MP3, WAV, M4A…). They also have different:
- sample rates (how many audio samples per second)
- stereo/mono channels
- loudness levels

To make processing stable, we **standardize** the audio first:
- convert to **mono** (one channel)
- convert to a consistent sample rate (commonly **16 kHz** for pitch models)

**Why this matters (non-technical):**
Think of it like scanning documents. If every scan is a different size and resolution, your OCR results vary. Standardizing audio is the same idea.

---

### Step B — CREPE pitch detection (the deep learning part)

CREPE is a **pre-trained deep learning model** that listens to raw audio and outputs:
- **Pitch (Hz)** at each tiny moment in time
- **Confidence**: how sure it is about that pitch

#### What CREPE actually does (simple explanation)

1. The audio waveform is split into **very small slices** (for example, every 10 milliseconds).
2. For each slice, CREPE runs a trained neural network (a CNN) that recognizes patterns linked to pitch.
3. The network produces a pitch estimate and confidence.
4. A smoothing step (often called **Viterbi**) chooses a stable pitch path so results don’t jump randomly.

**CREPE explanation image:** `assets/docs_crepe_how_it_works.png`

#### Why deep learning helps here

Traditional pitch trackers (older methods) can struggle when:
- there is noise
- instruments overlap
- the singer changes tone

CREPE was trained on many examples, so it learns to recognize pitch patterns more robustly, even when the sound quality isn’t perfect.

#### What “confidence” means

Confidence answers: **“How sure is the model that the detected pitch is correct?”**
- High confidence: likely a real musical pitch
- Low confidence: could be noise, silence, drums, or multiple sounds at once

We use confidence later to ignore unreliable parts.

---

### Step C — Converting the pitch track into discrete notes (note representation)

After CREPE, we don’t yet have “notes.” We have a continuous pitch line over time:

Example (conceptually):
- 0.00s → 440 Hz
- 0.01s → 441 Hz
- 0.02s → 439 Hz
- ...

But musicians think in **notes** like:
- “Hold A4 for 0.5 seconds”
- “Then switch to G4”

So we do a **note segmentation** step:

1. **Remove unreliable frames**:
   - If confidence is below a threshold, we ignore it.
2. **Group consecutive frames** into a note if the pitch stays “almost the same.”
   - Pitch tolerance is defined in “cents” (tiny pitch steps).
3. For each group we compute:
   - start time
   - end time
   - average pitch in Hz
   - note name (A4, C#4…)
   - average confidence

**Why this is needed (non-technical):**
CREPE gives “a speedometer reading every few milliseconds.” We convert that into “driving segments,” like “you drove ~60 km/h for 10 seconds.”

---

### Step D — Chord detection (finding harmony)

Chords are groups of notes played together (or implied together) that create harmony.

Our project detects chords using a practical method:

1. Break the timeline into short windows (example: 0.5 seconds).
2. Collect all notes active in that window.
3. Convert them into **pitch classes** (C, C#, D… ignoring octave).
4. Compare the observed set with known chord templates, such as:
   - C major = {C, E, G}
   - A minor = {A, C, E}
   - G7 = {G, B, D, F}
5. Choose the best match and output a chord symbol (example: C, Am, G7, Fmaj7…).

#### Optional improvement: melody + bass helps chords

If we also estimate a **bass line** (low notes), chord root selection becomes easier.
That’s why the system may use a “bass voice” technique (for example, low‑pass filtering to emphasize low frequencies and running pitch detection again).

---

### Step E — Key detection (finding the overall scale)

The **key** is the “home scale” of the song (example: C major, A minor).

How we detect it:

1. Consider all 24 keys:
   - 12 major keys + 12 minor keys
2. For each key, compute which pitch classes belong to that scale.
3. Score how well the song’s notes and chord roots fit:
   - notes in the scale increase the score
   - notes outside the scale reduce it
4. Choose the highest score as the detected key.

This provides:
- the best key (example: “C major”)
- a confidence score
- alternative candidates (top 2–3)

**Why key matters:**
It helps produce a sheet that feels musically consistent and readable (and can improve note spelling and overall accuracy).

---

### Step F — Musical sheet generation (the final output)

Once we have:
- Notes (what to play, with timings)
- Chords (harmony labels)
- Key (overall scale)

We generate outputs in two main “viewer-friendly” formats:

#### Output 1 — MusicXML (standard notation exchange format)

MusicXML is a widely supported format that can be opened in:
- MuseScore
- Finale
- Sibelius

This is good when you want professional notation editing and printing.

#### Output 2 — Beginner-friendly “simple sheet” (PDF/PNG)

This creates a staff-like view that:
- places notes over time
- shows note names (C, D, F#, …)
- is easy to read without special music software

#### Output 3 — The demonstration sheet format (keyboard on top + sections below)

This is the format you described as “same as we did”:

- **Top**: a **piano keyboard image** showing where note names appear (C–B with black keys).
- **Bottom**: music split into sections:
  - INTRO
  - VERSE 1
  - CHORUS
  - VERSE 2
  - OUTRO

Under each section we print lines like:
`G#  A  E  D#  ...`

So a learner can press the keys by following the note names.

**Sheet layout image:** `assets/docs_output_sheet_layout.png`

**Why this is great for a demo:**
Even without reading traditional sheet music, the reviewer can understand:
- these are the notes
- this is the keyboard mapping
- this is the order to play them

---

## 5) Flowchart (text version)

This is the same process as a simple flowchart.

```mermaid
flowchart TD
  A[User uploads song file] --> B[Preprocess audio\nmono + standard sample rate]
  B --> C[CREPE deep-learning model\npitch (Hz) every ~10ms + confidence]
  C --> D[Filter low confidence frames]
  D --> E[Segment into discrete notes\nstart/end + note name]
  E --> F[Chord detection\nmatch chord templates in short windows]
  F --> G[Key detection\nscore 24 keys using notes + chords]
  G --> H[Generate outputs]
  H --> H1[MusicXML]
  H --> H2[Simple PDF/PNG staff]
  H --> H3[Demo sheet:\nkeyboard image + sections of note names]
```

---

## 6) Diagram: “what happens to the audio inside CREPE” (plain-language)

Here is the simplest mental model:

1. **Audio waveform**: a long “wiggly line” representing sound.
2. The line is chopped into tiny time slices.
3. For each slice, the CNN recognizes patterns that correspond to pitch.
4. We get a pitch and confidence for each slice.
5. We connect slices into a smooth pitch line.

If the song is very “busy” (many instruments at once), pitch becomes harder. That’s why confidence filtering and optional bass extraction can help.

---

## 7) What reviewers usually ask (quick answers)

### “How do you know it’s deep learning?”

Because CREPE is a **pre-trained convolutional neural network**. It is not a simple rule-based audio method. The pitch values are produced from the network’s learned representations.

### “What if there are many instruments at the same time?”

- CREPE is best when there is a clear main pitch (voice, lead instrument).
- For complex mixes, accuracy can drop.
- We use confidence + segmentation + optional bass separation to improve results.

### “Can you generate a printable sheet?”

Yes:
- MusicXML can be opened in notation software and exported as high-quality PDF.
- The demo sheet PDF is immediately readable for non-musicians.

---

## 8) Final summary (one paragraph)

Our project takes a song file, standardizes the audio, and uses the CREPE deep-learning model to detect pitch over time. It converts that pitch track into discrete musical notes, then analyzes those notes to infer chords and the overall key of the song. Finally, it generates a musical sheet in multiple formats, including a demonstration-friendly layout with a piano keyboard diagram on top and sectioned note sequences (INTRO/VERSE/CHORUS) at the bottom, so even a non-technical user can understand what to play.

