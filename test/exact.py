import subprocess,json,mpmath as m
import os; ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
m.mp.dps=60
F={'cbrt':m.cbrt,'log10':m.log10,'lgamma':lambda x:m.log(abs(m.gamma(x))),'tgamma':m.gamma,'atanh':m.atanh,'expm1':m.expm1,'cos':m.cos,'log1p':m.log1p}
S={'atanh':'[range(-99;100)|.*0.01003]','expm1':'[range(-300;300)|.*0.9871]','lgamma':'[range(1;400)|.*0.4317]','tgamma':'[range(1;400)|.*0.4317]'}
run=lambda c,f:json.loads(subprocess.run(c+['-nc',f],capture_output=True,text=True).stdout)
for n,g in F.items():
    s=S.get(n,'[range(0;400)|(.*.*1.2345678+0.1)]')
    xs=run([ROOT+'/tools/jq'],s); a=run([ROOT+'/tools/jq'],f'{s}|map({n})'); b=run([ROOT+'/limq','--'],f'{s}|map({n})')
    e=[float(g(m.mpf(x))) if x else 0 for x in xs]
    print(n,len(xs),'jq off',sum(p!=q for p,q in zip(a,e)),'ours off',sum(p!=q for p,q in zip(b,e)))
