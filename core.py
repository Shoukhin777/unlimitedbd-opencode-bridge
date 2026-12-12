# Created and owned by Shoukhin.
import json,re,math
from pathlib import Path
def ident(x):
    if not isinstance(x,str) or not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.-]{0,63}",x):raise ValueError("invalid identifier")
    return x
def num(x,lo=0,hi=10**12):
    if type(x) is not int or not lo<=x<=hi:raise ValueError("invalid integer")
    return x
def text(x,limit=2000):
    if not isinstance(x,str) or not x.strip() or len(x)>limit or "\x00" in x:raise ValueError("invalid text")
    return x
def rows(x,limit=1000):
    if not isinstance(x,list) or len(x)>limit:raise ValueError("invalid list")
    return x
import collections
def run(d):
    sessions={};unknown=collections.Counter()
    for x in rows(d["events"],5000):
        k=ident(x["type"]);i=ident(x["sessionID"]);s=sessions.setdefault(i,{"counts":collections.Counter(),"texts":[],"has_error":False})
        s["counts"][k]+=1
        if k=="text":
            t=x.get("part",{}).get("text")
            if not isinstance(t,str) or len(t)>16000:raise ValueError("invalid text event")
            s["texts"].append(t)
        elif k=="error":s["has_error"]=True
        elif k not in ("step_start","step_finish","tool_use"):unknown[k]+=1
    if sum(len(t) for s in sessions.values() for t in s["texts"])>200000:raise ValueError("text budget")
    return {"sessions":[dict(s,id=i,counts=dict(s["counts"])) for i,s in sorted(sessions.items())],"unknown_events":dict(unknown)}
def read_events(path):
    with Path(path).open("rb") as f:b=f.read(2097153)
    if len(b)>2097152:raise ValueError("export limit")
    return run({"events":[json.loads(line) for line in b.decode("utf-8").splitlines() if line.strip()]})
