#!/usr/bin/env python3
"""Regenerate the seven project-knowledge files from a clone of meridian-engine (S100; supersedes pk_extract_s99.py).
Usage: python3 pk_extract_s100.py <repo_root> <out_dir>
After the S100-A split, tech_debt.md holds the open entries only, so tech_debt_LATEST.md is a plain copy.
Enhancement Register: Parts 1-3. merdian_reference: minus _meta, change_log, session_log, _sNN_addendum keys.
CURRENT.md, agentic_layer_roadmap_S90.md, session_log.md, CLAUDE_history.md: plain copies."""
import json, os, re, shutil, subprocess, sys
repo, out = sys.argv[1], sys.argv[2]; os.makedirs(out, exist_ok=True)
head = subprocess.run(["git", "-C", repo, "rev-parse", "--short", "HEAD"], capture_output=True, text=True).stdout.strip()
P = lambda *a: os.path.join(repo, *a)
def banner(p, what):
    return (f"> **Project-knowledge extract — {what}.** Generated from `{p}` at `{head}`. The full file, with its history, "
            f"lives in the repo (`https://github.com/balannavin-cyber/meridian-engine`). Regenerated at every doc-close; never edited by hand.\n\n")
shutil.copyfile(P("docs/registers/tech_debt.md"), os.path.join(out, "tech_debt_LATEST.md"))
E = open(P("docs/registers/MERDIAN_Enhancement_Register.md"), encoding="utf-8").read().split("\n")
i4 = next(i for i, l in enumerate(E) if l.startswith("## Part 4"))
open(os.path.join(out, "MERDIAN_Enhancement_Register_LATEST.md"), "w", encoding="utf-8").write(
    banner("docs/registers/MERDIAN_Enhancement_Register.md", "Parts 1–3") + "\n".join(E[:i4]) + "\n\n---\n\n*Part 4 entry blocks: repo only.*\n")
j = json.load(open(P("docs/registers/merdian_reference.json"), encoding="utf-8"))
drop = [k for k in j if k in ("_meta", "change_log", "session_log") or re.match(r"_s\d+_addendum", k)]
lat = {"_pk_extract": f"Extract at {head}; dropped keys (repo only): {', '.join(drop)}", **{k: v for k, v in j.items() if k not in drop}}
open(os.path.join(out, "merdian_reference_LATEST.json"), "w", encoding="utf-8").write(json.dumps(lat, ensure_ascii=False, indent=1))
for f in ("docs/session_notes/CURRENT.md", "docs/registers/agentic_layer_roadmap_S90.md",
          "docs/session_notes/session_log.md", "docs/registers/CLAUDE_history.md"):
    shutil.copy(P(f), out)
print(f"HEAD {head}; 7 files in {out}")
