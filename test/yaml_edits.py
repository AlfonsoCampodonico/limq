# random commented YAML, random edits: the output must read back as the value
# asked for, and every comment not on something that was removed must stay
import random,subprocess,json,sys,os
r=random.Random(int(sys.argv[1]) if len(sys.argv)>1 else 1)
Y=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/limq'; os.makedirs('/dev/shm/yf'+sys.argv[1],exist_ok=True); os.chdir('/dev/shm/yf'+sys.argv[1])
def limq(a,f): 
    p=subprocess.run([Y,'--grant','fs=.','--',*a,f],capture_output=True,text=True); return p.returncode,p.stdout,p.stderr
c=[0]
def com():
    c[0]+=1; return f'# c{c[0]}'
def scalar():
    return r.choice(['1','x','"a # b"',"'it''s'",'null','true','2.5','a b','"q\\n"','http://x:80/a','"007"','~','x#y','""'])
def flow(d=0):
    k=r.random()
    if d>1 or k<.5: return r.choice(['1','x','"a, b"',"'c'",'null'])
    if k<.75: return '['+', '.join(flow(d+1) for _ in range(r.randint(0,3)))+']'
    return '{'+', '.join(f'k{i}: {flow(d+1)}' for i in range(r.randint(0,3)))+'}'
def node(ind,d,out,paths,path):
    islist=r.random()<.35
    n=r.randint(1,4)
    for i in range(n):
        if r.random()<.25: out.append('')
        if r.random()<.3: out.append(' '*ind+com())
        p=path+[i if islist else f'k{i}']; paths.append(p)
        head=' '*ind+('-' if islist else f'k{i}:')
        note=lambda:'  '+com() if r.random()<.3 else ''
        k=r.random()
        if k<.3 and d<3:
            if islist and r.random()<.7:
                sub=[]; node(ind+2,d+1,sub,paths,p)
                while sub and (not sub[0].strip() or sub[0].strip()[0]=='#'): sub.pop(0)
                sub[0]=head+' '+sub[0][ind+2:]; out+=sub
            else:
                out.append(head+note()); node(ind+2,d+1,out,paths,p)
        elif k<.4: out.append(head+' |'); out+=[' '*(ind+2)+'# text',' '*(ind+2)+'line']
        elif k<.55: 
            f=flow(); out.append(head+' '+(f if f[0] in '[{' else '['+f+']')+note())
        else: out.append(head+' '+scalar()+note())
bad=same=anew=0; kept=lost=0
N=400
docs=[];
for t in range(N):
    out=['# top',''] if r.random()<.5 else []
    paths=[]; node(0,0,out,paths,[])
    if r.random()<.3: out.append('# end')
    s='\n'.join(out)+'\n'; open('f.yaml','w').write(s)
    p=json.dumps(r.choice(paths)); v=r.choice(['9','"new"','"a: b"','[1,"x"]','{"z":{"y":[1]}}','null','"l1\\nl2"','[]'])
    e=r.choice([f'setpath({p};{v})',f'setpath({p};{v})',f'delpaths([{p}])','.',f'if type=="array" then .+[{v}] else .+{{new:{v}}} end','if type=="array" then map(select(type!="string")) else with_entries(select(.value|type!="string")) end'])
    a=limq(['-p','yaml','-o','json','-c',e],'f.yaml'); b=limq(['-p','yaml',e],'f.yaml'); open('g.yaml','w').write(b[1]); g=limq(['-p','yaml','-o','json','-c','.'],'g.yaml')
    if a[1]!=g[1] and not (b[1].strip()=='' ):
        bad+=1; print('WRONG',e,a,g); print(s); print(b[1]); break
    import re
    cs=lambda x:set(re.findall(r'# c\d+',x)); l=cs(s)-cs(b[1]); kept+=len(cs(b[1])); lost+=len(l)
    if len(cs(s))>2 and len(l)==len(cs(s)):
        anew+=1
        if anew<=2: print('ANEW',e,a[2]); print(s); print('->'); print(b[1][:600])
print('docs',N,'wrong',bad,'written anew',anew,'comments kept',kept,'gone',lost)
