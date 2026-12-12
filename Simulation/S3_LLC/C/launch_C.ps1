# launch_C.ps1 - start run_C.py detached from the calling session (created by WMI, so it is not a child
# of the terminal process and survives the session ending).
#   powershell -NoProfile -ExecutionPolicy Bypass -File launch_C.ps1 build_C4 e1b_ovl e3a_ovp0 ... [--wait] [--force]
# Each launch writes its own log runs\runner_<stamp>.out (a shared file is locked by a running cmd redirect).
# Status: newest file in runs\ ; lock file run_C.lock holds the PID of the runner using LTspice.
$here = Split-Path -Parent $MyInvocation.MyCommand.Path
$dir  = Join-Path $here "runs"
New-Item -ItemType Directory -Force $dir | Out-Null
$out  = Join-Path $dir ("runner_" + (Get-Date -Format "yyyyMMdd-HHmmss") + ".out")
$py   = (Get-Command py).Source
$argl = ($args | ForEach-Object { $_ }) -join " "
"===== launch $(Get-Date -Format s) : $argl" | Out-File -Encoding utf8 $out
$cmd  = "cmd.exe /c `"`"$py`" -3.14 -I `"$here\run_C.py`" $argl < NUL >> `"$out`" 2>&1`""
$r = Invoke-CimMethod -ClassName Win32_Process -MethodName Create -Arguments @{CommandLine = $cmd; CurrentDirectory = $here}
if ($r.ReturnValue -ne 0) { Write-Error "launch failed: $($r.ReturnValue)"; exit 1 }
"launched cmd PID $($r.ProcessId); follow $out"
