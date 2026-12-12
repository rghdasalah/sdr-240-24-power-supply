param([string]$In, [string]$Out, [int]$W = 900, [int]$Q = 60)
# Downscale an image to a small JPEG for one-at-a-time visual QA.
Add-Type -AssemblyName System.Drawing
$src = [System.Drawing.Image]::FromFile((Resolve-Path $In).Path)
$h = [int]($src.Height * $W / $src.Width)
$bmp = New-Object System.Drawing.Bitmap $W, $h
$g = [System.Drawing.Graphics]::FromImage($bmp)
$g.InterpolationMode = 'HighQualityBicubic'
$g.DrawImage($src, 0, 0, $W, $h)
$enc = [System.Drawing.Imaging.ImageCodecInfo]::GetImageEncoders() | Where-Object { $_.MimeType -eq 'image/jpeg' }
$ep = New-Object System.Drawing.Imaging.EncoderParameters 1
$ep.Param[0] = New-Object System.Drawing.Imaging.EncoderParameter ([System.Drawing.Imaging.Encoder]::Quality), ([long]$Q)
$bmp.Save($Out, $enc, $ep)
$g.Dispose(); $bmp.Dispose(); $src.Dispose()
"$Out $([int]((Get-Item $Out).Length/1024)) KB"
