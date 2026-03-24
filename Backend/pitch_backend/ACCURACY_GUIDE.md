# Sheet music accuracy: what you get and how to get 99.9%

## Best accuracy options (use these first)

- **MIDI input** — If you have a `.mid`/`.midi` file, run:  
  `python main.py song.mid`  
  Notes come directly from the MIDI source (no pitch guessing). Sheet accuracy is set to **99%** and reflects source accuracy.

- **Existing score** — If you have a MusicXML score for key/tempo:  
  `python main.py song.mp3 --reference-musicxml score.musicxml`  
  Key and BPM from the score are used for sheet generation (better key and note lengths).

- **Polyphony (stem separation)** — For full mixes, separate stems then run CREPE on each:  
  `pip install demucs`  
  `python main.py song.mp3 --polyphony`  
  Uses Demucs to extract vocals and bass stems, then CREPE on each for multiple pitch tracks and better accuracy than CREPE on the full mix.

## How accurate is the generated sheet?

The pipeline estimates accuracy from:

1. **Pitch confidence** — CREPE’s per-note confidence (how sure the model is about each pitch).
2. **Key fit** — How many notes are diatonic in the detected key (fewer wrong notes).
3. **Key detection confidence** — How clear the key was from chords and notes.

You get an **estimated accuracy** (0–100%) in `sheet_accuracy.json`. Typical ranges:

- **~60–80%** — Monophonic vocal or melody from a full mix; usable as a draft.
- **~80–92%** — Clear solo instrument or isolated vocal; good for practice/editing.
- **~92–98%** — Very clean input (isolated track, high quality, little noise).
- **99.9%** — Not achievable from this automatic pipeline alone (see below).

## What would be needed for 99.9% accurate sheet music?

To get **professional, 99.9%-level accuracy** you need one or more of:

### 1. **Source that is already notation**

- **MIDI** — If you have the song as MIDI, convert MIDI → MusicXML/PDF. No pitch guessing.
- **Existing score** — Use the publisher’s or arranger’s score.

### 2. **Isolated, high-quality audio**

- **One instrument or voice only** — No backing mix. Our CREPE step is monophonic; polyphonic mix reduces accuracy.
- **Stem separation** — Use a stem splitter (e.g. Demucs, Spleeter) to get a single stem (e.g. vocals or piano), then run this pipeline on that stem.
- **Studio-quality recording** — Clean, low noise, minimal reverb.

### 3. **Tight control of rhythm and tempo**

- **Known tempo (BPM)** — We assume a default BPM; wrong tempo distorts note lengths in the sheet.
- **Stable tempo** — Rubato and big tempo changes are approximated; for 99.9% you’d align to a click or correct in an editor.

### 4. **Human or hybrid workflow**

- **Human transcription** — A trained transcriber can reach 99.9%+.
- **Use our output as a draft** — Open the MusicXML in MuseScore/Finale/Sibelius, fix wrong notes, adjust rhythms and key, then export the final PDF. That final version can be 99.9% if the editor is thorough.

### 5. **Better models (research / future)**

- **Multi-pitch + score-informed models** — Research systems that jointly estimate multiple voices and optional score structure.
- **Leveraging lyrics/score** — If lyrics or a reference score exist, alignment can improve timing and note accuracy.

## Best use of this pipeline for the most accurate sheet

- Run on **one stem** (e.g. vocal or piano after stem separation), not the full mix.
- Use **`--multi-pitch`** if you want melody + bass on two staves; keep input as clean as possible.
- Use **`--output-keys-json`** and **`sheet_accuracy.json`** to check key and estimated accuracy.
- Open the **MusicXML** in **MuseScore** (or similar), set the correct **tempo (BPM)** and **time signature**, then fix any wrong notes and rhythms and export the final PDF.

That workflow gives you the most accurate sheet this pipeline can support; pushing to 99.9% requires the conditions above (better source, isolation, or human editing).
