# usage: bench.py [-n runs] [case ...]; tools take turns
import os,sys,time,resource,subprocess
D="data/"; R=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); H=R+"/"; os.chdir(R+"/bench")
T={"jq":"tools/jq","jaq":"tools/jaq","gojq":"tools/gojq","yq":"tools/yq","limen":"limq"}
J=["limen","jq","jaq","gojq"]
def L(*a): return ["--grant","fs=.:ro","--",*a]
C={
 "startup":(J,["-r",".metadata.name"],"pod.json"),
 "identity-c":(J,["-c","."],"pods.min.json"),
 "pretty":(J,["."],"pods.min.json"),
 "names":(J,["-r",".items[].metadata.name"],"pods.json"),
 "select":(J,["-r",'.items[] | select(.status.phase != "Running") | .metadata.name'],"pods.json"),
 "restarts":(J,["-c","[.items[] | {n: .metadata.name, r: ([.status.containerStatuses[].restartCount] | add)}] | map(select(.r > 5)) | length"],"pods.json"),
 "group":(J,["-c",'.items | group_by(.metadata.namespace) | map({ns: .[0].metadata.namespace, n: length})'],"pods.json"),
 "edit":(J,["-c",'.items[].spec.containers[].imagePullPolicy = "Always"'],"pods.min.json"),
 "ndjson-field":(J,["-r",".path"],"events.ndjson"),
 "ndjson-select":(J,["-c",'select(.status >= 500 and .ms > 200) | {ts, path, u: .user.id}'],"events.ndjson"),
 "sum":(J,["add"],"nums.json"),
 "loop":(J,["-n","reduce range(3000000) as $i (0; . + $i)"],None),
 "fib":(J,["-n","def f: if . < 2 then . else (. - 1 | f) + (. - 2 | f) end; 25 | f"],None),
 "yaml-startup":(["limen","yq","jaq","gojq"],["-r",".metadata.name"],"dep.yaml"),
 "yaml-names":(["limen","yq","jaq","gojq"],[".metadata.name"],"deps.yaml"),
 "yaml-image":(["limen","yq","jaq","gojq"],[".spec.template.spec.containers[].image"],"deps.yaml"),
 "yaml-to-json":(["limen","yq","jaq","gojq"],["-o=json","-I=0","."],"deps.yaml"),
 "yaml-one-doc":(["limen","yq","jaq","gojq"],['.items[] | select(.status.phase != "Running") | .metadata.name'],"pods.yaml"),
}
def run(tool,args,f):
    a=[H+T[tool]]
    if tool=="limen":
        extra=os.environ.get("LIMQARGS","").split()
        if f and f.endswith("yaml"): args=["-p","yaml",*args]
        a+=["--grant","fs=.:ro","--",*extra,*args]
    elif f and f.endswith("yaml") and tool!="yq":
        a+=["--from","yaml"] if tool=="jaq" else ["--yaml-input"]
        a+=["-c" if x=="-o=json" else x for x in args if x!="-I=0"]
    else: a+=args
    if f: a.append(D+f)
    out=os.open("/dev/shm/out."+tool,os.O_WRONLY|os.O_CREAT|os.O_TRUNC)
    t=time.perf_counter(); p=subprocess.Popen(a,stdout=out,stderr=subprocess.DEVNULL,stdin=subprocess.DEVNULL)
    _,st,ru=os.wait4(p.pid,0); t=time.perf_counter()-t; os.close(out)
    return t*1e3,(ru.ru_utime+ru.ru_stime)*1e3,ru.ru_maxrss/1024,st
if __name__=="__main__":
    a=sys.argv[1:]; n=5
    if a[:1]==["-n"]: n=int(a[1]); a=a[2:]
    only=os.environ.get("TOOLS"); 
    for c in a or C:
        ts,args,f=C[c]
        if only: ts=[t for t in ts if t in only.split(",")]
        r={t:[] for t in ts}
        reps=n*6 if "startup" in c else n
        for i in range(reps):
            for t in ts:
                if sum(x[0] for x in r[t])>12000: continue
                r[t].append(run(t,args,f))
        print(f"{c:14}"+"  ".join(f"{t} {min(x[0] for x in r[t]):.1f}ms cpu {min(x[1] for x in r[t]):.0f} rss {min(x[2] for x in r[t]):.0f}M{'' if r[t][0][3]==0 else ' FAIL'}" for t in ts),flush=True)
