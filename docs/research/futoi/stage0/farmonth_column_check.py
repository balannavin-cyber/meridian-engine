#!/usr/bin/env python3
"""Computes, rather than recalls, two numbers for the far-month note:
the loader's column allow-list vs the source CSV's header row.

Reads only: the downloaded CSV in this directory, and the loader's source text
(for its TARGET_TABLE_COLUMNS literal). Writes nothing. No credential, no DB.
"""
from __future__ import annotations

import ast
import csv
import re

CSV_PATH = "scripmaster_source_2026-11-28.csv"
LOADER = "/home/ssm-user/meridian-foi/reload_dhan_scripmaster.py"

with open(CSV_PATH, encoding="utf-8-sig", newline="") as fh:
    header = [h.strip() for h in next(csv.reader(fh))]

src = open(LOADER, encoding="utf-8").read()
literal = re.search(r"TARGET_TABLE_COLUMNS = (\{.*?\n\})", src, re.S).group(1)
allow = ast.literal_eval(literal)

named = [h for h in header if h]
kept = [h for h in named if h in allow]
dropped = [h for h in named if h not in allow]

print(f"csv_fields_incl_trailing_blank={len(header)} csv_named_headers={len(named)}")
print(f"allow_list_names={len(allow)} kept={len(kept)} dropped={len(dropped)}")
print("dropped:", ", ".join(sorted(dropped)))
print("allow_list_names_absent_from_csv:",
      ", ".join(sorted(a for a in allow if a not in named)))
for field in ("SECURITY_ID", "INSTRUMENT", "UNDERLYING_SYMBOL", "SM_EXPIRY_DATE",
              "LOT_SIZE", "DISPLAY_NAME", "INSTRUMENT_TYPE", "SYMBOL_NAME"):
    print(f"  {field}: in_csv={field in named} in_allow_list={field in allow}")
