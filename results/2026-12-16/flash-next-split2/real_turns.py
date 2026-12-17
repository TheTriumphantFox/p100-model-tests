#!/usr/bin/env python3
"""Estimate, not a measurement: what our real pi turns on Flash-Next would take on each engine.
Wait for the first word = straight-line interpolation over the new-prompt sizes measured on 2026-12-16 (evening starts, text only);
writing = output tokens / median speed inside the coding steps. Turn sizes (new, cached, output tokens; no text) are in
real-turn-sizes.json, from ~/.pi/agent/sessions changed since 2026-12-03. Edits that copy a file are not modelled; they favour live."""
import json, os, statistics as st
H=os.path.dirname(os.path.abspath(__file__)); R=[json.loads(l) for l in open(f'{H}/results.jsonl')]; T=json.load(open(f'{H}/real-turn-sizes.json'))
def arm(a):
    q=[r for r in R if r['label'] in {'S':('S5-1900','S5-1943'),'L':('L-1919','L-1959')}[a] and r.get('ttft_s') and r['name']!='vision']
    d={}
    for r in q: d.setdefault((r['prompt_tokens'] or 0)-(r['cached_tokens'] or 0),[]).append(r['ttft_s'])
    return sorted((k,st.median(v)) for k,v in d.items()), st.median(r['decode_tps'] for r in q if r['kind']=='agent')
def wait(p,n):
    if n<=p[0][0]: return p[0][1]
    for (a,x),(b,y) in zip(p,p[1:]):
        if n<=b: return x+(y-x)*(n-a)/(b-a)
    return p[-1][1]*n/p[-1][0]
(LP,LD),(SP,SD)=arm('L'),arm('S')
print(f"{len(T)} turns; writing speed live {LD:.1f}, split {SD:.1f} tok/s")
for name,lo,hi in (('all',0,1e9),('under 300 new',0,300),('300 to 1,500',300,1500),('1,500 to 5,000',1500,5000),('over 5,000',5000,1e9)):
    q=[t for t in T if lo<=t[0]<hi]
    if not q: continue
    lr,sr=sum(wait(LP,t[0]) for t in q),sum(wait(SP,t[0]) for t in q); w=sum(t[2] for t in q)
    win=sum(wait(SP,t[0])+t[2]/SD<wait(LP,t[0])+t[2]/LD for t in q)
    print(f"{name:15} turns {len(q):3}  first-word wait live {lr/60:5.1f} min, split {sr/60:5.1f};  whole turn live {(lr+w/LD)/60:6.1f}, split {(sr+w/SD)/60:6.1f};  split faster on {win}")
