import subprocess,json,sys
import os; ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
fs=['[0.1,0.5,1,2,10,100.3,-1.7]|map(sin),map(cos),map(tan),map(exp),map(atan),map(cbrt),map(exp2),map(exp10),map(expm1),map(sinh),map(tanh),map(asinh)',
'[0.1,0.5,1,2,10,100.3]|map(log),map(log2),map(log10),map(log1p),map(lgamma),map(tgamma),map(gamma),map(lgamma_r),map(frexp),map(modf),map(logb),map(significand)',
'[-1,0,nan,infinite,-infinite]|map(log),map(exp),map(sin),map(sqrt),map(lgamma),map(tgamma),map(frexp),map(modf),map(logb),map(significand),map(cbrt),map(acosh),map(atanh),map(log1p)',
'[pow(0;0),pow(-8;1/3),pow(2;0.5),pow(2;-1),pow(0;-1),pow(-2;3),pow(10;308),pow(10;309),pow(infinite;0),pow(1;nan),pow(-1;infinite)]',
'[atan2(1;2),atan2(0;-1),atan2(-1;-1),fmod(5.5;2),fmod(-5;3),fmod(1;0),ldexp(1;10),ldexp(1;1.9),scalb(1;3),scalbln(3;2),fma(2;3;4),fmin(1;nan),fmax(nan;2)]',
'[1.5,2.5,-0.5,-1.5,0.49999999999999994]|map(round),map(rint),map(nearbyint),map(trunc),map(floor),map(ceil)',
'[1e22,1e15,1e300]|map(sin)']
fs+=['drem(5;3)','copysign(1;-0.0)','fdim(5;3)','nextafter(1;2)','nexttoward(0;1)','hypot(3;4)','remainder(7;2)','1|erf','1|erfc','"a"|sin','pow("a";1)','pow(1;"a")','ldexp("a";1)','fma(1;"a";2)','"a"|frexp','"a"|modf']
R={}
R['[range(0;400)|(.*.*1.2345678+0.1)]']='sin cos tan log log2 log10 log1p atan sqrt cbrt asinh'
R['[range(-300;300)|.*0.9871]']='exp exp2 exp10 expm1 sinh cosh tanh'
R['[range(-99;100)|.*0.01003]']='asin acos atanh'
R['[range(1;400)|.*0.4317]']='lgamma tgamma'
R['[range(-400;0)|.*0.0317]']='lgamma tgamma'
for k,v in R.items(): fs+=[f'{k}|map({n})' for n in v.split()]
fs+=['[range(0;600)|pow(.*0.77;.*0.13-7)]','[range(0;600)|pow(.*0.77;(.%9)-4)]','[range(0;300)|fmod(.*0.77;1.1)]','[range(0;300)|atan2(.-150;.*.-900)]']
def run(c,f):
    r=subprocess.run(c+['-nc',f],capture_output=True,text=True,timeout=60); return r.stdout+r.stderr
bad=0
for f in fs:
    a=run([ROOT+'/tools/jq'],f); b=run([ROOT+'/limq','--'],f)
    if a==b: continue
    bad+=1
    try:
        x=[json.loads(l) for l in a.splitlines()]; y=[json.loads(l) for l in b.splitlines()]
        x=[i for l in x for i in l]; y=[i for l in y for i in l]
        ds=[(p,q) for p,q in zip(x,y) if p!=q]
        n=lambda v: isinstance(v,(int,float))
        w=max((abs(p-q)/abs(p) if n(p) and n(q) and p else 9) for p,q in ds)
        print(f'{len(ds)}/{len(x)} worst {w:.2g} {ds[:3]} {f[:70]}')
    except Exception: print('TEXT',f[:70],'|',a[:130].strip(),'|',b[:130].strip())
print(bad,'of',len(fs),'differ')
