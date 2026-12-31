import json,random
from collections import defaultdict
kf=json.load(open('match/key_findings.json'));kc=json.load(open('match/key_changes.json'))
ch=sorted(kc.values());fi=sorted(kf.values())
S=[{(kc[r['revision']],kf[r['note']]):r['score'] for r in json.load(open(f'scores/pooled_judge{p}.json'))} for p in(1,2)]
bk=lambda x:x[0]
def rate(s,lab,th,own=True,sub=None):
    h=0
    for c in ch:
        if any(s.get((c,f),0)>=th and (lab[f]==bk(c)) for f in fi if (sub is None or f in sub)): h+=1
    return h
real={f:bk(f) for f in fi}; random.seed(1)
J=list(S)+[{k:min(S[0].get(k,0),S[1].get(k,0)) for k in set(S[0])|set(S[1])}]
for n,s in zip(('judge1','judge2','both agree (min)'),J):
    for th in(2,1):
        own=rate(s,real,th)
        # other-book pairing: each change against one other book's findings, 21 sampled from each book
        o=[];w=[]
        for _ in range(3000):
            sub={b:set(random.sample([f for f in fi if bk(f)==b],21)) for b in 'ABC'}
            w.append(sum(any(s.get((c,f),0)>=th for f in sub[bk(c)]) for c in ch))
            o.append(sum(any(s.get((c,f),0)>=th for f in sub[random.choice([b for b in 'ABC' if b!=bk(c)])]) for c in ch))
        perm=[]
        for _ in range(5000):
            l=[real[f] for f in fi];random.shuffle(l);perm.append(rate(s,dict(zip(fi,l)),th))
        same=sum(v>=th for (c,f),v in s.items() if bk(c)==bk(f));diff=sum(v>=th for (c,f),v in s.items() if bk(c)!=bk(f))
        ps=sum(bk(c)==bk(f) for c in ch for f in fi);pd=len(ch)*len(fi)-ps
        print(n,'score>=',th,'| own',own,'/29 | equalized own %.1f other %.1f | label shuffle mean %.1f p=%.4f | pairs own %d/%d=%.3f other %d/%d=%.3f'%(sum(w)/3e3,sum(o)/3e3,sum(perm)/5e3,(1+sum(x>=own for x in perm))/5001,same,ps,same/ps,diff,pd,diff/pd))
        for b in 'ABC': print('   ',b,'own hits',[c for c in ch if bk(c)==b and any(s.get((c,f),0)>=th and bk(f)==b for f in fi)])
for s in S: print([(k,) for k,v in s.items() if v==2])
for c in ch: print(c,[ (f,s) for f in fi if (s:=(S[0].get((c,f),0),S[1].get((c,f),0)))!=(0,0)])
