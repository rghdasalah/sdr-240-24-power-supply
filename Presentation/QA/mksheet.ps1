# Make small JPEG previews. Usage:
#   mksheet.ps1 -src <folder with sNN.png> -out <folder> -slides 1,2,3,4 -name sheetA   (2x2 sheet, 1400x788)
#   mksheet.ps1 -src ... -out ... -slides 16 -name s16 -single                         (one slide, 1280x720)
param([string]$src, [string]$out, [int[]]$slides, [string]$name, [switch]$single)
Add-Type -AssemblyName System.Drawing
$enc = [System.Drawing.Imaging.ImageCodecInfo]::GetImageEncoders() | Where-Object { $_.MimeType -eq 'image/jpeg' }
$ep = New-Object System.Drawing.Imaging.EncoderParameters 1
$ep.Param[0] = New-Object System.Drawing.Imaging.EncoderParameter ([System.Drawing.Imaging.Encoder]::Quality), 80L
New-Item -ItemType Directory -Force $out | Out-Null
if ($single) { $W = 1280; $H = 720; $cw = 1280; $ch = 720; $cols = 1 } else { $W = 1400; $H = 788; $cw = 700; $ch = 394; $cols = 2 }
$bmp = New-Object System.Drawing.Bitmap $W, $H
$g = [System.Drawing.Graphics]::FromImage($bmp)
$g.InterpolationMode = 'HighQualityBicubic'; $g.Clear([System.Drawing.Color]::Gray)
$font = New-Object System.Drawing.Font 'Arial', 14, ([System.Drawing.FontStyle]::Bold)
$i = 0
foreach ($n in $slides) {
  $f = Join-Path $src ('s{0:D2}.png' -f $n)
  if (Test-Path $f) {
    $im = [System.Drawing.Image]::FromFile($f)
    $x = ($i % $cols) * $cw; $y = [math]::Floor($i / $cols) * $ch
    $g.DrawImage($im, $x + 1, $y + 1, $cw - 2, $ch - 2); $im.Dispose()
    $g.FillRectangle([System.Drawing.Brushes]::Yellow, $x + 2, $y + 2, 40, 22)
    $g.DrawString("$n", $font, [System.Drawing.Brushes]::Black, $x + 4, $y + 3)
  }
  $i++
}
$p = Join-Path $out "$name.jpg"
$bmp.Save($p, $enc, $ep); $g.Dispose(); $bmp.Dispose()
"{0} {1} KB" -f $p, [int]((Get-Item $p).Length / 1KB)
