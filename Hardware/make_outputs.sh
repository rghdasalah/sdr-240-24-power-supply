#!/usr/bin/env bash
# make_outputs.sh - DRC + manufacturing and documentation outputs from the routed board (kicad-cli).
# Run from Hardware/:  bash make_outputs.sh
set -u
K="/c/Program Files/KiCad/10.0/bin/kicad-cli.exe"
B=KiCad/SDR240/SDR240.kicad_pcb
O=Outputs
mkdir -p $O/gerbers $O/pcb
"$K" pcb drc --severity-all -o $O/pcb/drc.rpt $B | tail -2
"$K" pcb export gerbers -o $O/gerbers/ $B > /dev/null && echo gerbers ok
"$K" pcb export drill -o $O/gerbers/ $B > /dev/null && echo drill ok
"$K" pcb export pos --format csv --units mm -o $O/gerbers/SDR240-pos.csv $B > /dev/null && echo pos ok
"$K" pcb export step --subst-models -f -o $O/pcb/SDR240.step $B 2>&1 | tail -1
cp $O/pcb/SDR240.step KiCad/SDR240/SDR240.step 2>/dev/null
"$K" pcb export pdf --layers F.Cu,B.Cu,F.SilkS,Edge.Cuts,User.Comments --mode-single -o $O/pcb/SDR240_layers.pdf $B > /dev/null && echo pdf ok
"$K" pcb render --side top --width 2000 --height 900 -o $O/pcb/render_top.png $B > /dev/null && echo render top ok
"$K" pcb render --side bottom --width 2000 --height 900 -o $O/pcb/render_bottom.png $B > /dev/null && echo render bottom ok
"$K" pcb render --perspective --rotate "-45,0,30" --width 2000 --height 1200 -o $O/pcb/render_iso.png $B > /dev/null && echo render iso ok
(cd $O && rm -f SDR240_gerbers.zip && powershell -NoProfile -Command "Compress-Archive -Path gerbers/* -DestinationPath SDR240_gerbers.zip" && echo zip ok)
