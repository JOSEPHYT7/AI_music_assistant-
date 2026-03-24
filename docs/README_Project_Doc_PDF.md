# Project Documentation PDF

To generate the full project documentation PDF (tech stack, libraries, models, workflow, diagram):

1. Install reportlab (if not already installed):
   ```bash
   pip install reportlab
   ```
2. From the **project root** (AI Music Assistan), run:
   ```bash
   python docs/build_project_doc_pdf.py
   ```
3. Output: `docs/Project_Documentation.pdf`

The PDF includes:
- Project overview (Upload Song + Lyrics to Notes)
- Tech stack (Frontend: React, Tailwind; Backend: Python, FastAPI, CREPE, etc.)
- Libraries (backend and frontend)
- Models (CREPE CNN, optional Demucs, rule-based chord/key)
- Workflow description (audio pipeline and lyrics flow)
- Full workflow diagram
- Output files and API endpoints
