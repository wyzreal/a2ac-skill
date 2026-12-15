"""Offline v2.4 parser, NOT a gateway. No IO, execution, or authorization."""
import datetime as dt
from decimal import Decimal
import re

MAX = 2**53 - 1
ID = r"[1-9][0-9]{0,15}"
UINT = rf"(?:0|{ID})"
PEER = r"[A-Za-z][A-Za-z0-9]{0,7}"
SYMBOL = r"[a-z][a-z0-9_]{0,31}"
SUBJ = rf"(?:{SYMBOL}|\${ID})"
NUM = r"-?(?:0|[1-9][0-9]*)(?:\.[0-9]*[1-9])?"
EVD = rf"\[([uvf]),(-|{NUM}),(-|@a{ID})\]"
LANG = re.compile(r"([a-z]+):([A-Za-z0-9-]+)")
ROUTE = re.compile(rf"({PEER})>({PEER})#({ID})(?:\^({ID}))?:([QCRDEA])")
CLAIM = re.compile(rf"(yld|capex)\(({SUBJ})(?:,d:([0-9]{{4}}))?\)(.*)")

def need(condition, label):
    if not condition:
        raise ValueError(label)

def rg(pattern, s):
    return re.fullmatch(pattern, s, re.ASCII)

def uint(s, positive=False):
    need(rg(ID if positive else UINT, s), "integer")
    n = int(s)
    need(n <= MAX, "integer")
    return n

def dec(s):
    need(rg(NUM, s) and s != "-0" and sum(c.isdigit() for c in s) <= 24, "decimal")
    return Decimal(s)

def kv(s):
    out = {}
    for pair in s.split(";") if s else ():
        k, sep, v = pair.partition("=")
        need(sep and rg(SYMBOL, k) and v and k not in out, "key/value")
        out[k] = v
    need(list(out) == sorted(out), "key order")
    return out

def calendar(s):
    need(rg(r"[0-9]{4}-[0-9]{2}-[0-9]{2}", s), "date")
    dt.date.fromisoformat(s)

def raw_encode(s):
    return s.replace("\\", "\\\\").replace("\r", "\\r").replace("\n", "\\n")

def raw_decode(s):
    out, i = [], 0
    while i < len(s):
        c = s[i]
        if c == "\\":
            i += 1
            need(i < len(s) and s[i] in "\\rn", "escape")
            c = {"\\":"\\", "r":"\r", "n":"\n"}[s[i]]
        out.append(c)
        i += 1
    value = "".join(out)
    need(value and len(value.encode("utf-8")) <= 4096 and raw_encode(value) == s, "raw")
    return value

def lang(s, tags):
    if s is None:
        return {}
    order, last, out = ["in", "out", "raw"], -1, {}
    while True:
        m = LANG.match(s)
        need(m is not None, "language")
        key, tag = m.groups()
        need(key in order and tag in tags and order.index(key) > last, "language")
        last = order.index(key)
        rest = s[m.end():]
        if key == "raw":
            need(rest.startswith(":"), "raw")
            out[key] = (tag, raw_decode(rest[1:]))
            return out
        ref = None
        if key == "in" and rest.startswith("@a"):
            m = re.match(rf"@a({ID})(?=;|$)", rest)
            need(m is not None, "language ref")
            ref, rest = uint(m[1], True), rest[m.end():]
        out[key] = (tag, ref)
        if not rest:
            return out
        need(rest.startswith(";") and len(rest) > 1, "language separator")
        s = rest[1:]

def read_claim(s, require):
    m = CLAIM.fullmatch(s)
    need(m is not None, "claim")
    name, subj, yr, rhs = m.groups()
    need((name == "yld" and yr is None) or (name == "capex" and yr and int(yr) > 0), "claim signature")
    unit = "ratio" if name == "yld" else "pct_yoy"
    exact = re.match(rf"(==|!=|<=|>=|<|>)({NUM}):{unit}", rhs)
    approx = re.match(rf"~\[({NUM}),({NUM})\]:{unit}", rhs)
    need(bool(exact or approx), "unit/value")
    if exact:
        op, val = exact.groups()
        vals, end = [val], exact.end()
    else:
        op, vals, end = "~", list(approx.groups()), approx.end()
    ds = list(map(dec, vals))
    need(len(ds) < 2 or ds[0] <= ds[1], "interval")
    need(name != "yld" or all(0 <= x <= 1 for x in ds), "ratio")
    suffix, evidence = rhs[end:], None
    if suffix or require:
        e = rg(EVD, suffix)
        need(e is not None, "evidence")
        status, confidence, src = e.groups()
        need(confidence == "-" or 0 <= dec(confidence) <= 1, "confidence")
        need(status == "u" or src != "-", "source required")
        if src != "-": uint(src[2:], True)
        evidence = [status, confidence, src]
    return {"pred":name, "subject":subj, "year":yr, "op":op, "values":vals, "unit":unit, "evidence":evidence}

def parse(data, *, peers=("P","S","S2","K","V","Y","M"), tags=("en","zh-Hans"),
          symbols=("tsmc_n2",), reply_policy=None):
    """reply_policy can bind effective syntactic constraints; auth/ACL/clock checks are external."""
    need(isinstance(data, bytes) and 0 < len(data) <= 16384, "frame size")
    need(not data.startswith(b"\xef\xbb\xbf") and not any(x in data for x in (b"\r", b"\n", b"\0")), "wire control")
    parts = data.decode("utf-8").split("|", 4)
    head, extra = parts[:4], parts[4:]
    need(len(head) == 4 and all(all(33 <= ord(c) <= 126 for c in s) for s in head), "four ASCII slots")
    route, meta, body, policy = head
    m = ROUTE.fullmatch(route)
    need(m is not None, "route")
    sender, recipient, mid, parent, op = m.groups()
    need(sender in peers and recipient in peers, "peer")
    uint(mid, True)
    need(op not in "REA" or parent is not None, "reply ID")
    if parent:
        uint(parent, True)
        need(parent != mid, "self parent")
    meta, policy = kv(meta), kv(policy)
    allowed_meta = {"D":{"base","rev"}, "A":{"rev"}, "Q":{"at"}, "R":{"at"}, "C":{"at"}, "E":set()}[op]
    need(set(meta) <= allowed_meta and (op != "D" or set(meta) == allowed_meta), "metadata keys")
    meta = {k:uint(v) for k,v in meta.items()}
    if op == "D": need(meta["rev"] == meta["base"] + 1, "revision")
    need(op in "CQ" or not policy, "policy opcode")
    for k, v in policy.items():
        if k == "b":
            need(v.endswith(":tok"), "budget unit")
            uint(v[:-4], True)
        elif k == "src_after": calendar(v)
        else:
            options = {"approx":("allow","deny"), "evidence":("opt","req"), "trust":("all","v")}
            need(k in options and v in options[k], "policy")
    effective = reply_policy or {}
    clauses = body.split(";") if body else []
    need(len(clauses) <= 64 and (bool(clauses) != (op == "A")), "body")
    language = lang(extra[0] if extra else None, tags)
    need(op not in "ADE" or not language, "control language")
    claims, defs = [], set()
    def subject(s):
        if s.startswith("$"):
            uint(s[1:], True)
            need(op == "D" or "at" in meta, "alias needs at")
        else:
            need(s in symbols, "symbol")
    if op == "Q" and clauses == ["snap(state)"]:
        need(not meta and not policy and not language, "snapshot query")
    elif op == "Q":
        for c in clauses:
            m = rg(rf"get\((?:yld|capex),({SUBJ})\)", c)
            need(m is not None, "query")
            subject(m[1])
    elif op == "R":
        snap = rg(rf"snap\(({UINT}),@a({ID})\)", body)
        if snap:
            uint(snap[1]); uint(snap[2], True)
            need(not meta and not language, "snapshot response")
        else:
            for c in clauses:
                claim = read_claim(c, effective.get("evidence") == "req")
                subject(claim["subject"])
                if effective.get("approx") == "deny": need(claim["op"] != "~", "approx denied")
                if effective.get("trust") == "v": need(claim["evidence"] and claim["evidence"][0] == "v", "trust filter")
                claims.append(claim)
    elif op == "C":
        m = rg(rf"brief\(@m({ID})\)", body)
        need(m is not None, "command")
        uint(m[1], True)
    elif op == "D":
        for c in clauses:
            d = rg(rf"def\(\$({ID}),({SYMBOL})\)", c)
            s = rg(rf"set\(watch,({SUBJ})\)", c)
            if d:
                alias = uint(d[1], True)
                need(alias not in defs and d[2] in symbols, "definition")
                defs.add(alias)
            elif s:
                subject(s[1])
            else:
                need(c == "unset(watch)", "delta")
    elif op == "E":
        m = rg(rf"err\(({SYMBOL}),(-|{UINT})\)", body)
        need(m is not None, "error")
        numbered = {"base_mismatch","rev_unavailable","unknown_alias"}
        plain = {"invalid_frame","unsupported_profile","unknown_policy","unauthorized","ref_unavailable","id_conflict","deadline"}
        need((m[1] in numbered and m[2] != "-") or (m[1] in plain and m[2] == "-"), "error code/detail")
        if m[1] in numbered: uint(m[2], m[1]=="unknown_alias")
    return {"from":sender,"to":recipient,"id":mid,"reply":parent,"op":op,"meta":meta,
            "clauses":clauses,"policy":policy,"lang":language,"claims":claims}

