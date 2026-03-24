# How to read your sheet music (beginner-friendly)

The pipeline generates **play guides** and **sheet visuals** so you can learn and play the song.

## Best for learning: Play guide (when to press each key)

- **play_guide_learn.txt** — Plain-language guide:
  - **By second:** At 0:30, at 0:31, … which keys to hold (Right hand / Left hand).
  - **Chronological:** “At 0:30 — Press G3 (Right hand), hold 0.5 s.”
- **play_guide.csv** — Every note: time, piano key (e.g. G3, A#4), duration, hand.
- **play_guide_by_second.csv** — For each second: which keys to hold (right_hand_keys, left_hand_keys).

Use these while the song plays: at each second (or time stamp) you see exactly which piano keys to press or hold. Right hand = melody, Left hand = bass.

## Sheet visuals

1. **Simple sheet (PNG + PDF)** — `sheet_simple.png` and `sheet_simple.pdf`  
   Staff with note names. No MuseScore needed.

2. **MusicXML** — `sheet_output.musicxml`  
   For notation software (MuseScore, LilyPond) if you want standard notation later.

---

## Reading the simple sheet

- **Horizontal axis = time** (seconds). Notes appear from left to right as they happen in the song.

- **Vertical axis = pitch.**  
  - **Higher on the staff = higher note.**  
  - **Lower on the staff = lower note.**  
  - The five **horizontal lines** are the staff; notes sit on the lines or in the spaces between them.

- **Note name above each note**  
  Each note has a letter (and sometimes #) above it: **C, D, E, F, G, A, B**.  
  - **#** means sharp (e.g. **F#** = F sharp, one semitone higher than F).  
  - So you can play by reading the letters: “G” = play G, “A#” = play A sharp, etc.

- **Key and tempo**  
  At the top you’ll see something like **Key: G minor** and **Tempo: 120 BPM**.  
  - **Key** = main scale of the song (which notes fit best).  
  - **BPM** = beats per minute (how fast the song goes).

- **Two staves (if you used melody + bass)**  
  - **Melody (right hand)** = higher notes, usually the main tune.  
  - **Bass (left hand)** = lower notes, usually the bass line.  
  On piano, right hand = melody, left hand = bass.

- **Note length**  
  The short **horizontal line** coming out of each note shows how long it lasts:  
  - Longer line = longer note.  
  - Shorter line = shorter note.

---

## Summary for beginners

| What you see        | What it means                    |
|---------------------|----------------------------------|
| Letter above a note | Note name to play (C, G, A#, …) |
| Higher on staff     | Higher pitch                     |
| Lower on staff      | Lower pitch                      |
| Left → right        | Time (order of notes)            |
| Key: X major/minor  | Main scale of the song           |
| BPM                 | Speed (beats per minute)         |

You can **print the PDF** or **open the PNG** and play the notes by following the letter names and their position (high/low) on the staff.
