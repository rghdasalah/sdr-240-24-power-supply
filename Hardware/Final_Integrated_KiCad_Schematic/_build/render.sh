# render.sh - export SVG/PDF with kicad-cli and rasterise crops for visual QA (viewer aid only)
K="/c/Program Files/KiCad/10.0/bin/kicad-cli.exe"
D=$(cd "$(dirname "$0")/.." && pwd)
S=${1:-$D/_build/render}
mkdir -p "$S"
"$K" sch export svg -o "$S" "$D/SDR240_Integrated.kicad_sch" > /dev/null
