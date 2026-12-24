import bench,hashlib,sys,subprocess,json,re
def h(t):return open("/dev/shm/out."+t,"rb").read()
for c,(ts,a,f) in bench.C.items():
    ref="yq" if c.startswith("yaml") else "jq"
    bench.run("limen",a,f); bench.run(ref,a,f)
    x,y=h("limen"),h(ref)
    if x==y: print(c,"identical",len(x)); continue
    # first difference
    i=next((i for i in range(min(len(x),len(y))) if x[i]!=y[i]),min(len(x),len(y)))
    print(c,"DIFF",len(x),len(y),"at",i,"\n  ours",x[max(0,i-60):i+60],"\n  ref ",y[max(0,i-60):i+60])
