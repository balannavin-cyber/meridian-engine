# <!-- pk: lane=margin; git=meridian-engine:docs/research/margin/margin_inventory.py -->
"""Margin lane, Stage 1 step 1: inventory of a SPAN XML risk file.

Run on Local (PowerShell), from anywhere:
  python -I margin_inventory.py <zip-or-xml> [<zip-or-xml> ...]
For each file it writes <name>_inventory.txt next to this script's working dir:
  1. every element path (to depth 6) with its count;
  2. every options product whose name or code mentions NIFTY or SENSEX/BSX:
     pfId, code, name, number of expiries, the expiry dates, options per expiry;
  3. the full text of every combined-commodity block (ccDef) that links to
     those products: spread tiers, short-option minimum, scan settings.
No option price, no price scan figure and no index level is written (Q1-R).
Standard library only.
"""
import sys, os, zipfile, io, collections
import xml.etree.ElementTree as ET

WANT = ("NIFTY", "SENSEX", "BSX")
HIDE = {"priceScan", "p"}  # in ccDef dumps: price-scan points imply an index level; never written

def open_xml(path):
    if path.lower().endswith(".zip"):
        z = zipfile.ZipFile(path)
        name = [n for n in z.namelist() if n.lower().endswith((".xml", ".spn"))][0]
        return io.BytesIO(z.read(name)), name
    return open(path, "rb"), os.path.basename(path)

def text_of(el, depth=0):
    """Indented dump of an element, hiding price-like tags."""
    pad = "  " * depth
    out = []
    kids = list(el)
    if el.tag in HIDE:
        return [f"{pad}<{el.tag}>[hidden]"]
    if not kids:
        return [f"{pad}<{el.tag}>{(el.text or '').strip()}"]
    out.append(f"{pad}<{el.tag}>")
    for k in kids:
        out.extend(text_of(k, depth + 1))
    return out

def inventory(path):
    fh, inner = open_xml(path)
    paths = collections.Counter()
    stack = []
    products = {}            # pfId -> dict
    ccdefs = []              # (cc code, element dump, linked pfIds)
    for ev, el in ET.iterparse(fh, events=("start", "end")):
        if ev == "start":
            stack.append(el.tag)
            if len(stack) <= 6:
                paths["/".join(stack)] += 1
            continue
        # end event
        tag = el.tag
        if tag == "oopPf":
            code = (el.findtext("pfCode") or "").strip()
            name = (el.findtext("name") or "").strip()
            if any(w in code.upper() or w in name.upper() for w in WANT):
                series = []
                for s in el.findall("series"):
                    series.append(((s.findtext("pe") or "").strip(), len(s.findall("opt"))))
                products[(el.findtext("pfId") or "").strip()] = {
                    "code": code, "name": name, "series": series,
                    "settings": {t: (el.findtext(t) or "").strip()
                                 for t in ("exercise", "currency", "cvf", "valueMeth", "priceMeth", "setlMeth", "priceModel")},
                }
            el.clear()
        elif tag == "ccDef":
            links = [((p.findtext("pfId") or "").strip(), (p.findtext("pfCode") or "").strip(), (p.findtext("pfType") or "").strip())
                     for p in el.findall("pfLink")]
            ccdefs.append(((el.findtext("cc") or "").strip(), text_of(el), links))
            el.clear()
        elif not any(a in ("oopPf", "ccDef") for a in stack[:-1]):
            el.clear()  # keep memory small; products and ccDefs are kept whole
        stack.pop()
    out = [f"INVENTORY of {os.path.basename(path)} (inner file {inner})", ""]
    out.append("== 1. Element paths (depth <= 6) and counts ==")
    for p, n in sorted(paths.items()):
        out.append(f"{n:8d}  {p}")
    out.append("")
    out.append("== 2. Index options products ==")
    for pid, pr in products.items():
        out.append(f"pfId {pid}  code {pr['code']}  name {pr['name']}  settings {pr['settings']}")
        out.append(f"   expiries: {len(pr['series'])}")
        for pe, n in pr["series"]:
            out.append(f"     {pe}: {n} options")
    out.append("")
    out.append("== 3. ccDef blocks linked to those products ==")
    ids = set(products)
    hits = 0
    for cc, dump, links in ccdefs:
        if any(l[0] in ids and l[2] == "OOP" or l[1] in {p['code'] for p in products.values()} for l in links):
            hits += 1
            out.append(f"--- ccDef {cc}  links {links}")
            out.extend(dump)
    if not hits:
        out.append("(none matched by pfLink; listing all ccDef codes and links instead)")
        for cc, dump, links in ccdefs:
            out.append(f"ccDef {cc}: {links}")
    target = os.path.basename(path) + "_inventory.txt"
    with open(target, "w", encoding="utf-8") as f:
        f.write("\n".join(out))
    print("written:", target, f"({len(products)} products, {hits} ccDef blocks)")

if __name__ == "__main__":
    for p in sys.argv[1:]:
        inventory(p)
