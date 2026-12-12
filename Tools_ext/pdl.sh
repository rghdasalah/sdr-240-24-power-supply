#!/bin/bash
# pdl.sh URL OUT SHA256 [PARTS] - parallel ranged download with curl, then SHA256 check
url="$1"; out="$2"; sha="$3"; n="${4:-16}"
size=$(curl -sIL "$url" | grep -i "^content-length" | tail -1 | tr -dc '0-9')
[ -z "$size" ] && { echo "no size"; exit 1; }
part=$(( (size + n - 1) / n ))
mkdir -p "$out.parts"
for i in $(seq 0 $((n-1))); do
  s=$((i*part)); e=$((s+part-1)); [ $e -ge $size ] && e=$((size-1))
  f="$out.parts/$i"
  have=$( [ -f "$f" ] && stat -c %s "$f" || echo 0 )
  want=$((e-s+1))
  if [ "$have" -lt "$want" ]; then
    ( curl -sL --retry 10 --retry-delay 3 -r $((s+have))-$e "$url" >> "$f" ) &
  fi
done
wait
cat $(for i in $(seq 0 $((n-1))); do echo "$out.parts/$i"; done) > "$out"
got=$(stat -c %s "$out")
echo "$out: $got / $size bytes"
if [ -n "$sha" ]; then echo "$sha  $out" | sha256sum -c && rm -rf "$out.parts"; else rm -rf "$out.parts"; fi
