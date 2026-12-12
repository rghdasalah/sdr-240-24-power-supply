# 02a — Derating and Peak-Loading Curves (datasheet page 3): extraction record

## 1. Source and method

- **"Higher-quality" file check:** `Datasheet/SDR-240-SPEC (2).pdf` is **byte-identical** to `Datasheet/SDR-240-SPEC.pdf` (both SHA-256 `7a184be3…560b4f`, 146 206 bytes). It adds no resolution, so the same document was analysed.
- **Visual inspection:** page 3 was rendered in the built-in Chromium PDF viewer. At the available on-screen zoom (52 %) the curve *shapes* are visible, but the breakpoints cannot be read accurately. Per your instruction, I did **not** estimate values from that image.
- **Exact method (no estimation):** the graphs on page 3 are **vector drawings**, not bitmaps. The page content stream (PDF object stream, FlateDecode) was decompressed with Python's standard library (`zlib`; nothing was installed). The exact coordinates (PDF points) of the axis ticks, tick labels and curve segments were then read from it. Values were obtained by mapping the curve endpoints onto the tick positions of the labelled axes.
- **Precision:** curve endpoints coincide with tick positions to within about 0.3–1 pt, which is the order of the 1.8 pt stroke width. Results are therefore quoted at the resolution the drawing supports.

## 2. Derating curve: load vs ambient temperature (vertical mounting)

**Axis calibration.** Both axes use **evenly spaced ticks with non-uniform values**, so the axes are *not* linear across the whole range:

| Axis | Tick positions (pt) | Values |
|---|---|---|
| X (temperature) | 86.93, 107.84, 128.75, 149.67, 170.58, 191.49, 212.40, 233.30, 254.21 (pitch 20.91) | −25, 0, 10, 20, 30, 40, 50, 60, 70 °C |
| Y (load) | 478.90, 499.83, 520.74, 541.67, 562.58 (pitch 20.92) | 60, 75, 100, 112.5, 150 % |

**Curve segments (from the vector paths):**

| Curve | Segment start (pt) | Segment end (pt) | Mapped values |
|---|---|---|---|
| Continuous (shaded area) | horizontal at y = 520.56, from x = 87.86 | x = 232.94 | **100 % from −25 °C to 60 °C** |
| Continuous, derating slope | (233.18, 520.88) | (255.04, 499.58) | **100 % at 60 °C → 75 % at 70 °C** (linear, −2.5 %/°C) |
| 3 s peak ("For 3 sec. (typ.)") | horizontal at y = 562.40, from x = 87.86 | x = 232.94 | **150 % from −25 °C to 60 °C** |
| 3 s peak, derating slope | (233.18, 562.72) | (255.04, 541.42) | **150 % at 60 °C → 112.5 % at 70 °C** (linear, −3.75 %/°C) |
| Right boundary | vertical at x = 254.76 | | 70 °C = maximum working temperature |

Result **[A]**: full 240 W continuous up to **60 °C**, falling linearly to **180 W (75 %) at 70 °C**. The 3 s peak capability is 360 W up to 60 °C, falling to 270 W at 70 °C. Valid for vertical (standard) mounting.

## 3. Output derating vs input voltage (60 Hz)

**Axis calibration:** frame x 332.19 → 516.41 pt, y 456.97 → 575.45 pt. There is an **axis break** (wavy "//" marks at x ≈ 472–476 pt) between 155 V and 230 V.

| Axis | Tick positions (pt) | Values |
|---|---|---|
| X | 332.19 (axis), 363.77, 395.36, 426.94, 458.51, ‖break‖, 490.09, 505.88 | 88, 100, 110, 135, 155, ‖, 230, 264 VAC (unlabelled minor ticks between are not used) |
| Y | 472.77, 488.56, 504.36, 520.16, 535.96, 551.75, 567.55 (pitch 15.80) | 40, 50, 60, 70, 80, 90, 100 % |

**Curve segments:**

| Segment | Coordinates (pt) | Mapped values |
|---|---|---|
| Rising slope | (332.91, 552.70) → (362.99, 567.37) | **≈ 90 % at 88 VAC → 100 % at 100 VAC.** Start point = 90.6 % by raw coordinate, which is within the 1.8 pt stroke width of the 90 % tick. It is read as **90 %**. |
| Flat | horizontal at y = 567.61, x = 364.22 → 505.23 | **100 % from 100 VAC to 264 VAC** |

Result **[A]**: below 100 VAC the output must be derated linearly to **90 % (216 W, 9 A at 24 V) at 88 VAC**. From 100 to 264 VAC, the full 240 W is available.

## 4. Peak loading graphs

| Graph | Levels | Time annotations | Interpretation |
|---|---|---|---|
| (1) | 360 W peak, 240 W base | "100 sec." (base-load interval before the pulse), "3 sec." (pulse width) | With a 240 W base load, a 360 W peak may last 3 s and may recur after 100 s at base load. Average = (240·100 + 360·3)/103 ≈ 243 W [Calc]. |
| (2) | 360 W peak, 120 W base | "10 sec.", "3 sec." | With a 120 W base load, a 3 s 360 W peak may recur after 10 s. Average ≈ 175 W [Calc]. |

The interpretation of which interval the "100 sec./10 sec." arrows span is based on the arrow endpoints: they run from the start of the base-load period to the rising edge of the pulse. The thermal reasoning (average power ≤ rated) is my explanation [C], not a datasheet statement.

## 5. Impact on the simulation

| Item | Change |
|---|---|
| Low-line test T07 at 88 VAC | Run at **90 % load = 9.0 A (R_load = 2.667 Ω)**. A full-load run at 88 VAC is also made, but only as a stress test outside the datasheet rating. |
| 88–100 VAC tests | Load limit = 90 % + (V − 88)/12 × 10 % |
| Temperature derating | Not electrically simulated (no thermal model). Documented only. All simulations run at 25 °C, inside the 100 % region. |
| Peak load T14 | 15 A for 3 s at 25 °C is inside the rating; the base load is 10 A (graph 1). |
