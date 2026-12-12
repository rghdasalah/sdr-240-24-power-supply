"""gen_fp.py - generate the custom magnetics footprints (library SDR240.pretty).

Academic placeholders: body outlines and pin rows sized from typical parts of the stated core size
(CMC 20x22, toroid 33 mm, PQ26, PQ35, drum 10 mm, EE16). Pin positions are NOT taken from a vendor
drawing; they must be checked against the chosen bobbin before any real layout ([D]).
Primary pins of T1/T2 are on one side and secondary pins on the other, so the isolation barrier runs
between the pin rows.
Run: py -3.14 -I gen_fp.py < /dev/null
"""
import os

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "KiCad", "SDR240", "SDR240.pretty")


def pad(n, x, y, drill, size, shape="circle"):
    shape = "rect" if n == "1" else shape
    return (f'  (pad "{n}" thru_hole {shape} (at {x:.3f} {y:.3f}) (size {size} {size}) (drill {drill}) '
            f'(layers "*.Cu" "*.Mask"))\n')


def rect(layer, x0, y0, x1, y1, w):
    return (f'  (fp_rect (start {x0:.3f} {y0:.3f}) (end {x1:.3f} {y1:.3f}) '
            f'(stroke (width {w}) (type solid)) (fill none) (layer "{layer}"))\n')


def circle(layer, r, w):
    return (f'  (fp_circle (center 0 0) (end {r:.3f} 0) (stroke (width {w}) (type solid)) '
            f'(fill none) (layer "{layer}"))\n')


def fp(name, descr, pads, body, round_body=False):
    """pads: list of (num, x, y, drill, size); body: (w, h) or diameter."""
    s = f'(footprint "{name}"\n  (version 20240108)\n  (generator "gen_fp")\n  (layer "F.Cu")\n'
    s += f'  (descr "{descr}")\n  (attr through_hole)\n'
    s += f'  (fp_text reference "REF**" (at 0 0) (layer "F.SilkS") (effects (font (size 1 1) (thickness 0.15))))\n'
    s += f'  (fp_text value "{name}" (at 0 2) (layer "F.Fab") (effects (font (size 1 1) (thickness 0.15))))\n'
    if round_body:
        r = body / 2
        s += circle("F.SilkS", r, 0.12) + circle("F.Fab", r, 0.1) + circle("F.CrtYd", r + 0.5, 0.05)
    else:
        w, h = body
        s += rect("F.SilkS", -w / 2, -h / 2, w / 2, h / 2, 0.12)
        s += rect("F.Fab", -w / 2, -h / 2, w / 2, h / 2, 0.1)
        s += rect("F.CrtYd", -w / 2 - 0.5, -h / 2 - 0.5, w / 2 + 0.5, h / 2 + 0.5, 0.05)
    for p in pads:
        s += pad(*p)
    s += ")\n"
    with open(os.path.join(OUT, name + ".kicad_mod"), "w", encoding="utf-8") as f:
        f.write(s)


def main():
    os.makedirs(OUT, exist_ok=True)
    fp("L_CMC_20x22", "Common-mode choke 2x10 mH, 20x22 mm body, 4 pins (1-2 and 3-4 windings) [D]",
       [("1", -7.5, -5, 1.2, 2.2), ("3", -7.5, 5, 1.2, 2.2), ("2", 7.5, -5, 1.2, 2.2), ("4", 7.5, 5, 1.2, 2.2)],
       (20, 22))
    fp("L_Toroid_33mm", "PFC boost toroid, 33 mm OD, vertical mount on header [D]",
       [("1", -7.5, 0, 1.8, 3.2), ("2", 7.5, 0, 1.8, 3.2)], 34, round_body=True)
    fp("L_PQ26", "LLC resonant inductor, PQ26/25 bobbin [D]",
       [("1", -11, -5, 1.4, 2.6), ("2", -11, 5, 1.4, 2.6)], (27, 26))
    # PQ35: primary pins 1-2 at x=-15, secondary 3-5 at x=+15 (30 mm pin-row separation)
    fp("T_PQ35_LLC", "LLC transformer PQ35/35, primary row left, secondary row right (centre tap pin 4) [D]",
       [("1", -15, -5, 1.4, 2.6), ("2", -15, 5, 1.4, 2.6),
        ("3", 15, -7, 2.0, 3.5), ("4", 15, 0, 2.0, 3.5), ("5", 15, 7, 2.0, 3.5)], (36, 35))
    fp("L_Drum_10mm", "Output post-filter drum inductor 10 mm, 5 mm pitch [D]",
       [("1", -2.5, 0, 1.4, 2.6), ("2", 2.5, 0, 1.4, 2.6)], 10.5, round_body=True)
    fp("T_EE16_AUX", "Aux flyback transformer EE16, primary pins 1-4 left, secondary 5-6 right [D]",
       [("1", -7.5, -4.5, 0.9, 1.8), ("2", -7.5, -1.5, 0.9, 1.8), ("3", -7.5, 1.5, 0.9, 1.8),
        ("4", -7.5, 4.5, 0.9, 1.8), ("5", 7.5, -3, 0.9, 1.8), ("6", 7.5, 3, 0.9, 1.8)], (18, 16))
    print("footprints:", sorted(os.listdir(OUT)))


if __name__ == "__main__":
    main()
