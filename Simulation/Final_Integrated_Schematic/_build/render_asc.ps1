# render_asc.ps1 - renders an .asc with LTspice itself: starts a private LTspice GUI on the file, enlarges its window
# off-screen, zooms to fit (Space), captures it with PrintWindow, saves PNG (+ optional downscaled JPEG preview),
# then closes only the LTspice process it started. Nothing is saved back to the .asc.
param([string]$asc, [string]$png, [int]$w = 7200, [int]$h = 4400, [string]$jpg = "", [int]$jpgw = 1400,
      [string]$crop = "")   # crop "x,y,w,h" in window pixels (applied before saving), optional
$ErrorActionPreference = "Stop"
Add-Type @"
using System; using System.Runtime.InteropServices;
public class RW {
 [DllImport("user32.dll")] public static extern bool SetProcessDPIAware();
 [DllImport("user32.dll")] public static extern bool PrintWindow(IntPtr h, IntPtr dc, uint f);
 [DllImport("user32.dll")] public static extern bool SetWindowPos(IntPtr h, IntPtr a, int x, int y, int cx, int cy, uint f);
 [DllImport("user32.dll")] public static extern bool ShowWindow(IntPtr h, int c);
 [DllImport("user32.dll")] public static extern bool SetForegroundWindow(IntPtr h);
 [DllImport("user32.dll")] public static extern bool GetWindowRect(IntPtr h, out RECT r);
 public struct RECT { public int L, T, R, B; }
}
"@
[RW]::SetProcessDPIAware() | Out-Null
Add-Type -AssemblyName System.Drawing, System.Windows.Forms
$exe = "C:\Users\pc\AppData\Local\Programs\ADI\LTspice\LTspice.exe"
$p = Start-Process -FilePath $exe -ArgumentList "`"$asc`"" -PassThru
try {
  $t0 = Get-Date
  while ($p.MainWindowHandle -eq 0 -and ((Get-Date) - $t0).TotalSeconds -lt 40) { Start-Sleep -Milliseconds 300; $p.Refresh() }
  if ($p.MainWindowHandle -eq 0) { throw "no window" }
  Start-Sleep -Seconds 3
  $hw = $p.MainWindowHandle
  [RW]::ShowWindow($hw, 1) | Out-Null
  [RW]::SetWindowPos($hw, [IntPtr]::Zero, 0, 0, $w, $h, 0x0040) | Out-Null
  Start-Sleep -Seconds 2
  [RW]::SetForegroundWindow($hw) | Out-Null
  Start-Sleep -Milliseconds 500
  [System.Windows.Forms.SendKeys]::SendWait(" ")
  Start-Sleep -Seconds 3
  $r = New-Object RW+RECT; [RW]::GetWindowRect($hw, [ref]$r) | Out-Null
  $ww = $r.R - $r.L; $hh = $r.B - $r.T
  $bmp = New-Object System.Drawing.Bitmap $ww, $hh
  $g = [System.Drawing.Graphics]::FromImage($bmp); $dc = $g.GetHdc()
  [RW]::PrintWindow($hw, $dc, 2) | Out-Null
  $g.ReleaseHdc($dc); $g.Dispose()
  if ($crop) { $c = $crop.Split(",") | % { [int]$_ }; $bmp2 = $bmp.Clone((New-Object System.Drawing.Rectangle $c[0], $c[1], $c[2], $c[3]), $bmp.PixelFormat); $bmp.Dispose(); $bmp = $bmp2 }
  $bmp.Save($png, [System.Drawing.Imaging.ImageFormat]::Png)
  "saved $png $($bmp.Width)x$($bmp.Height) (window ${ww}x${hh})"
  if ($jpg) {
    $sh = [int]($bmp.Height * $jpgw / $bmp.Width)
    $s = New-Object System.Drawing.Bitmap $jpgw, $sh
    $g2 = [System.Drawing.Graphics]::FromImage($s); $g2.InterpolationMode = "HighQualityBicubic"
    $g2.DrawImage($bmp, 0, 0, $jpgw, $sh); $g2.Dispose()
    $enc = [System.Drawing.Imaging.ImageCodecInfo]::GetImageEncoders() | ? { $_.MimeType -eq "image/jpeg" }
    $ep = New-Object System.Drawing.Imaging.EncoderParameters 1
    $ep.Param[0] = New-Object System.Drawing.Imaging.EncoderParameter ([System.Drawing.Imaging.Encoder]::Quality), 80L
    $s.Save($jpg, $enc, $ep); $s.Dispose()
    "preview $jpg $((Get-Item $jpg).Length) bytes"
  }
  $bmp.Dispose()
} finally {
  if (-not $p.HasExited) { Stop-Process -Id $p.Id -Force }
}
