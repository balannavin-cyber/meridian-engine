"""The Dhan quote request's response classifier (plan section 9.1). Pure functions: no HTTP
request, no socket -- the invoker (runner.py) owns the actual dhan transport and hands this module
the outcome."""
from __future__ import annotations

import json
import re

TRANSIENT_CLASSES = {"dhan_throttle", "dhan_nonjson", "dhan_no_data", "dhan_timeout", "dhan_5xx"}
AUTH_CLASSES = {"dhan_auth"}


def classify(http_status, body_text):
    if http_status in (401, 403):
        return "dhan_auth"
    if http_status == 429:
        return "dhan_throttle"
    if body_text and "DH-901" in body_text:
        return "dhan_auth"
    if body_text and "DH-904" in body_text:
        return "dhan_throttle"
    if isinstance(http_status, int) and 500 <= http_status < 600:
        return "dhan_5xx"
    if body_text is None:
        # No body text at all (distinct from a parseable JSON body that explicitly lacks "data",
        # which IS dhan_no_data below) is not itself a fault -- a 200 with nothing to say either
        # way is treated as ok; whatever the caller does with an empty/missing block is its own
        # per-contract ABSENT-AS-ZERO handling (plan section 6.3), not a classification fault.
        return "ok"
    try:
        parsed = json.loads(body_text)
    except (ValueError, TypeError):
        return "dhan_nonjson"
    if not isinstance(parsed, dict) or "data" not in parsed or parsed.get("data") is None:
        return "dhan_no_data"
    return "ok"


def classify_exception(exc):
    """Every exception this layer catches (timeout, connection error) has no HTTP status at all --
    classified separately from classify() for exactly that reason (plan section 9.1)."""
    return "dhan_timeout"


_NAME_RE = re.compile(r"[^A-Za-z0-9_.]")


def exception_name(exc):
    """The class name of a failed request, and nothing else. The live Dhan client raises
    RuntimeError("dhan request failed: <ClassName>") precisely so that only a class name crosses
    its boundary; that suffix is taken when present, else the exception's own class name. Either
    way the result is cut to [A-Za-z0-9_.] and 64 characters, so no message text, URL, header or
    token can ride along."""
    msg = str(exc) if exc is not None else ""
    prefix = "dhan request failed: "
    name = msg[len(prefix):] if msg.startswith(prefix) else type(exc).__name__
    return _NAME_RE.sub("", name)[:64] or "Exception"


def describe(cls, http_status=None, exc_name=None):
    """The failure class recorded for an unanswered request (engine ruling, 2 Jan 2027): the
    classifier's class, then the exception's class name or the HTTP status -- e.g.
    "dhan_throttle:429", "dhan_timeout:TimeoutError", "dhan_no_data:200". Never the body, the
    token or a header: nothing here reads them."""
    detail = exc_name if exc_name else (str(http_status) if http_status is not None else "none")
    return "%s:%s" % (cls, detail)
