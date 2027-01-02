# DEAD SIGNAL — R50 private campaign storyboard

This presentation derivative of approved master design and develop commit `60af546421333a9298c175a7477cc45a16f4d5bf` is not a new mission authorization. 21 numbered missions plus four unnumbered approved finale/recovery beats; 25 story cards. Mission 21 further development remains paused. Content covers the complete approved campaign as understood at R50 and uses a private, full-spoiler review format. The initial audience preview is proposed positioning only and may be shared externally only with owner approval.

- `campaign_storyboard.json`: editable card source and benchmark analysis.
- `index.html`: standalone responsive HTML; keep `art/` beside it.
- `build_storyboard.py`: regenerate HTML.
- `export_storyboard_pdf.py`: produce the 30-page landscape print/review edition; requires ReportLab and Pillow.
- `validate_storyboard.py`: independent structural, chronology, evidence, image, and optional PDF-bound checks (requires PyMuPDF for PDF checks).
- `art_provenance.json`: derivative art provenance; scene concepts are not production models, final artwork, or claims of implemented gameplay.

Build and validate from this directory:
```
python build_storyboard.py
python export_storyboard_pdf.py /absolute/path/DEAD-SIGNAL-Campaign-Storyboard-R50.pdf
python validate_storyboard.py /absolute/path/DEAD-SIGNAL-Campaign-Storyboard-R50.pdf
```

The original map artwork is presented only as context, not a separate geographic model. Evidence E05, E06 and E07 remain distinct. The storyboard's new imagery emphasizes existing finite machine conflict; Dominion remains a largely hidden distant silhouette, with its identity/battle reserved for the private story only. Exact unapproved weather/staging remains unassigned. Benchmark sales figures are historically scoped, and are not evidence that any single marketing decision caused sales or a revenue projection. No additional purchases, sponsors contacted, or public release authorized.
