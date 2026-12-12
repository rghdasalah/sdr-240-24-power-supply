# launch_full_validation.ps1 - starts run_full_validation.py detached (WMI-created, survives the calling session).
# Progress: validation\full_run\run_state.json and validation\full_run\runner_<stamp>.out
$here = Split-Path -Parent $MyInvocation.MyCommand.Path
$dir  = Join-Path (Split-Path -Parent $here) "validation\full_run"
New-Item -ItemType Directory -Force $dir | Out-Null
$out  = Join-Path $dir ("runner_" + (Get-Date -Format "yyyyMMdd-HHmmss") + ".out")
$py   = (Get-Command py).Source
"===== launch $(Get-Date -Format s)" | Out-File -Encoding utf8 $out
$cmd  = "cmd.exe /c `"`"$py`" -3.14 -I `"$here\run_full_validation.py`" < NUL >> `"$out`" 2>&1`""
$r = Invoke-CimMethod -ClassName Win32_Process -MethodName Create -Arguments @{CommandLine = $cmd; CurrentDirectory = $here}
if ($r.ReturnValue -ne 0) { Write-Error "launch failed: $($r.ReturnValue)"; exit 1 }
"launched cmd PID $($r.ProcessId); follow $out"
