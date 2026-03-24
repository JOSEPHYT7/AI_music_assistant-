# How to Generate the Paper PDF

The project publication paper is available in two formats:

1. **`paper.tex`** — LaTeX source (recommended for submission). It uses:

- **1-inch margins**
- **12pt Times New Roman** (via `mathptmx`)
- **Double-spacing**
- **Standard sections:** Title Page, Abstract, Introduction, Literature Review, Methodology, Results, Discussion, Conclusion & Recommendations, References (IEEE-style numbering)

2. **`paper_for_pdf.html`** — HTML version with the same sections and approximate formatting (12pt Times New Roman, double-spacing, 1-inch margins). You can **open it in a browser and use File → Print → Save as PDF** to get a PDF without installing LaTeX.

---

## Option 1: Compile LaTeX locally (best quality)

1. **Install a LaTeX distribution:**
   - **Windows:** [MiKTeX](https://miktex.org/download) or [TeX Live](https://www.tug.org/texlive/)
   - **Mac:** [MacTeX](https://www.tug.org/mactex/) or `brew install --cask mactex`
   - **Linux:** `sudo apt install texlive-full` (or equivalent)

2. **Compile the PDF:**
   ```bash
   cd docs
   pdflatex paper.tex
   pdflatex paper.tex
   ```
   Running `pdflatex` twice ensures references and layout are correct.

3. **Output:** `paper.pdf` will be created in the `docs` folder.

## Option 2: HTML → PDF (no LaTeX install)

1. Open **`paper_for_pdf.html`** in Chrome, Edge, or Firefox.
2. Press Ctrl+P (or Cmd+P on Mac) → choose **Save as PDF** (or **Microsoft Print to PDF** on Windows).
3. Set margins to **Default** or **Minimum** and save. You will get a multi-page PDF with the same section structure (Title Page, Abstract, Introduction, Literature Review, Methodology, Results, Discussion, Conclusion, References).

## Option 3: Overleaf (LaTeX, no local install)

1. Go to [Overleaf](https://www.overleaf.com).
2. Create a new project → Upload Project.
3. Upload `paper.tex` from the `docs` folder.
4. Open the project and click **Recompile**. Download the generated PDF.

## Option 4: Command-line with Docker (LaTeX)

If you have Docker and want a one-off build:

```bash
docker run --rm -v "d:\AI Music Assistan\docs":/workdir texlive/texlive pdflatex -interaction=nonstopmode paper.tex
```

(Adjust the volume path for your OS.)

---

## Customization before submission

- Replace **[Author Names]**, **[Affiliation/Institution]**, **[Contact Email]**, and **[Contact Info]** in `paper.tex` with your details.
- If your target journal requires a specific template (e.g., IEEE two-column, APA), use their `.cls`/template and copy the content of `paper.tex` into the required sections.
- For two-column layout (e.g., IEEE conferences), add `\documentclass[12pt,twocolumn]{article}` and adjust as per the conference style.
