# Figures for the paper

Place or generate the following images here for the full paper (6–7 pages with figures):

1. **fig1_pipeline_architecture.png** — High-level pipeline: Input (MP3/MIDI) → Audio path (Load → CREPE → Notes) and MIDI path (Parse → Notes) → Downstream (Chords, Key, Sheet, Play guide). You can export this from the Mermaid diagram in Section 3 of PAPER.md using [Mermaid Live](https://mermaid.live) or `mmdc` (mermaid-cli).

2. **fig2_keyboard_play_guide_concept.png** — Concept sketch: piano keyboard with key names (C, D, E, …) and beside it the play guide text (e.g. “At 0:30 — G3 (Right), C2 (Left)”). Represents the intended frontend: keyboard image + time-aligned “which key to press.”

3. **fig3_example_outputs.png** (optional) — Screenshot or collage of example outputs: pitch contour, simple sheet, and a few lines of play_guide_learn.txt.

After adding the PNG files, reference them in PAPER.md as needed (e.g. `![Figure 1](figures/fig1_pipeline_architecture.png)`).
