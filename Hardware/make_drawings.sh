#!/usr/bin/env bash
# make_drawings.sh - kicad-cli sources for the fabrication / drill / assembly drawings, then the PDFs.
# Run from Hardware/:  bash make_drawings.sh      (existing Outputs/ files are not touched)
set -u
K="/c/Program Files/KiCad/10.0/bin/kicad-cli.exe"; B=KiCad/SDR240/SDR240.kicad_pcb; D=Outputs/drawings/src
mkdir -p $D
"$K" pcb export drill --generate-map --map-format svg --generate-report --report-path $D/drill_report.txt -o $D/ $B
"$K" pcb export svg --layers F.Fab,Edge.Cuts --mode-single --page-size-mode 2 --exclude-drawing-sheet --black-and-white --sketch-pads-on-fab-layers -o $D/assembly_top_fab.svg $B
"$K" pcb export svg --layers F.SilkS,Edge.Cuts --mode-single --page-size-mode 2 --exclude-drawing-sheet --black-and-white -o $D/assembly_top_silk.svg $B
"$K" pcb export svg --layers Edge.Cuts --mode-single --page-size-mode 2 --exclude-drawing-sheet --black-and-white -o $D/outline.svg $B
py -3.14 -I make_drawings.py < /dev/null
