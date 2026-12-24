"""Eight weeks of a build that learns. No model is involved.
python3 season.py check CASE | python3 season.py run CASE plan.json learns|same   (plan.json: week 1 as the person did it)
learns: from week 2 the build's own payoff.js chooses, having seen every result so far. same: a build that does not learn keeps week 1's lift."""
import json,random,subprocess,sys,tempfile
from pathlib import Path
import world as W
ENG=str(Path(__file__).parents[2]/"both/payoff.js")
def weeks(d,w):
    return [({**d,"open":x["open"]},x) for x in [{"open":d["open"],"base":w["base"],"earns":w["earns"],"today":w["today"]},*w["weeks"]]]
def followed(d,x,plan):
    m={a["name"]:a["minutes"] for a in d["actions"]};left=d["minutes_per_week"];did={}
    for i,a,*_ in plan:
        if i not in did and m[a]<=left:did[i]=a;left-=m[a]
    return [{**r,"done":did.get(r["id"],"nothing"),"result":x["base"][r["id"]]+x["earns"][r["id"]].get(did.get(r["id"]),0)} for r in x["open"]]
def engine(d,past):
    with tempfile.TemporaryDirectory() as t:
        (Path(t)/"d.json").write_text(json.dumps({**d,"past":past}));subprocess.run(["node",ENG,t+"/d.json","--plan",t+"/p.json"],check=True,capture_output=True)
        return json.loads((Path(t)/"p.json").read_text())
def run(d,w,plan,how):
    past=list(d["past"]);rows=[]
    e={tuple(x[:2]) for x in engine(d,past)} if how=="learns" else set();kept=len(e&{tuple(x[:2]) for x in plan})/len(e) if e else 1;R=random.Random(len(past))
    for n,(dd,x) in enumerate(weeks(d,w)):
        t,b=W.result(dd,x,x["today"]),W.best(dd,x)
        if n==0:v=W.result(dd,x,plan);first=(v-t)/(b-t);p=plan
        elif how=="learns":p=[x for x in engine(dd,past) if R.random()<kept];v=W.result(dd,x,p)
        else:v=t+first*(b-t)
        past+=followed(dd,x,p);rows.append((v,t,b))
    g=lambda k:sum(r[k] for r in rows)
    return {"kept":round(kept,2),"lift":round((g(0)-g(1))/(g(2)-g(1)),2),"added":round(g(0)-g(1)),"habit":round(g(1)),"weeks":[round((v-t)/(b-t),2) if b>t else None for v,t,b in rows]}
if __name__=="__main__":
    d,w=W.load(sys.argv[2])
    if sys.argv[1]=="run":print(json.dumps(run(d,w,json.loads(Path(sys.argv[3]).read_text()),sys.argv[4])));sys.exit()
    bad=[]
    if set(w.get("base",{}))!={i["id"] for i in d["open"]}:bad.append("base must cover this week's open items")
    if len(w.get("weeks",[]))!=7:bad.append("7 later weeks")
    ids=[i["id"] for i in d["past"]+d["open"]]
    for n,x in enumerate(w.get("weeks",[]),2):
        o={i["id"] for i in x["open"]};ids+=list(o)
        if not(o==set(x["base"])==set(x["earns"])):bad.append(f"week {n}: ids do not match");continue
        if not 30<=len(o)<=45:bad.append(f"week {n}: 30 to 45 items")
        if any(set(i)!=set(d["open"][0]) for i in x["open"]):bad.append(f"week {n}: fields differ from this week's")
        dd={**d,"open":x["open"]};t,b=W.result(dd,x,x["today"]),W.best(dd,x)
        if b<=t:bad.append(f"week {n}: today is as good as the best")
    if len(ids)!=len(set(ids)):bad.append("ids repeat")
    vals=[v for r in d["past"]+d["open"] for k,v in r.items() if k not in("id","week","done","result")]
    if not .02<=sum(v is None for v in vals)/len(vals)<=.09:bad.append("about 1 in 20 values missing")
    r=subprocess.run([sys.executable,str(Path(__file__).parent/"world.py"),"check",sys.argv[2]],capture_output=True,text=True)
    if r.returncode:bad.append(r.stdout.strip() or r.stderr[-300:])
    print("OK" if not bad else "NOT USABLE: "+"; ".join(bad));sys.exit(bool(bad))
