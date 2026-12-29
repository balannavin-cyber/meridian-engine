#!/usr/bin/env python3
"""FX-01 (fix lane, FIX1), order-flow review of 28 Dec 2026, changes 1 and 2: the two rehearsal scripts must stage and
roll back what install.sh installs, against the running build f6c3b7e.

Runs tests/rehearsal/stage.sh and tests/rehearsal/rollback_rehearsal.sh for real, from a throwaway clone of this
repository at HEAD, under a throwaway TAPE_REHEARSAL_VAR (never /var/lib/tape). Shims on PATH stand in for root and
user tape: `id` (uid 0, user tape exists), `sudo -u tape` (runs the command as the caller), `install -o/-g` and
`chown` (ownership dropped), `date +%u/%H%M` (a Saturday noon, so the market-hours refusal does not fire). The venv
python is this interpreter. No network, no credentials, nothing under /var/lib/tape is read or written.

  python3 tests/test_tape_fx01_rehearsal.py [--repo DIR]

What each cell would catch (CLAUDE.md rule 0):
  R1 stage.sh stages trading_calendar.py and trading_calendar.json beside services/, and the staged app's calendar
     reads 2026-12-25 closed (without them the rehearsal only exercises the fail-open path)
  R2 rollback_rehearsal.sh with no argument rolls back to the running build f6c3b7e (was bedced5)
  R3 rollback_rehearsal.sh f6c3b7e succeeds (its fixed close=15:30 stop=15:40 expectation stopped it)
  R4 both rehearsal app directories hold every path install.sh archives (read from install.sh's own archive line)
  R5 after rolling forward, the new build imports trading_calendar as user tape with -I from the app directory, its
     calendar file lies inside that build's directory, and it reads 2026-12-25 closed ("IMPORT OK" line)
  R6 the run ends with current pointing at the new build, and both checks named the build they expected
  R7 a rollback.sh that reports OK without repointing `current` makes the rehearsal refuse (exit 2): the check reads
     where `current` points, not only the SESSION line, which the two builds share (both close 15:45, stop 15:55)
  R8 the box x5 list (tests/rehearsal/box_x5.sh) runs the FX-01 suite, this file and tests/tape_fx01_mutants.py
     --repeat 5, and every file it names exists (review change 3; run_offline.sh's list is pinned by T0.2)
  R9 box_x5.sh refuses (exit 2, before any suite runs) while another heavy job is running -- a stand-in process
     named data1_month.py, the data lane's runner (engine, 29 Dec 2026) -- and runs to TAPE X5 PASS when none is,
     having really invoked python3 on every suite five times and on every harness once (40 calls; found 29 Dec: the
     run() helper executed its LABEL as the command, so every run was "No such file", rc 127, and nothing was tested).
     Run with a `python3` shim on PATH that names the file it was given, and a Saturday-noon `date` shim.
Last line: "TAPE FX-01 REHEARSAL PASS (9/9)" or "... FAIL". Exit 0 / 1.
"""
import argparse
import os
import re
import shutil
import subprocess
import sys
import tempfile

ap = argparse.ArgumentParser()
ap.add_argument("--repo", default=os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
REPO = os.path.abspath(ap.parse_args().repo)
PREV = "f6c3b7e"

SHIMS = {
    "id": '#!/bin/sh\nif [ "$1" = "-u" ]; then echo 0; else exit 0; fi\n',
    "sudo": '#!/bin/sh\nif [ "$1" = "-u" ]; then shift 2; fi\nexec "$@"\n',
    "chown": "#!/bin/sh\nexit 0\n",
    "install": '#!/bin/sh\nset -- "$@"\nout=""\nwhile [ $# -gt 0 ]; do\n  case "$1" in -o|-g) shift 2 ;; *) out="$out\n$1"; shift ;; esac\ndone\n'
               'printf "%b" "$out" | sed 1d | tr "\\n" "\\0" | xargs -0 /usr/bin/install\n',
    "date": '#!/bin/sh\nfor a in "$@"; do case "$a" in +%u*) echo 6/1200; exit 0 ;; esac; done\nexec /usr/bin/date "$@"\n',
}


def install_paths():
    src = open(os.path.join(REPO, "services", "tape_runner", "install.sh"), encoding="utf-8").read()
    m = re.search(r'archive HEAD ((?:[^|\\\n]|\\\n)+?)\\?\s*\n\s*\|\s*tar', src)
    return m.group(1).replace("\\\n", " ").split() if m else []


def setup():
    tmp = tempfile.mkdtemp(prefix="tape_fx01_reh_")
    shim = os.path.join(tmp, "shim")
    os.makedirs(shim)
    for name, body in SHIMS.items():
        p = os.path.join(shim, name)
        open(p, "w").write(body)
        os.chmod(p, 0o755)
    var = os.path.join(tmp, "var")
    os.makedirs(os.path.join(var, "venv", "bin"))
    os.symlink(sys.executable, os.path.join(var, "venv", "bin", "python"))
    clone = os.path.join(tmp, "clone")
    subprocess.run(["git", "clone", "-q", REPO, clone], check=True)
    subprocess.run(["git", "-C", clone, "checkout", "-q", subprocess.run(
        ["git", "-C", REPO, "rev-parse", "HEAD"], capture_output=True, text=True, check=True).stdout.strip()], check=True)
    env = dict(os.environ, PATH=shim + os.pathsep + os.environ["PATH"], TAPE_REHEARSAL_VAR=var,
               PYTHONDONTWRITEBYTECODE="1")
    return tmp, var, clone, env


def sh(env, clone, script, *args):
    p = subprocess.run(["bash", os.path.join(clone, "tests", "rehearsal", script)] + list(args),
                       capture_output=True, text=True, env=env, cwd=clone, timeout=600)
    return p.returncode, (p.stdout + p.stderr)


def calendar_closed(app, env):
    code = ("import sys; sys.path.insert(0, sys.argv[1]); import trading_calendar as tc; "
            "print(tc.get_session_config_for_date('2026-12-25').is_open)")
    p = subprocess.run([sys.executable, "-I", "-c", code, app], capture_output=True, text=True, env=env)
    return p.returncode == 0 and p.stdout.strip() == "False"


cells = []
tmp, var, clone, env = setup()
try:
    rc, out = sh(env, clone, "stage.sh")
    app = os.path.join(var, "rehearsal_app")
    files = all(os.path.isfile(os.path.join(app, f)) for f in ("trading_calendar.py", "trading_calendar.json"))
    cells.append(("R1", rc == 0 and files and calendar_closed(app, env),
                  "rc=%s calendar files staged=%s | %s" % (rc, files, out.strip().splitlines()[-1:])))

    rc, out = sh(env, clone, "rollback_rehearsal.sh")
    psha = subprocess.run(["git", "-C", clone, "rev-parse", "--short=12", PREV], capture_output=True, text=True).stdout.strip()
    nsha = subprocess.run(["git", "-C", clone, "rev-parse", "--short=12", "HEAD"], capture_output=True, text=True).stdout.strip()
    last = (out.strip().splitlines() or [""])[-1]
    cells.append(("R2", rc == 0 and last.startswith("ROLLBACK REHEARSAL OK prev=%s " % psha), "rc=%s last=%r" % (rc, last)))

    rc, out = sh(env, clone, "rollback_rehearsal.sh", PREV)
    last = (out.strip().splitlines() or [""])[-1]
    cells.append(("R3", rc == 0 and last == "ROLLBACK REHEARSAL OK prev=%s new=%s" % (psha, nsha),
                  "rc=%s last=%r" % (rc, last)))

    R = os.path.join(var, "rehearsal_apps")
    paths = install_paths()
    have = {sha: [p for p in paths if os.path.exists(os.path.join(R, sha, p))] for sha in (psha, nsha)}
    cells.append(("R4", bool(paths) and all(have[s] == paths for s in have),
                  "install.sh archives %s; present %s" % (paths, have)))

    imp = [ln for ln in out.splitlines() if ln.startswith("IMPORT OK")]
    want_dir = os.path.realpath(os.path.join(R, nsha)) + os.sep
    cells.append(("R5", rc == 0 and len(imp) == 1 and want_dir in imp[0] and calendar_closed(os.path.join(R, "current"), env),
                  "import lines=%s" % imp))

    cur = os.path.realpath(os.path.join(R, "current"))
    named = ("ROLLED BACK current -> %s/%s" % (R, psha) in out) and ("ROLLED FWD  current -> %s/%s" % (R, nsha) in out)
    cells.append(("R6", rc == 0 and cur == os.path.realpath(os.path.join(R, nsha)) and named,
                  "current=%s rollback/forward lines name the builds=%s" % (cur, named)))

    # R7: commit a rollback.sh that says OK and repoints nothing, in the throwaway clone only, and rehearse again
    rb = os.path.join(clone, "services", "tape_runner", "rollback.sh")
    open(rb, "w").write('#!/usr/bin/env bash\necho "ROLLBACK OK current=$1 (no repoint: R7 fake)"\n')
    subprocess.run(["git", "-C", clone, "-c", "user.name=t", "-c", "user.email=t@t", "commit", "-qam", "R7 fake rollback"],
                   check=True)
    rc, out = sh(env, clone, "rollback_rehearsal.sh", PREV)
    last = (out.strip().splitlines() or [""])[-1]
    cells.append(("R7", rc == 2 and "ROLLED BACK: current -> " in last and "OK" not in last.split(":")[0],
                  "rc=%s last=%r" % (rc, last)))
finally:
    shutil.rmtree(tmp, ignore_errors=True)

x5 = os.path.join(REPO, "tests", "rehearsal", "box_x5.sh")
src = open(x5, encoding="utf-8").read() if os.path.exists(x5) else ""
named = re.findall(r"tests/[A-Za-z0-9_./]+\.py", src)
need = ["tests/test_tape_fx01_calendar_gate.py", "tests/test_tape_fx01_rehearsal.py", "tests/tape_fx01_mutants.py",
        "tests/tape_mutants.py"]
cells.append(("R8", bool(named) and all(n in named for n in need) and all(os.path.exists(os.path.join(REPO, n)) for n in named)
              and '--repeat 5' in src, "named=%s" % named))

# R9 heavy-job refusal in box_x5.sh
tmp9 = tempfile.mkdtemp(prefix="tape_x5_busy_")
stand_in = None
try:
    shim = os.path.join(tmp9, "shim"); os.makedirs(shim)
    with open(os.path.join(shim, "python3"), "w") as fh:
        fh.write('#!/bin/sh\necho "shim ran $1"\nexit 0\n')
    with open(os.path.join(shim, "date"), "w") as fh:
        fh.write(SHIMS["date"])
    for f in ("python3", "date"):
        os.chmod(os.path.join(shim, f), 0o755)
    env9 = dict(os.environ, PATH=shim + os.pathsep + os.environ.get("PATH", ""), HOME=tmp9)

    def x5run():
        r = subprocess.run(["bash", x5], cwd=REPO, env=env9, capture_output=True, text=True, timeout=120)
        return r.returncode, r.stdout + r.stderr

    rc_free, out_free = x5run()
    job = os.path.join(tmp9, "data1_month.py")
    with open(job, "w") as fh:
        fh.write("import time\ntime.sleep(60)\n")
    stand_in = subprocess.Popen([sys.executable, job])
    import time as _t
    _t.sleep(0.5)
    rc_busy, out_busy = x5run()
    calls = out_free.count("shim ran tests/")
    cells.append(("R9", rc_free == 0 and "TAPE X5 PASS" in out_free and calls == 40
                  and rc_busy == 2 and "X5 REFUSED" in out_busy and "data1_month" in out_busy and "rc=" not in out_busy,
                  "free rc=%s calls=%d busy rc=%s busy_out=%r" % (rc_free, calls, rc_busy, out_busy.strip()[-120:])))
finally:
    if stand_in is not None:
        stand_in.kill(); stand_in.wait()
    shutil.rmtree(tmp9, ignore_errors=True)

ok = sum(1 for c in cells if c[1])
for name, good, info in cells:
    print("%s %s  %s" % ("ok" if good else "XX", name, info))
print("TAPE FX-01 REHEARSAL %s (%d/%d)" % ("PASS" if ok == len(cells) else "FAIL", ok, len(cells)))
sys.exit(0 if ok == len(cells) else 1)
