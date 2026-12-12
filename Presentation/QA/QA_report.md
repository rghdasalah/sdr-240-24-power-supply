# SDR240 deck — visual QA report (resumable)

Deck: `Presentation/SDR240_Project_Presentation.pptx` (70 slides)
Source: `Presentation/deck_src/build_deck.js` (pptxgenjs; NODE_PATH = folder with node_modules/pptxgenjs)
Backup of the v1 deck (SHA-256 07b0596f…fea2, verified identical 2026-12-04): `deck_src/SDR240_Project_Presentation_v1_backup.pptx`
Renders of v1 (1600×900 PNG, PowerPoint export 18:14): `QA/renders/sNN.png`

## Why earlier sessions stalled (2026-12-04 diagnosis)
Both sessions hung right after reading 3 contact sheets (1600×900 PNG, 0.3–0.57 MB each) in one turn,
on top of a context that already had 15–100 images. The API requests then failed (ECONNRESET / no first byte, 13 retries).
No local process was stuck.
**Rule for resuming: view at most ONE image per turn, downscaled JPEG ≤ ~150 KB; run the script checks first.**

## Method
1. `QA/qa_check.py` — text-fit estimate and image aspect/crop check per slide (no images loaded into context).
2. View only the flagged slides, one downscaled JPEG at a time.
3. Fix in a working copy, re-render only the changed slides, then replace the deck.

## Status per slide
Legend: OK = reviewed, no action · FIX = needs correction · DONE = corrected and verified · — = not reviewed yet

| Slide | Status | Note |
|---|---|---|
| 1 | OK | subtitle wraps a lone 'PFC' to line 2 (cosmetic, left) |
| 2 | OK | |
| 3 | OK | |
| 4 | OK | script FIT flag on [Sim-char]/[B] rows = false positive (render fine) |
| 5 | OK | |
| 6 | OK | |
| 7 | DONE | (a) title wraps to 2 lines and rises out of the title band (global: titles > ~54 chars; fix in newSlide with length-based font size). (b) hold-up card says '251 W from 388 V' but doc 02 §5 uses 249 W, 390 V → 160 µF; 251 W/388 V gives 166 µF. Align card with doc 02. |
| 8 | OK | |
| 9 | OK | 'PC817 opto' label sits on the dashed isolation line (cosmetic, left) |
| 10 | OK | |
| 11 | OK | full sheet unreadable at this size by design; zoomed views follow (stated on slide) |
| 12 | DONE | (a) title wraps (global title fix). (b) table: '≈ 58 s/ms → 100 ms ≈ 85 min' is inconsistent (58 s/ms gives 97 min); doc 11 §5 bases 85 min on ≈ 50 s/ms outside warning bursts. Same on the integration Q&A slide (build_deck.js l.1242). |
| 13 | OK | |
| 14 | OK | callout labels sit on the screenshot's top edge; readable (cosmetic) |
| 15 | OK | Cbulk 160 µF consistent with doc 02 |
| 16 | DONE | title wraps (global fix); the 54.6 A callout may cover the red inrush peak; check at full res |
| 17 | OK | |
| 18 | OK | |
| 19 | DONE | literal markdown '*amplitude*' shown with asterisks (only stray case in deck; other '*' are globs/footnote) |
| 20 | OK | |
| 21 | OK | title near limit (global fix) |
| 22 | DONE | V_AOUT chart data labels round to integers (7/6/4/3) while values are 6.58/5.58/3.51/3.24; add dataLabelFormatCode '0.00' |
| 23 | OK | η cells wrap '%' to a 2nd line (cosmetic) |
| 24 | OK | |
| 25 | OK | left callout text tight against its box edge (cosmetic); title wraps-risk covered by global fix |
| 26 | OK | |
| 27 | OK | |
| 28 | OK | f_r = 100 kHz and +9.5 % at 60 kHz checked against chart data |
| 29 | OK | n, 6× ZVS margin checked |
| 30 | OK | k/n, I_rms checked |
| 31 | OK | 110 mV / 2.6 mV / 7.3 kHz checked |
| 32 | OK | title wraps-risk covered by global fix |
| 33 | OK | |
| 34 | OK | |
| 35 | DONE | title wraps; 2nd line ('frequency') collides with screenshot callouts (global title fix) |
| 36 | DONE | title wraps onto screenshot (global fix); type II/III table values (11.8/28.8 dB, 303/43 mV) are design predictions from S3b_loop_options.md but untagged next to [Sim] 39.3 mV; tag header [Calc] |
| 37 | DONE | title wraps (global fix); 'Burst: stop above…' callout wraps to 3 lines and spills out of its 0.5 in box → widen 2.6 → 2.95 in |
| 38 | OK | |
| 39 | OK | waveform is the 4.7 nF run, table is 3.3 nF — disclosed in caption |
| 40 | OK | |
| 41 | DONE | 'OVP divider 114 k / 10 k…' callout wraps to 3 lines and spills out of its box → widen; values 2.5 V / 46.5 mV checked |
| 42 | DONE | title wraps to 2 lines (global fix) |
| 43 | OK | |
| 44 | OK | 10 ms × 1/TSCALE = 1 s checked |
| 45 | DONE | title wraps to 2 lines (global fix) |
| 46 | DONE | title wraps to 2 lines (global fix) |
| 47 | OK | |
| 48 | OK | |
| 49 | DONE | 'Cost' row: '≈ 58 s per simulated ms → 100 ms ≈ 85 min' inconsistent (same as slide 12; doc 11 §5 uses ≈ 50 s/ms outside warning bursts) |
| 50 | OK | |
| 51 | DONE | 'Start from .ic (first ms not measured)' callout wraps to 3 lines and spills → widen; ±0.005 % checked ; also removed the bus-label arrow that pointed into its own box |
| 52 | OK | stage products 93.7/90.8/88.8/94.0 and 92.87 % checked; overall clearly [Calc] |
| 53 | DONE | title wraps (global fix); 'V_out < 23.76 V after 39.5 ms, bus 223 V' callout spills a 3rd line → widen; energy check 250 W verified |
| 54 | OK | |
| 55 | OK | R13 −0.3…−1.1 pt checked |
| 56 | DONE | title wraps to 2 lines (global fix) |
| 57 | OK | 13/8/5 counts re-derived from slides 55–56 (26 rows) — consistent |
| 58 | DONE | divider title wraps to 2 lines and overlaps the subtitle → smaller font for long divider titles |
| 59 | OK | |
| 60 | OK | |
| 61 | OK | |
| 62 | OK | THD/PF/NTC values match result slides |
| 63 | OK | |
| 64 | OK | |
| 65 | OK | |
| 66 | OK | 18 referenced paths spot-checked: all exist |
| 67 | OK | |
| 68 | OK | |
| 69 | OK | |
| 70 | OK | |

## Checkpoint 2026-12-04 ~19:10 — fixes built into working copy
- All 70 slides reviewed on v1 (table above). Fixes applied to `deck_src/build_deck.js` by `QA/apply_fixes.py` (idempotent; script backup `deck_src/build_deck_v1_backup.js`).
- Working copy: `QA/work/SDR240_v2.pptx` (built with `DECK_OUT=...` env var). The original deck is NOT yet replaced.
- XML diff v1→v2: only slides 7,12,16,17,19,21,22(chart),25,32,33,35,36,37,38,41,42,43,44,45,46,49,51,53,56,57,58,68 changed; media byte-identical; text diff = exactly the 5 intended wording changes (`QA/textdiff.py x y`).
- Changed slides rendered to `QA/renders_v2/`, sheets `QA/sheets_v2/v0..v6.jpg`.
- NEXT: review v0..v6 one at a time → if OK, copy v2 over `SDR240_Project_Presentation.pptx` (v1 backup stays in deck_src/).
- 19:15 slide 12 cost cell wrapped and touched the footer → shortened to '≈ 50–58 s/ms → 100 ms ≈ 85 min …' (direct Edit; QA/apply_fixes.py now reports that edit as PROBLEM/already-changed — expected).
- WARNING for future sessions: never type 'py ... - <<EOF' with an empty heredoc; it hung once more here (stopped, 171 MB log deleted).

## FINAL — 2026-12-04 ~19:35 — COMPLETE
- `Presentation/SDR240_Project_Presentation.pptx` = build v6 (SHA-256 12c351ef6b678762…). v1 kept at `deck_src/SDR240_Project_Presentation_v1_backup.pptx`; v1 script at `deck_src/build_deck_v1_backup.js`.
- Verified: opens in PowerPoint (COM, read-only), 70 slides, 23 embedded PNGs (each placed once, none missing/distorted/cropped/low-res per `qa_check_final.txt`).
- All 70 slides rendered (`renders_final/`); 69/70 are pixel-identical to the render that was reviewed, slide 51 re-checked after its last edit.
- Status table: every slide is OK or DONE (70/70 accounted for).
- Edits after the first fix pass: S12 cost cell shortened (`≈ 50–58 s/ms`), S36 header back to '230 V ripple', S41 OVP label shortened (width restored), S51 .ic callout taller + arrow from bottom, S51 bus label arrow removed.
- Rebuild: `set NODE_PATH=Presentation\deck_src\node_modules` (pptxgenjs now vendored there) and `node deck_src/build_deck.js` (optional `DECK_OUT` env var for a working copy).

### Remaining cosmetic items (left deliberately, not errors)
- S1 subtitle leaves 'PFC' alone on line 2; S9 'PC817 opto' label sits on the dashed barrier line; S14 callouts touch the screenshot's top edge; S23 '%' wraps in two η cells; S25 left callout text tight to its border.
- S11 full-system schematic is unreadable at slide size by design (zoomed views follow).
- `qa_check.py` still flags S58 title fit — false positive (renders on one line).
