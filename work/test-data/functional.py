"""Functional QA data. Recipes specify known labels, never detect from log text."""

import argparse
import hashlib
import json
from dataclasses import dataclass, replace
from datetime import datetime, timedelta, timezone
from pathlib import Path


ROOT = Path(__file__).parent
UTC = timezone.utc
BASE = datetime(2028, 2, 28, 23, 59, 58, tzinfo=UTC)
SAMPLE = datetime(2025, 7, 3, 10, 0, 0, tzinfo=UTC)
WEB_ZONE = timezone(timedelta(hours=5, minutes=30))
AUTH_ZONE = timezone(-timedelta(hours=3, minutes=30))
MONTHS = "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()
SAMPLE_CLOCK = {"year": 2025, "zone": "UTC"}
NEW_CLOCK = {"year": 2028, "zone": "-03:30"}
P, Q, R = "192.0.2.31", "198.51.100.62", "203.0.113.93"
S, Z = "192.0.2.145", "198.51.100.177"
RULES = {
    "W-LOGIN": {"method": "POST", "route": "/login", "status": 401, "minimum": 4,
                "seconds": 5, "optional_later_status": 200, "key": ["source"]},
    "W-ADMIN": {"path_or_descendants": "/admin", "status": 403, "minimum": 3,
                "seconds": 5, "key": ["source"]},
    "W-PATHS": {"distinct": "path", "minimum": 7, "seconds": 1, "key": ["source"]},
    "W-API": {"method": "POST", "route_prefix": "/api/", "minimum": 5, "seconds": 1,
              "includes_status": 429, "key": ["source", "route"]},
    "W-TRAVERSAL": {"indicator": "parent-directory segment", "per": "request"},
    "W-SQL": {"sequences": ["UNION SELECT", "DROP TABLE"], "case_sensitive": False, "per": "request"},
    "A-LOGIN": {"kind": "SSH failure", "minimum": 4, "seconds": 5,
                "optional_later": "SSH acceptance", "key": ["source", "account"]},
    "A-USERS": {"kind": "SSH failure for invalid user", "distinct": "account",
                "minimum": 3, "seconds": 5, "key": ["source"]},
    "A-SUDO": {"file_argument": "/etc/shadow", "per": "sudo record"},
    "X-LOGIN": {"requires": ["W-LOGIN", "A-LOGIN"], "key": ["source"], "seconds": 5},
    "X-PROBE": {"requires": ["W-ADMIN", "A-USERS"], "key": ["source"], "seconds": 5,
                "optional_in_window": "W-TRAVERSAL"},
}


@dataclass(frozen=True)
class Row:
    id: str
    raw: str
    at: datetime | None
    state: str = "event"


def ids(rows):
    return [r.id for r in rows]


def local(rule, rows, key, label=None):
    return {"id": label or rule, "rule": rule, "key": key, "members": ids(rows)}


def source(ip):
    return {"source": ip}


def acct(ip, user):
    return {"source": ip, "account": user}


def pair(rule, left, right, windows):
    return {"rule": rule, "local_pair": [left, right], "windows": [ids(w) for w in windows]}


def web(id_, sec, ip=P, method="POST", target="/login", status=401):
    at = BASE + timedelta(seconds=sec)
    loc = at.astimezone(WEB_ZONE)
    stamp = f"{loc.day:02}/{MONTHS[loc.month-1]}/{loc.year}:{loc:%H:%M:%S} {loc:%z}"
    return Row(id_, f'{ip} - - [{stamp}] "{method} {target} HTTP/1.1" {status} 48', at)


def auth(id_, sec, ip=P, user="alder", kind="failure"):
    at = BASE + timedelta(seconds=sec)
    loc = at.astimezone(AUTH_ZONE)
    head = f"{MONTHS[loc.month-1]} {loc.day:2} {loc:%H:%M:%S} lab "
    messages = {
        "failure": f"sshd[80]: Failed password for {user} from {ip} port 24000 ssh2",
        "invalid": f"sshd[81]: Failed password for invalid user {user} from {ip} port 24000 ssh2",
        "success": f"sshd[82]: Accepted password for {user} from {ip} port 24000 ssh2",
        "key": f"sshd[83]: Accepted publickey for {user} from {ip} port 24000 ssh2",
        "sudo": f"sudo: {user} : TTY=pts/2 ; PWD=/ ; USER=root ; COMMAND=/bin/cat /etc/shadow",
        "routine": f"sudo: {user} : TTY=pts/2 ; PWD=/ ; USER=root ; COMMAND=/bin/systemctl restart nginx",
    }
    return Row(id_, head + messages[kind], at)


def undefined(row, fmt, impossible=False):
    if fmt == "web":
        head, _, tail = row.raw.partition("[")
        tail = tail.split("]", 1)[1]
        raw = head + ("[31/Feb/2028:12:34:56 +0000]" if impossible else "") + tail
    else:
        raw = ("Feb 31 12:34:56 " if impossible else "") + row.raw[16:]
    return replace(row, raw=raw, at=None, state="invalid_time" if impossible else "missing_time")


def blob(rows):
    return "".join(r.raw + "\n" for r in rows).encode("utf-8")


def iso(at):
    return at.isoformat(timespec="seconds").replace("+00:00", "Z") if at else None


def stamp_bounds(members, lookup):
    times = [lookup[i].at for i in members if lookup[i].at is not None]
    return [iso(min(times)), iso(max(times))] if times else [None, None]


RUNS = {}
BASE_FILES = {}


def case(name, files, findings=(), joins=(), *, clocks=None, rules=None, disposition="complete",
         errors=(), args=None, invalid=False, checks=(), input_formats=None):
    if input_formats is None:
        auth_paths = [path for path in files if path.startswith("auth")]
    else:
        auth_paths = [path for path in files if input_formats[path] == "auth"]
    clocks = {path: (clocks or {}).get(path, NEW_CLOCK) for path in auth_paths}
    info = {}
    lookup = {}
    for path, rows in files.items():
        ids_here = ids(rows)
        if len(set(ids_here)) != len(rows) or set(lookup).intersection(ids_here):
            raise ValueError(f"{name} has duplicated occurrence IDs")
        lookup.update({r.id: r for r in rows})
        info[path] = {"ids_by_line": ids_here, "sha256": hashlib.sha256(blob(rows)).hexdigest()}
    diagnostics = [{"id": i, "category": r.state} for i, r in lookup.items() if r.state != "event" and not invalid]
    events = [r for r in lookup.values() if r.state != "malformed" and not invalid]
    locals_ = [dict(f, bounds_utc=stamp_bounds(f["members"], lookup)) for f in findings]
    relationships = []
    for j in joins:
        windows = [{"members": window, "bounds_utc": stamp_bounds(window, lookup)} for window in j["windows"]]
        relationships.append(dict(j, windows=windows))
    cited = {i for f in locals_ for i in f["members"]}
    cited.update(i for j in joins for w in j["windows"] for i in w)
    result = {
        "disposition": disposition, "exit": "zero" if disposition == "complete" else "nonzero",
        "scanned_lines": 0 if invalid else len(lookup), "events": len(events),
        "unresolved": sum(r.at is None for r in events), "local": locals_, "cross": relationships,
        "uncited": sorted(set(lookup) - cited) if not invalid else [], "row_diagnostics": diagnostics,
        "run_diagnostics": list(errors),
        "event_utc": {r.id: iso(r.at) for r in events},
    }
    data = {"case": name, "inputs": list(files) if args is None else args, "files": info,
            "auth_clocks": clocks, "rule_overrides": rules or {}, "expected": result}
    if input_formats is not None:
        data["input_formats"] = input_formats
    if checks:
        data["inspection"] = list(checks)
    if name in RUNS:
        raise ValueError(f"duplicate case {name}")
    RUNS[name] = (files, data)


def wfile(rows):
    return {"web.log": rows}


def afile(rows):
    return {"auth.log": rows}


def sample_rows():
    wtimes = [*range(1, 18), 18, 18, 18, 18, 18, 19, 19, 20, None, 22, 23, 23, 23, 24, 24, 25]
    atimes = [3, 4, 5, 6, 7, 9, 10, 11, 15, 18, 20, 25]
    out = []
    for fname, prefix, times in (("webserver.log", "W", wtimes), ("auth.log", "A", atimes)):
        lines = (ROOT / "baseline" / fname).read_text(encoding="utf-8").splitlines()
        if len(lines) != len(times):
            raise ValueError("baseline size mismatch")
        rows = [Row(f"{prefix}{i}", raw, SAMPLE + timedelta(seconds=t) if t is not None else None,
                    "event" if t is not None else "malformed") for i, (raw, t) in enumerate(zip(lines, times), 1)]
        out.append(rows)
    return out


def sample_labels(w, a):
    login, probe = "10.0.0.50", "203.0.113.5"
    local_w = [local("W-LOGIN", w[2:7], source(login)), local("W-ADMIN", w[8:11], source(probe)),
               local("W-TRAVERSAL", w[11:12], source(probe)),
               local("W-SQL", w[13:14], source("10.0.0.88"), "sql-14"),
               local("W-SQL", w[15:16], source("10.0.0.88"), "sql-16"),
               local("W-PATHS", w[17:24], source("172.16.0.20")),
               local("W-API", w[27:32], {"source": "10.0.0.99", "route": "/api/users"})]
    local_a = [local("A-LOGIN", a[:5], acct(login, "admin")), local("A-USERS", a[5:8], source(probe)),
               local("A-SUDO", a[8:9], {"actor": "johndoe"})]
    joins = [pair("X-LOGIN", "W-LOGIN", "A-LOGIN", [w[2:7] + a[:5]]),
             pair("X-PROBE", "W-ADMIN", "A-USERS", [w[8:12] + a[5:8]])]
    return local_w, local_a, joins


def baseline_cases():
    w, a = sample_rows()
    lw, la, x = sample_labels(w, a)
    files = {"webserver.log": w, "auth.log": a}
    clock = {"auth.log": SAMPLE_CLOCK}
    checks = ["P1", "O1", "O2"]
    case("I1-P1-O1-O2-E5", files, lw+la, x, clocks=clock, checks=checks)
    case("I1-reverse-args", files, lw+la, x, clocks=clock, args=list(reversed(files)))
    case("I2", {"webserver.log": w}, lw)
    case("I3", afile(a), la, clocks=clock)
    case("I4", {"web-part-a.log": w[:5], "web-part-b.log": w[5:], "auth.log": a}, lw+la, x, clocks=clock)
    case("P2", {**wfile([w[i-1] for i in (1, 2, 8, 13, 15, 17, 18, 25, 27, 33)]),
                **afile(a[9:12])}, clocks=clock, checks=["O2"])
    paths = w[17:24]
    last = replace(paths[-1], raw=paths[-1].raw.replace("10:00:19", "10:00:20"),
                   at=SAMPLE+timedelta(seconds=20))
    case("D1-six", wfile(paths[:6]))
    case("D1-seven", wfile(paths), [lw[5]])
    case("D1-late", wfile(paths[:-1]+[last]))
    case("D2-eight", files, [f for f in lw+la if f["rule"] != "W-PATHS"], x,
         clocks=clock, rules={"W-PATHS": {"minimum": 8}})
    case("D2-restore", files, lw+la, x, clocks=clock, rules={"W-PATHS": {"minimum": 7}})
    case("D2-disable", files, [f for f in lw+la if f["rule"] != "W-SQL"], x,
         clocks=clock, rules={"W-SQL": {"enabled": False}})
    a_time = [replace(r, at=r.at+timedelta(minutes=10), raw=r.raw.replace("10:00:", "10:10:"))
              for r in a[:5]] + a[5:]
    case("D3-time", dict(files, **afile(a_time)), lw+la, x[1:], clocks=clock)
    a_src = [replace(r, raw=r.raw.replace("10.0.0.50", Z)) for r in a[:5]] + a[5:]
    case("D3-source", dict(files, **afile(a_src)), lw+[dict(la[0], key=acct(Z,"admin"))]+la[1:], x[1:], clocks=clock)
    for year, zone, hours in ((2025,"UTC",0), (2024,"+02:00",2)):
        shifted = replace(a[0], at=a[0].at.replace(year=year)-timedelta(hours=hours))
        case(f"T1-{year}", afile([shifted]), clocks={"auth.log": {"year":year, "zone":zone}}, checks=["T1"])
    for year, zone, hours in ((2025,"+02:00",2), (2024,"UTC",0)):
        shifted = [replace(r, at=r.at.replace(year=year)-timedelta(hours=hours)) for r in a]
        case(f"T2-{year}", dict(files, **afile(shifted)), lw+la, clocks={"auth.log":{"year":year, "zone":zone}})
    for which, settings in (("year",{"zone":"UTC"}),("zone",{"year":2025}),("both",{})):
        unresolved = [replace(r, at=None, state="missing_context") for r in a]
        case(f"T3-missing-{which}", afile(unresolved), la[2:], clocks={"auth.log":settings})
    for bad in (False, True):
        case("T4-"+("invalid" if bad else "missing"),
             {**wfile([undefined(w[13], "web", bad)]), **afile([undefined(a[8], "auth", bad)])},
             [lw[3], la[2]], clocks=clock)
    case("T5", dict(files, **afile([undefined(a[0], "auth")]+a[1:])), lw+la[1:], x[1:], clocks=clock)
    copies = {"auth-east.log":[replace(a[0], id="east", at=a[0].at.replace(year=2024)-timedelta(hours=2))],
              "auth-west.log":[replace(a[0], id="west")]}
    settings = {"auth-east.log":{"year":2024,"zone":"+02:00"},"auth-west.log":SAMPLE_CLOCK}
    for reverse in (False, True):
        case("T6-"+("reverse" if reverse else "forward"), copies, clocks=settings, args=list(copies)[::-1 if reverse else 1])
    raw = "Nov  2 01:30:00 " + a[8].raw[16:]
    for offset in (False,True):
        row = Row("fold", raw, datetime(2025,11,2,6,30,tzinfo=UTC) if offset else None,
                  "event" if offset else "ambiguous_time")
        settings = {"year":2025, "zone":"America/New_York"}
        if offset:
            settings["authoritative_offset_by_line"] = {"1":"-05:00"}
        case("T7-"+("offset" if offset else "ambiguous"), afile([row]), [local("A-SUDO",[row],{"actor":"johndoe"})],
             clocks={"auth.log":settings}, checks=["T7"])
    for resolved in (False,True):
        fs, cs = {}, {}
        for id_, raw_time, time in (("dec","Dec 31 23:59:59",datetime(2025,12,31,23,59,59,tzinfo=UTC)),
                                    ("jan","Jan  1 00:00:01",datetime(2026,1,1,0,0,1,tzinfo=UTC))):
            path = f"auth-{id_}.log"
            fs[path] = [Row(id_, raw_time+a[0].raw[15:], time if resolved else None, "event" if resolved else "missing_context")]
            cs[path] = {"zone":"UTC"}
            if resolved:
                cs[path]["year"] = time.year
        for reverse in (False,True):
            case(f"T8-{'known' if resolved else 'unknown'}-{'reverse' if reverse else 'forward'}", fs, clocks=cs,
                 args=list(fs)[::-1 if reverse else 1])
    mod_w = w[:11]+[undefined(w[11],"web")]+w[12:]
    probe = pair("X-PROBE","W-ADMIN","A-USERS",[w[8:11]+a[5:8]])
    case("T9", dict(files, **{"webserver.log":mod_w}), lw+la, [x[0],probe], clocks=clock)
    case("E1", {}, disposition="usage_error", errors=["at_least_one_input_required"])
    for bad, cause in (("missing.log","nonexistent"),("denied.log","unreadable"),("directory","is_directory")):
        case("E2-"+cause, {}, args=[bad], disposition="input_error", errors=[{"path":bad,"cause":cause}])
    case("E3", afile(a), la, args=["auth.log","denied.log"], clocks=clock, disposition="partial",
         errors=[{"path":"denied.log","cause":"unreadable"}])
    case("E4-empty", wfile([]))
    case("E4-rejected", wfile([Row("bad1","maintenance note",None,"malformed"),Row("bad2","?",None,"malformed")]),
         disposition="no_recognizable_input")
    for setting, value in (("zone","Nowhere/Unknown"),("year",0),("seconds",-1)):
        context = dict(SAMPLE_CLOCK)
        overrides = {}
        if setting == "seconds":
            overrides = {"A-LOGIN":{"seconds":value}}
        else:
            context[setting] = value
        case("E6-"+setting, afile(a), clocks={"auth.log":context}, rules=overrides, invalid=True,
             disposition="configuration_error", errors=[{"setting":setting, "value":value}])


BOUNDARY = [
    ("B1","W-LOGIN",4,5), ("B2","W-ADMIN",3,5), ("B3","W-PATHS",7,1),
    ("B4","W-API",5,1), ("B5","A-LOGIN",4,5), ("B6","A-USERS",3,5),
]


def triggers(rule, times, prefix, ip=P, user="alder", mutated=False):
    rows = []
    for i, t in enumerate(times, 1):
        id_ = f"{prefix}{i}"
        last = i == len(times)
        change = last and mutated
        if rule == "W-LOGIN":
            r = web(id_, t, ip, target="/account" if change else "/login")
        elif rule == "W-ADMIN":
            r = web(id_, t, ip, "GET", "/admin/reports", 200 if change else 403)
        elif rule == "W-PATHS":
            r = web(id_, t, ip, "GET", f"/catalog/p{1 if change else i}", 200)
        elif rule == "W-API":
            r = web(id_, t, ip, "POST", "/api/catalog", 429 if last and not mutated else 200)
        elif rule == "A-LOGIN":
            r = auth(id_, t, ip, "juniper" if change else user)
        elif rule == "A-USERS":
            r = auth(id_, t, ip, f"guest{1 if change else i}", "invalid")
        else:
            raise ValueError(rule)
        rows.append(r)
    return rows


def group_key(rule, ip=P, user="alder"):
    if rule == "A-LOGIN":
        return acct(ip,user)
    if rule == "W-API":
        return {"source":ip, "route":"/api/catalog"}
    return source(ip)


def boundaries():
    for family, rule, n, secs in BOUNDARY:
        variants = [
            ("below",[0]*(n-1),False,False), ("at",[0]*n,False,True), ("above",[0]*(n+1),False,True),
            ("inside",[0]*(n-1)+[secs-1],False,True), ("edge",[0]*(n-1)+[secs],False,True),
            ("outside",[0]*(n-1)+[secs+1],False,False), ("predicate",[0]*n,True,False),
        ]
        for variant, times, mutate, positive in variants:
            rows = triggers(rule,times,"r",mutated=mutate)
            files = wfile(rows) if family in ("B1","B2","B3","B4") else afile(rows)
            case(f"{family}-{variant}", files, [local(rule,rows,group_key(rule))] if positive else [])
    for join, wr, ar, n in (("X-LOGIN","W-LOGIN","A-LOGIN",4),("X-PROBE","W-ADMIN","A-USERS",3)):
        def check(name, wt, at, positive):
            w, a = triggers(wr, wt,"w"), triggers(ar, at,"a")
            case(f"B7-{join}-{name}", {**wfile(w),**afile(a)},
                 [local(wr,w,source(P)),local(ar,a,group_key(ar))], [pair(join,wr,ar,[w+a])] if positive else [])
        for elapsed in (4,5,6):
            check(f"t{elapsed}", [0]*n,[elapsed]*n, elapsed <= 5)
        for side in ("web","auth"):
            for label, count in (("below",n-1),("at",n),("above",n+1)):
                var = [5]*count + ([6] if label == "below" else [])
                wt, at = (var,[0]*n) if side == "web" else ([0]*n,var)
                check(f"{side}-{label}", wt,at, label != "below")
    traversal = [web("positive",0,P,"GET","/admin/../../../etc/passwd",400),
                 web("near",1,P,"GET","/docs/report.v2.txt",200)]
    sql = [web("positive",0,P,"GET","/search?q=UnIoN SeLeCt",200),
           web("near",1,P,"GET","/search?q=O'Brien",200)]
    sudo = [auth("positive",0,user="birch",kind="sudo"), auth("near",1,user="birch",kind="routine")]
    for rule, rows, key, fmt in (("W-TRAVERSAL",traversal,source(P),"web"), ("W-SQL",sql,source(P),"web"),
                                 ("A-SUDO",sudo,{"actor":"birch"},"auth")):
        for unresolved in (False,True):
            series = [undefined(r,fmt) for r in rows] if unresolved else rows
            case(f"B8-{rule}-{'unresolved' if unresolved else 'resolved'}", {f"{fmt}.log":series},
                 [local(rule,series[:1],key)])


def ordering():
    early = triggers("W-LOGIN", list(range(5)), "e")
    late = triggers("W-LOGIN", list(range(20,24)), "l")
    case("G1-groups", wfile(early+late), [local("W-LOGIN",early,source(P),"early"),local("W-LOGIN",late,source(P),"late")])
    four = triggers("W-LOGIN", [0]*4, "clone")
    case("G1-duplicates", wfile(four), [local("W-LOGIN",four,source(P))])
    for rule, fmt in (("W-LOGIN","web"),("A-LOGIN","auth")):
        fails = triggers(rule, [0,1,2,3], "fail")
        for label, sec in (("tie",3),("later",4),("outside",6),("unresolved",4)):
            ok = web("ok",sec,status=200) if fmt == "web" else auth("ok",sec,kind="success")
            if label == "unresolved":
                ok = undefined(ok, fmt)
            for reverse in (False,True):
                rows = fails+[ok]
                case(f"G2-{fmt}-{label}-{'reverse' if reverse else 'forward'}",
                     {f"{fmt}.log":rows[::-1] if reverse else rows},
                     [local(rule,rows if label == "later" else fails,group_key(rule))])
    l = triggers("W-LOGIN",[0]*4,"left")
    r = triggers("W-LOGIN",[6]*4,"right")
    ok = web("ok",5,status=200)
    case("G4-bridge", wfile(l+[ok]+r), [local("W-LOGIN",l+[ok],source(P),"left"),local("W-LOGIN",r,source(P),"right")])
    cmd = auth("one",0,user="maple",kind="sudo")
    twin = replace(cmd,id="two")
    case("G4-duplicate-content", afile([cmd,twin]), [local("A-SUDO",[v],{"actor":"maple"},v.id) for v in (cmd,twin)])


def transform(files, variant):
    if variant == "reverse":
        return {name: list(reversed(rows)) for name,rows in files.items()}
    if variant == "shuffle":
        return {name: rows[1::2][::-1] + rows[::2] for name,rows in files.items()}
    return files


def correlation_variants():
    for variant in ("base","reverse","shuffle","args","shift","rename","repartition"):
        shift = 172800 if variant == "shift" else 0
        p,q,r = ("198.51.100.194","203.0.113.201","192.0.2.19") if variant == "rename" else (P,Q,R)
        tables = []
        local_findings = []
        cross = []
        files = {"web-a.log":[], "auth-a.log":[], "web-b.log":[], "auth-b.log":[]}
        for i,(tag,ip,acct_name,wr,ar,xr,n) in enumerate((
                ("P",p,"alder","W-LOGIN","A-LOGIN","X-LOGIN",4),
                ("Q",q,"juniper","W-LOGIN","A-LOGIN","X-LOGIN",4),
                ("R",r,"unused","W-ADMIN","A-USERS","X-PROBE",3))):
            times = [shift+s for s in range(n)]
            w = triggers(wr,times,tag+"w",ip)
            a = triggers(ar,times,tag+"a",ip,acct_name)
            for k,(webrow,authrow) in enumerate(zip(w,a)):
                side = (i+k) % 2
                if variant == "repartition":
                    side = int(k < 2)
                files[("web-a.log","web-b.log")[side]].append(webrow)
                files[("auth-b.log","auth-a.log")[side]].append(authrow)
            local_findings.extend([local(wr,w,source(ip),tag+"w"),local(ar,a,group_key(ar,ip,acct_name),tag+"a")])
            cross.append(pair(xr,tag+"w",tag+"a",[w+a]))
            tables.append((tag,ip,acct_name,wr,ar,xr,w,a))
        for rows in files.values():
            rows.sort(key=lambda row: (row.at,row.id))
        case(f"C1-{variant}", transform(files,variant), local_findings, cross,
             args=list(reversed(files)) if variant=="args" else list(files))
        if variant == "base":
            BASE_FILES.update(files)
            c2([tables[0],tables[2]])
        if variant == "repartition":
            continue
        w = triggers("W-LOGIN",[shift+s for s in range(21)],"w",p)
        a = triggers("A-LOGIN",[shift+s for s in (8,8,13,13)],"a",p)
        both = {**wfile(w),**afile(a)}
        loc = [local("W-LOGIN",w,source(p)),local("A-LOGIN",a,acct(p,"alder"))]
        case(f"C3-{variant}", transform(both,variant), loc, [pair("X-LOGIN","W-LOGIN","A-LOGIN",[w[8:14]+a])],
             args=list(reversed(both)) if variant=="args" else list(both))
        if variant == "base":
            late = triggers("A-LOGIN",[26,26,31,31],"a",p)
            case("C3-outside", {**wfile(w),**afile(late)}, loc)
        w = triggers("W-LOGIN",[shift+s for s in range(7)],"w",p)
        a = triggers("A-LOGIN",[shift+s for s in range(7)],"a",p)
        both = {**wfile(w),**afile(a)}
        loc = [local("W-LOGIN",w,source(p)),local("A-LOGIN",a,acct(p,"alder"))]
        case(f"C4-{variant}",transform(both,variant),loc,
             [pair("X-LOGIN","W-LOGIN","A-LOGIN",[w[:6]+a[:6],w[1:]+a[1:]])],
             args=list(reversed(both)) if variant=="args" else list(both))


def c2(tables):
    for tag,ip,user,wr,ar,xr,w,a in tables:
        wl = local(wr,w,source(ip),"web")
        al = local(ar,a,group_key(ar,ip,user),"auth")
        for label in ("other-source","other-type","no-auth","no-web","late","unknown"):
            data_w, data_a = w,a
            auth_finding = al
            if label == "other-source":
                data_a = [replace(rr, raw=rr.raw.replace(ip,Z)) for rr in a]
                auth_finding = local(ar,data_a,group_key(ar,Z,user),"auth")
            if label == "other-type":
                other = "A-USERS" if ar=="A-LOGIN" else "A-LOGIN"
                data_a = triggers(other, list(range(3 if other=="A-USERS" else 4)),tag+"other",ip)
                auth_finding = local(other,data_a,group_key(other,ip),"auth")
            if label == "no-auth":
                data_a = []
            if label == "no-web":
                data_w = []
            if label == "late":
                data_a = triggers(ar,[10+s for s in range(len(a))],tag+"a",ip,user)
            if label == "unknown":
                data_a = [undefined(rr,"auth") for rr in a]
            files = {}
            if data_w:
                files.update(wfile(data_w))
            if data_a:
                files.update(afile(data_a))
            loc = ([wl] if data_w else [])+([auth_finding] if data_a and label!="unknown" else [])
            case(f"C2-{xr}-{label}",files,loc)
        if tag=="P":
            b = triggers(ar, list(range(4)),"second",ip,"hazel")
            case("C2-two-accounts", {**wfile(w),**afile(a+b)}, [wl,al,local(ar,b,acct(ip,"hazel"),"other")],
                 [pair(xr,"web","auth",[w+a]),pair(xr,"web","other",[w+b])])


def other_correlation():
    w = triggers("W-LOGIN",list(range(7)),"w")
    a = triggers("A-LOGIN",[6,10,11,11],"a")
    case("C5", {**wfile(w),**afile(a)}, [local("W-LOGIN",w,source(P)),local("A-LOGIN",a,acct(P,"alder"))])
    web_all, auth_all, loc, joins = [], [], [], []
    for tag, offset in (("early",0),("late",30)):
        w = triggers("W-ADMIN",[s+offset for s in range(21)],tag+"w",S)
        a = triggers("A-USERS",[s+offset for s in (6,8,11)],tag+"a",S)
        t = web(tag+"t",12+offset,S,"GET","/admin/../../../etc/passwd",400)
        loc += [local("W-ADMIN",w,source(S),tag+"w"),local("A-USERS",a,source(S),tag+"a"),
                local("W-TRAVERSAL",[t],source(S),tag+"t")]
        joins.append(pair("X-PROBE",tag+"w",tag+"a",[w[6:12]+a]))
        web_all += w[:13]+[t]+w[13:]
        auth_all += a
    case("C6", {**wfile(web_all),**afile(auth_all)},loc,joins)


def mixed():
    w = triggers("W-LOGIN", [0,1,2,3], "webfail", Q)
    a = triggers("A-LOGIN", [0,1,2,3], "sshfail", Q, "rowan")
    ok = web("http-ok",4,Q,status=200)
    accepted = auth("ssh-ok",5,Q,"rowan","success")
    routine = [web("read",1,Q,"GET","/login",200),web("other-source",3,R),
               web("quote",4,Q,"GET","/search?q=O'Brien",200), web("wrong-path",3,Q,target="/contact")]
    auth_controls = [auth("other-user",2,Q,"elm"),auth("routine-sudo",4,user="elm",kind="routine"),
                     auth("key",6,R,"larch","key")]
    sql = web("clause",9,S,"GET","/search?q=dRoP tAbLe",200)
    sudo = auth("sensitive",12,user="larch",kind="sudo")
    webrows = sorted(w+[ok,sql]+routine,key=lambda v:v.at)
    authrows = sorted(a+[accepted,sudo]+auth_controls,key=lambda v:v.at)
    case("MIX-leap-midnight",{**wfile(webrows),**afile(authrows)},
         [local("W-LOGIN",w+[ok],source(Q)),local("A-LOGIN",a+[accepted],acct(Q,"rowan")),
          local("W-SQL",[sql],source(S)),local("A-SUDO",[sudo],{"actor":"larch"})],
         [pair("X-LOGIN","W-LOGIN","A-LOGIN",[w+[ok]+a+[accepted]])])


def sample_amendments():
    w, a = sample_rows()
    web_findings, auth_findings, joins = sample_labels(w, a)
    case("I1-neutral-filenames", {"part-01.log": w, "part-02.log": a},
         web_findings + auth_findings, joins, clocks={"part-02.log": SAMPLE_CLOCK},
         input_formats={"part-01.log": "web", "part-02.log": "auth"})
    eligible_auth = [f for f in auth_findings if f["rule"] != "A-LOGIN"]
    eligible_joins = [j for j in joins if j["rule"] != "X-LOGIN"]
    case("D2-disable-A-LOGIN", {"webserver.log": w, "auth.log": a},
         web_findings + eligible_auth, eligible_joins, clocks={"auth.log": SAMPLE_CLOCK},
         rules={"A-LOGIN": {"enabled": False}})


def build():
    baseline_cases()
    boundaries()
    ordering()
    correlation_variants()
    other_correlation()
    mixed()
    sample_amendments()


def encoded(value, pretty=False):
    kwargs = {"indent":2} if pretty else {"separators":(",",":")}
    return (json.dumps(value, ensure_ascii=True, **kwargs)+"\n").encode("utf-8")


def frozen():
    return {"oracle.jsonl": b"".join(encoded(case_data) for _,case_data in RUNS.values()),
            "rules.json": encoded(RULES,True),
            **{"composite/"+name:blob(rows) for name,rows in BASE_FILES.items()}}


def verify():
    for path, want in frozen().items():
        if (ROOT / path).read_bytes() != want:
            raise SystemExit("frozen file differs: "+path)
    sample_files, _ = RUNS["I1-P1-O1-O2-E5"]
    for name,rows in sample_files.items():
        if (ROOT / "baseline" / name).read_bytes() != blob(rows):
            raise SystemExit("sample differs: "+name)
    for name, (_, data) in RUNS.items():
        exp = data["expected"]
        row_ids = [i for f in data["files"].values() for i in f["ids_by_line"]]
        known = set(row_ids)
        loc = {f["id"]: f for f in exp["local"]}
        assert len(loc) == len(exp["local"]), name
        cited = set()
        for finding in loc.values():
            members = finding["members"]
            assert members and len(set(members)) == len(members) and set(members) <= known, name
            cited.update(members)
        for link in exp["cross"]:
            a,b = (loc[i] for i in link["local_pair"])
            assert [a["rule"],b["rule"]] == RULES[link["rule"]]["requires"], name
            assert a["key"]["source"] == b["key"]["source"], name
            for win in link["windows"]:
                members = set(win["members"])
                assert members <= known and len(members)==len(win["members"]), name
                assert members.intersection(a["members"]) and members.intersection(b["members"]), name
                assert all(exp["event_utc"][i] for i in members), name
                cited.update(members)
        if exp["disposition"] != "configuration_error":
            assert set(exp["uncited"]) == known - cited, name
            assert len(exp["event_utc"]) == exp["events"], name
    print(f"Verified {len(RUNS)} functional oracle entries, baseline bytes and four composite files.")


def stage(name, out):
    if name not in RUNS:
        raise SystemExit("unknown case: "+name)
    if out.exists() and (not out.is_dir() or any(out.iterdir())):
        raise SystemExit("choose a new or empty output directory")
    out.mkdir(parents=True,exist_ok=True)
    files, data = RUNS[name]
    for path, rows in files.items():
        (out / path).write_bytes(blob(rows))
    if "directory" in data["inputs"]:
        (out / "directory").mkdir()
    if "denied.log" in data["inputs"]:
        (out / "denied.log").write_bytes(b"fixture for read-denied setup\n")
        print("Apply the documented denied-read precondition before running this case.")
    (out / "expected.json").write_bytes(encoded(data,True))
    (out / "rules.json").write_bytes(encoded(RULES,True))
    print(f"Materialized {name}.")


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    mode = cli.add_mutually_exclusive_group(required=True)
    mode.add_argument("--list",action="store_true")
    mode.add_argument("--case")
    mode.add_argument("--verify",action="store_true")
    mode.add_argument("--freeze",action="store_true",help="maintainer: regenerate checked-in oracle and composite")
    cli.add_argument("--out",type=Path)
    args = cli.parse_args()
    build()
    if args.list:
        print("\n".join(RUNS))
    elif args.case:
        if args.out is None:
            cli.error("--case requires --out")
        stage(args.case,args.out)
    elif args.verify:
        verify()
    else:
        for name,value in frozen().items():
            (ROOT / name).write_bytes(value)
        verify()


if __name__ == "__main__":
    main()
