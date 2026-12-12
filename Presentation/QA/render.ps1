# Render selected slides of a deck to PNG (1600x900) via PowerPoint COM; always quits PowerPoint.
# Usage: render.ps1 -deck <pptx> -out <folder> [-slides 7,12,...]   (no -slides = all)
param([string]$deck, [string]$out, [int[]]$slides)
New-Item -ItemType Directory -Force $out | Out-Null
$pp = $null; $p = $null
try {
  $pp = New-Object -ComObject PowerPoint.Application
  $p = $pp.Presentations.Open((Resolve-Path $deck).Path, $true, $false, $false)  # read-only, no window
  "slides in deck: " + $p.Slides.Count
  if (-not $slides) { $slides = 1..$p.Slides.Count }
  foreach ($n in $slides) { $p.Slides.Item($n).Export((Join-Path (Resolve-Path $out).Path ('s{0:D2}.png' -f $n)), 'PNG', 1600, 900) }
  "rendered: " + ($slides -join ',')
} finally {
  if ($p) { $p.Close() }
  if ($pp) { $pp.Quit(); [void][Runtime.InteropServices.Marshal]::ReleaseComObject($pp) }
}
