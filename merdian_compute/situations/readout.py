"""Fixed, versioned Readout templates for SC-3 (frozen text, section 5.1: no generated commentary in v1).

Every sentence is made from stored facts only. Numbers are printed as stored, never rounded here.
"""

from __future__ import annotations

TEMPLATE_VERSION = "SC3-READOUT-1"

EVIDENCE_LINE = "Indicative quote from one chain run; not an executable price."


def _t(ts) -> str:
    return ts.strftime("%H:%M")


def _gap_text(gap: list) -> str:
    if not gap:
        return ""
    miss = sum(1 for g in gap if g["reason"] == "RUN_MISSING")
    bad = len(gap) - miss
    return (f" {len(gap)} cycle(s) without a valid price lie between ({_t(gap[0]['cycle_ts'])} to "
            f"{_t(gap[-1]['cycle_ts'])}: chain run missing {miss}, quote unusable {bad}); this is a difference "
            f"between two observations, not a continuously observed move.")


def render(row: dict, name: str) -> str:
    k, f = row["kind"], row["facts"]
    if k == "SUSPENDED_NO_QUOTE":
        why = "the chain run is missing" if f["reason"] == "RUN_MISSING" else "a leg has no usable quote"
        head = "awaiting a first usable quote" if f.get("anchor_pending") else "no usable quote this cycle"
        return f"{name} at {_t(row['cycle_ts'])}: {head} ({why}). Nothing is filled or carried forward."
    if k == "RESOLVED":
        why = {"CONTRACT_STOPPED": "the contract has stopped", "SESSION_ENDED": "the session has ended",
               "WITHDRAWN": "the instrument was withdrawn"}[f["reason"]]
        return f"{name} at {_t(row['cycle_ts'])}: resolved, {why}."
    price = f"net mid {f['net_mid']}, spread {f['spread']}, spot {f['spot']}"
    if k == "DETECTED":
        late = (f" Named at {_t(f['selected_at'])}; the first usable quote came at {_t(row['cycle_ts'])}, "
                f"later than selection." if f["anchor_later_than_selection"] else "")
        return f"{name}: price anchor at {_t(row['cycle_ts'])}, {price}.{late} {EVIDENCE_LINE}"
    if k == "MARK":
        return (f"{name} at {_t(row['cycle_ts'])}: {price}; no resolvable change since "
                f"{_t(f['reference_cycle_ts'])}.{_gap_text(row['gap'])}")
    word = {"DEVELOPING": "a further resolvable change in the same direction",
            "CHANGED": "a resolvable change in the opposite direction",
            "AFTER_GAP": "a resolvable difference observed after a gap"}[k]
    return (f"{name} at {_t(row['cycle_ts'])}: {word} ({f['direction']}), net mid {f['reference_net_mid']} at "
            f"{_t(f['reference_cycle_ts'])} to {f['net_mid']} now; larger than the wider spread {f['threshold']}. "
            f"Since the anchor: net mid {f['change_since_anchor']['net_mid']}, spot "
            f"{f['change_since_anchor']['spot']}.{_gap_text(row['gap'])} {EVIDENCE_LINE}")
