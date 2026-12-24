import json, random, os, yaml
R=random.Random(7)
W="api web cache worker db queue auth gateway billing search metrics ingest".split()
def rs(n): return ''.join(R.choice("abcdefghijklmnopqrstuvwxyz0123456789") for _ in range(n))
def pod(i):
    app=R.choice(W); ns=R.choice(["default","prod","staging","kube-system","team-a","team-b"])
    name=f"{app}-{rs(9)}-{rs(5)}"
    cs=[]
    for k in range(R.choice([1,1,2,3])):
        cs.append({"name":[app,"sidecar","logs"][k],"image":f"registry.example.com/{app}:{R.randint(1,9)}.{R.randint(0,20)}.{R.randint(0,9)}",
          "imagePullPolicy":"IfNotPresent",
          "args":["--port=8080",f"--name={app}","--verbose"],
          "env":[{"name":f"VAR_{j}","value":rs(8)} for j in range(R.randint(0,5))],
          "ports":[{"containerPort":8080,"name":"http","protocol":"TCP"}],
          "resources":{"limits":{"cpu":f"{R.randint(1,8)*250}m","memory":f"{R.randint(1,16)*128}Mi"},"requests":{"cpu":"100m","memory":"64Mi"}},
          "volumeMounts":[{"mountPath":"/var/run/secrets/kubernetes.io/serviceaccount","name":"token","readOnly":True}]})
    return {"apiVersion":"v1","kind":"Pod","metadata":{"annotations":{"prometheus.io/scrape":"true","note":"line one\nline \"two\""} if R.random()<.3 else {"prometheus.io/scrape":"true"},
      "creationTimestamp":f"2026-{R.randint(1,12):02}-{R.randint(1,28):02}T{R.randint(0,23):02}:{R.randint(0,59):02}:{R.randint(0,59):02}Z",
      "labels":{"app":app,"pod-template-hash":rs(9),"tier":R.choice(["front","back"])},"name":name,"namespace":ns,"resourceVersion":str(R.randint(10**6,10**8)),"uid":f"{rs(8)}-{rs(4)}-{rs(4)}-{rs(4)}-{rs(12)}"},
      "spec":{"containers":cs,"nodeName":f"node-{R.randint(1,60)}","priority":0,"restartPolicy":"Always","terminationGracePeriodSeconds":30,"tolerations":[{"effect":"NoExecute","key":"node.kubernetes.io/not-ready","operator":"Exists","tolerationSeconds":300}]},
      "status":{"hostIP":f"10.0.{R.randint(0,255)}.{R.randint(1,254)}","phase":R.choices(["Running","Pending","Failed","Succeeded"],[90,4,3,3])[0],"podIP":f"10.4.{R.randint(0,255)}.{R.randint(1,254)}","qosClass":"Burstable",
        "containerStatuses":[{"name":c["name"],"ready":R.random()<.95,"restartCount":R.choice([0,0,0,0,1,2,7]),"started":True} for c in cs]}}
def dep(i):
    p=pod(i); s=p["spec"]; m=p["metadata"]; app=m["labels"]["app"]
    return {"apiVersion":"apps/v1","kind":"Deployment","metadata":{"name":f"{app}-{i}","namespace":m["namespace"],"labels":{"app":app}},"spec":{"replicas":R.randint(1,9),"selector":{"matchLabels":{"app":app}},"template":{"metadata":{"labels":m["labels"]},"spec":s}}}
def ev(i):
    return {"ts":1766000000+i+R.randint(0,999)/1000,"level":R.choice(["info","info","info","warn","error"]),"service":R.choice(W),"status":R.choice([200,200,200,201,304,404,500]),"ms":round(R.random()*400,3),"path":f"/v1/{R.choice(W)}/{R.randint(1,99999)}","user":{"id":R.randint(1,10**6),"name":rs(7)},"tags":[rs(4) for _ in range(R.randint(0,3))],"msg":"request done"+(" \u00e9t\u00e9 \"q\"" if R.random()<.1 else "")}
import os; d=os.path.dirname(os.path.abspath(__file__))+"/data/"; os.makedirs(d,exist_ok=True)
json.dump(pod(0),open(d+"pod.json","w"),indent=2)
pods={"apiVersion":"v1","items":[pod(i) for i in range(30000)],"kind":"List","metadata":{"resourceVersion":""}}
json.dump(pods,open(d+"pods.json","w"),indent=4)
json.dump(pods,open(d+"pods.min.json","w"),separators=(',',':'))
with open(d+"events.ndjson","w") as f:
    for i in range(400000): f.write(json.dumps(ev(i),separators=(',',':'),ensure_ascii=False)+"\n")
json.dump([R.random()*1000 for _ in range(1000000)],open(d+"nums.json","w"))
one=dep(1)
yaml.dump(one,open(d+"dep.yaml","w"),sort_keys=False,Dumper=yaml.CSafeDumper)
with open(d+"deps.yaml","w") as f:
    for i in range(5000):
        f.write("---\n"); yaml.dump(dep(i),f,sort_keys=False,Dumper=yaml.CSafeDumper)
yaml.dump({**pods,"items":pods["items"][:5000]},open(d+"pods.yaml","w"),sort_keys=False,Dumper=yaml.CSafeDumper)
