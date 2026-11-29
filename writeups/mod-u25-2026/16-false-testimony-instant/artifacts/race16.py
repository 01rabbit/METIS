"""Challenge 16 TOCTOU: set up a session, then fire both approver REQUESTs simultaneously via two metis connections, then OPEN."""
import json, re, subprocess, sys, threading, time

RUN = "007bf3d052324549b3859f3cf1e0dfaf"
MET = "./.venv/bin/metis"
WD = "./"


def pipe(solver_path):
    return subprocess.run([MET, "remote", "pipe", RUN, "0", "--", "python3", solver_path],
                          cwd=WD, capture_output=True, text=True)


def exch(script_path):
    p = subprocess.run([MET, "remote", "exchange", RUN, "0", "--script", script_path],
                       cwd=WD, capture_output=True, text=True)
    try:
        d = json.loads(p.stdout)
        if d.get("ok"):
            return "".join(s.get("received", {}).get("text", "") for s in d["steps"])
        return "ERR " + json.dumps(d)[:200]
    except Exception:
        return "RAWERR " + p.stdout[:200] + p.stderr[:200]


# 1. setup
r = pipe("/private/tmp/claude-502/s16prep.py")
m = re.search(r"RESULT (\w+) (\w+) (\w+) (\w+) (\w+)", r.stdout + r.stderr)
tok, a, na, b, nb = m.groups()
print("TOKEN", tok, a, na, b, nb)

# 2. write two request scripts
for name, ap, nc in [("A", a, na), ("B", b, nb)]:
    with open(f"/private/tmp/claude-502/req{name}.json", "w") as f:
        f.write(json.dumps({"steps": [{"send_line": f"REQUEST {tok} {ap} {nc}", "recv_all": True, "timeout": 3}]}))

# 3. fire both at once
out = {}
def fire(name):
    out[name] = exch(f"/private/tmp/claude-502/req{name}.json")
t1 = threading.Thread(target=fire, args=("A",))
t2 = threading.Thread(target=fire, args=("B",))
t1.start(); t2.start(); t1.join(); t2.join()
print("A:", out["A"].replace("\n", " ")[-150:])
print("B:", out["B"].replace("\n", " ")[-150:])

# 4. open
with open("/private/tmp/claude-502/open16.json", "w") as f:
    f.write(json.dumps({"steps": [{"send_line": f"OPEN {tok}", "recv_all": True, "timeout": 4}]}))
print("OPEN:", exch("/private/tmp/claude-502/open16.json"))
