#!/bin/sh
# edge_shot.sh <src (svg/png)> <out.png> <width> <height> : render a file at a given pixel size with headless Edge
SRC=$(cygpath -w "$(realpath "$1")"); OUT=$(cygpath -w "$(realpath -m "$2")"); W=$3; H=$4
HTML=$(mktemp -p "$(cygpath -u "$TEMP")" shotXXXX.html)
printf '<html><body style="margin:0;background:white"><img src="file:///%s" style="width:%spx;height:%spx;display:block"></body></html>' "$(echo "$SRC" | sed 's#\\#/#g')" "$W" "$H" > "$HTML"
"/c/Program Files (x86)/Microsoft/Edge/Application/msedge.exe" --headless=new --disable-gpu --hide-scrollbars --allow-file-access-from-files --screenshot="$OUT" --window-size=$W,$H "file:///$(cygpath -m "$HTML")" 2>/dev/null
rm -f "$HTML"; ls -la "$2"
