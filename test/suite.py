# jq's own tests: suite.py TOOL FILE... ; prints the ones that fail
import sys,subprocess,json,os
from concurrent.futures import ThreadPoolExecutor
tool=sys.argv[1]
def cases(p):
    L=open(p,encoding='utf-8',errors='surrogateescape').read().split('\n'); i=0
    while i<len(L):
        s=L[i]
        if not s.strip() or s.startswith('#'): i+=1; continue
        if s.startswith('%%FAIL'):
            yield ('fail',L[i+1],None,None,i+2); i+=2
            while i<len(L) and L[i].strip(): i+=1
            continue
        prog,inp=s,L[i+1]; n=i+1; i+=2; out=[]
        while i<len(L) and L[i].strip() and not L[i].startswith('#'): out.append(L[i]); i+=1
        yield ('ok',prog,inp,out,n)
def norm(x):
    if isinstance(x,dict): return sorted((k,norm(v)) for k,v in x.items())
    if isinstance(x,list): return [norm(v) for v in x]
    if isinstance(x,(int,float)) and not isinstance(x,bool): return float(x)
    return x
def go(c):
    k,prog,inp,out,n=c
    a=[tool,'--grant','fs=.:ro','--grant','env=*','--','-L','modules'] if os.path.basename(tool)=='limq' else [tool,'-L','modules']
    try: r=subprocess.run(a+['-c',' '+prog if prog[0]=='-' else prog],input=(inp or 'null').encode('utf-8','surrogateescape'),capture_output=True,timeout=10)
    except subprocess.TimeoutExpired: return c,False,'TIMEOUT'
    if k=='fail': return c,r.returncode==3,r.stdout.decode('utf-8','replace')[:200]
    got=r.stdout.decode('utf-8','surrogateescape').rstrip('\n').split('\n') if r.stdout else []
    f=lambda s: json.loads(s.replace('nan','NaN') if s.strip() in('nan',) else s)
    try: same=repr([norm(f(x)) for x in got])==repr([norm(f(x)) for x in out])
    except Exception: same=got==out
    return c,same,(r.stdout+r.stderr).decode('utf-8','replace')[:250]
tot=bad=0
for p in sys.argv[2:]:
    with ThreadPoolExecutor(4) as ex: rs=list(ex.map(go,cases(p)))
    b=[r for r in rs if not r[1]]; tot+=len(rs); bad+=len(b)
    for c,_,t in b: print(f"{os.path.basename(p)}:{c[4]} [{c[0]}] {c[1][:170]}\n   in {str(c[2])[:80]} want {str(c[3])[:150]}\n   got {t.strip()[:230]}")
    print("==",os.path.basename(p),len(rs)-len(b),"of",len(rs))
