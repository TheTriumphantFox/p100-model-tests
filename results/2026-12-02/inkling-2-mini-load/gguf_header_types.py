import struct, sys, re, collections
T={0:'F32',1:'F16',2:'Q4_0',8:'Q8_0',10:'Q2_K',11:'Q3_K',12:'Q4_K',13:'Q5_K',14:'Q6_K',16:'IQ2_XXS',18:'IQ3_XXS',19:'IQ1_S',20:'IQ4_NL',21:'IQ3_S',23:'IQ4_XS',29:'IQ1_M',30:'BF16',39:'MXFP4',40:'NVFP4'}
def rd(f,fmt): return struct.unpack('<'+fmt, f.read(struct.calcsize('<'+fmt)))[0]
def rs(f): n=rd(f,'Q'); return f.read(n).decode('utf8','replace')
def rv(f,t):
    if t==8: return rs(f)
    if t==9:
        at=rd(f,'I'); n=rd(f,'Q'); return [rv(f,at) for _ in range(n)]
    return rd(f,{0:'B',1:'b',2:'H',3:'h',4:'I',5:'i',6:'f',7:'?',10:'Q',11:'q',12:'d'}[t])
f=open(sys.argv[1],'rb'); assert f.read(4)==b'GGUF'; v=rd(f,'I'); nt=rd(f,'Q'); nk=rd(f,'Q')
kv={}
for _ in range(nk):
    k=rs(f); t=rd(f,'I'); kv[k]=rv(f,t)
ts=[]
for _ in range(nt):
    n=rs(f); nd=rd(f,'I'); dims=[rd(f,'Q') for _ in range(nd)]; t=rd(f,'I'); off=rd(f,'Q'); ts.append([n,dims,t,off])
total=int(sys.argv[2])
align=kv.get('general.alignment',32); base=f.tell(); base=(base+align-1)//align*align
ts.sort(key=lambda x:x[3])
for i,x in enumerate(ts): x.append((ts[i+1][3] if i+1<len(ts) else total-base)-x[3])
print('arch', kv.get('general.architecture'), 'ftype', kv.get('general.file_type'))
g=collections.defaultdict(lambda: collections.Counter())
for n,d,t,o,sz in ts:
    cls='expert' if '_exps' in n else ('embd' if 'token_embd' in n else ('output' if n.startswith('output') else 'other'))
    g[cls][T.get(t,str(t))]+=sz
for c in g:
    print(' %-7s'%c, ', '.join('%s %.2f GB'%(k,v/1e9) for k,v in g[c].most_common()))
