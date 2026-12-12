# 09 — Reference files (copies)

All files are byte-identical copies made on 2026-12-10. Each one is listed, with its original path and size, in
`00_Study_Index/FILE_MAP_package.csv`. The sha256 check was done when the ZIP was built.

| Folder | Content |
|---|---|
| `Hardware_copy/` | A copy of the whole `Hardware/` folder with the same structure: `parts.py` and the generators, `BOM/`, `KiCad/SDR240/` (complete KiCad 10 project), `Outputs/` (schematic PDF/SVG, gerbers + zip, pcb, drawings), `FreeCAD/` (v1) and `FreeCAD/v2/` |
| `docs/` | Doc 13 (hardware mapping / IC selection), doc 16 (hardware design), doc 17 (Phase 2 summary + hardware test plan), final report v2 PDF (§8 hardware, §9 enclosure, §10 limitations), `SUBMISSION_INDEX.md` |

**Left out on purpose:**
- `*.FCBak`: FreeCAD automatic backups of the v1 and v2 models (about 1 MB; not deliverables).
- `__pycache__`.

**Duplicates inside the copy, which are also duplicates in the original project:**
- `KiCad/SDR240/SDR240.step` is identical to `Outputs/pcb/SDR240.step`.
- `Outputs/drawings/src/SDR240.drl` differs from `Outputs/gerbers/SDR240.drl` only in its two date lines.

**Self-containment:**
- The KiCad copy opens on any PC with KiCad 10. Its libraries use `${KIPRJMOD}`, and the standard footprints and
  3D models come from the KiCad install.
- The FreeCAD v2 model needs FreeCAD (26.3 was used).
- The STEP and PDF files need only a viewer.
- **The generator scripts are included for reading only.** Their paths assume the original project layout and
  installed tools: the KiCad python, Freerouting with Java 25, node + Edge for the PDFs. They were not run for
  this package.
