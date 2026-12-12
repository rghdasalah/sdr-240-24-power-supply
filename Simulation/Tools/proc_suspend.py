"""
proc_suspend.py - suspend / resume running LTspice batch jobs WITHOUT terminating them (no work lost).

  py -3.14 -I proc_suspend.py suspend <substring>   e.g. "S2_PFC\\S2_T0"  (matches the -b netlist path)
  py -3.14 -I proc_suspend.py resume
  py -3.14 -I proc_suspend.py status

The suspended PIDs are recorded in suspended_jobs.json next to this script, so `resume`
acts on exactly the processes that were suspended. Uses ntdll NtSuspendProcess/NtResumeProcess.
"""
import ctypes, json, os, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__))
STATE = os.path.join(HERE, "suspended_jobs.json")
k32, nt = ctypes.windll.kernel32, ctypes.windll.ntdll
PROCESS_SUSPEND_RESUME = 0x0800


def ltspice_jobs():
    out = subprocess.run(["powershell", "-NoProfile", "-Command",
                          "Get-CimInstance Win32_Process -Filter \"Name='LTspice.exe'\" | "
                          "ForEach-Object { \"$($_.ProcessId)|$($_.CommandLine)\" }"],
                         capture_output=True, text=True).stdout
    return [(int(l.split("|", 1)[0]), l.split("|", 1)[1]) for l in out.splitlines() if "|" in l]


def act(pid, fn):
    h = k32.OpenProcess(PROCESS_SUSPEND_RESUME, False, pid)
    if not h:
        return False
    r = fn(h)
    k32.CloseHandle(h)
    return r == 0


if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd == "suspend-pids":      # explicit PIDs (no process listing): suspend-pids pid=label pid=label ...
        jobs = [(int(a.split("=", 1)[0]), a.split("=", 1)[1]) for a in sys.argv[2:]]
        cmd = "suspend"
    elif cmd == "suspend":
        sub = sys.argv[2]
        jobs = [(p, c) for p, c in ltspice_jobs() if " -b " in c and sub.lower() in c.lower()]
    if cmd == "suspend":
        done = {str(p): c for p, c in jobs if act(p, nt.NtSuspendProcess)}
        prev = json.load(open(STATE)) if os.path.exists(STATE) else {}
        prev.update(done)
        json.dump(prev, open(STATE, "w"), indent=1)
        print("suspended:", json.dumps(done, indent=1))
    elif cmd == "resume":
        prev = json.load(open(STATE)) if os.path.exists(STATE) else {}
        for p, c in prev.items():
            print(p, "resumed" if act(int(p), nt.NtResumeProcess) else "NOT FOUND", c)
        os.remove(STATE) if os.path.exists(STATE) else None
    else:
        print(json.load(open(STATE)) if os.path.exists(STATE) else "nothing suspended")
