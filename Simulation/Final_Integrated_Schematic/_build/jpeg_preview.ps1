# jpeg_preview.ps1 - downscaled JPEG copy of a PNG (optionally a crop "x,y,w,h" in source pixels)
param([string]$src, [string]$dst, [int]$width = 1400, [string]$crop = "", [long]$q = 80)
Add-Type -AssemblyName System.Drawing
$b = [System.Drawing.Bitmap]::FromFile($src)
if ($crop) { $c = $crop.Split(",") | % { [int]$_ }; $r = New-Object System.Drawing.Rectangle $c[0], $c[1], $c[2], $c[3] } else { $r = New-Object System.Drawing.Rectangle 0, 0, $b.Width, $b.Height }
$h = [int]($r.Height * $width / $r.Width)
$s = New-Object System.Drawing.Bitmap $width, $h
$g = [System.Drawing.Graphics]::FromImage($s); $g.InterpolationMode = "HighQualityBicubic"
$g.DrawImage($b, (New-Object System.Drawing.Rectangle 0, 0, $width, $h), $r, [System.Drawing.GraphicsUnit]::Pixel); $g.Dispose()
$enc = [System.Drawing.Imaging.ImageCodecInfo]::GetImageEncoders() | ? { $_.MimeType -eq "image/jpeg" }
$ep = New-Object System.Drawing.Imaging.EncoderParameters 1
$ep.Param[0] = New-Object System.Drawing.Imaging.EncoderParameter ([System.Drawing.Imaging.Encoder]::Quality), $q
$s.Save($dst, $enc, $ep); $s.Dispose(); $b.Dispose()
"$dst $((Get-Item $dst).Length) bytes ${width}x$h"
