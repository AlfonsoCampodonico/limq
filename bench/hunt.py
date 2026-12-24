import bench,sys
E=[("walk",'walk(if type=="number" then .+1 else . end)|length',"pods.min.json"),
("strings",'[..|strings]|length',"pods.min.json"),
("paths",'[paths]|length',"pods.min.json"),
("split-join",'[.items[]|.metadata.name|split("-")|join("_")|ascii_upcase]|length',"pods.min.json"),
("sort",'.items|sort_by(.metadata.name)|.[0].metadata.name',"pods.min.json"),
("sort-num",'sort|.[0]',"nums.json"),
("map-num",'map(.*2+1)|add',"nums.json"),
("del",'del(.items[].metadata.labels)|length',"pods.min.json"),
("entries",'[.items[].metadata.labels|to_entries[]|"\\(.key)=\\(.value)"]|unique|length',"pods.min.json"),
("with-entries",'.items|map(.metadata.labels|with_entries(.value|=length))|length',"pods.min.json"),
("reduce-count",'reduce .items[] as $p ({};.[$p.metadata.namespace]+=1)',"pods.min.json"),
("tojson",'[.items[]|tojson|length]|add',"pods.min.json"),
("dates-str",'[.items[]|.metadata.creationTimestamp|.[0:10]]|unique|length',"pods.min.json"),
("build",'[range(300000)|{a:.,b:"x\\(.)",c:[.,.]}]|length',None),
("explode",'[range(100000)|tostring|explode|add]|add',None),
]
only=sys.argv[1:]
for n,q,f in E:
    if only and n not in only: continue
    r=[]; o=[]
    for t in ("limen","jq","jaq","gojq"):
        a=(["-n"] if not f else [])+["-c",q]
        x=bench.run(t,a,f); r.append(f"{t} {x[0]:.0f}ms/{x[2]:.0f}M{'' if x[3]==0 else ' FAIL'}")
        o.append(open("/dev/shm/out."+t,"rb").read())
    print(f"{n:13}","  ".join(r),"" if o[0]==o[1] else f"DIFF {o[0][:60]} {o[1][:60]}",flush=True)
