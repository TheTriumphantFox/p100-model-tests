import sys,struct,urllib.request,collections
url=sys.argv[1]
req=urllib.request.Request(url,headers={"Range":"bytes=0-50000000"})
b=urllib.request.urlopen(req).read()
o=0
def rd(f,n):
    global o; v=struct.unpack_from(f,b,o); o+=n; return v[0]
def s():
    global o; n=rd("<Q",8); v=b[o:o+n].decode("utf8","replace"); o+=n; return v
TS={0:1,1:1,2:2,3:2,4:4,5:4,6:4,7:1,10:8,11:8,12:8}
def val(t):
    global o
    if t==8: return s()
    if t==9:
        at=rd("<I",4); n=rd("<Q",8)
        if at==8: [s() for _ in range(n)]
        else: o+=TS[at]*n
        return f"[{n}]"
    f={0:"<B",1:"<b",2:"<H",3:"<h",4:"<I",5:"<i",6:"<f",7:"<?",10:"<Q",11:"<q",12:"<d"}[t]
    return rd(f,TS[t])
assert b[:4]==b"GGUF"; o=4; rd("<I",4); nt=rd("<Q",8); nk=rd("<Q",8)
kv={}
for _ in range(nk):
    k=s(); t=rd("<I",4); kv[k]=val(t)
arch=kv.get("general.architecture"); print("arch",arch,"| name",kv.get("general.name"))
for k in kv:
    if any(x in k for x in ("expert_count","expert_used","block_count","context_length")): print(" ",k,kv[k])
TN={0:"F32",1:"F16",2:"Q4_0",3:"Q4_1",6:"Q5_0",7:"Q5_1",8:"Q8_0",10:"Q2_K",11:"Q3_K",12:"Q4_K",13:"Q5_K",14:"Q6_K",16:"IQ2_XXS",17:"IQ2_XS",18:"IQ3_XXS",19:"IQ1_S",20:"IQ4_NL",21:"IQ3_S",22:"IQ2_S",23:"IQ4_XS",29:"IQ1_M",30:"BF16",39:"MXFP4"}
c=collections.Counter(); ex=collections.defaultdict(set)
for _ in range(nt):
    n=s(); nd=rd("<I",4); o+=8*nd; t=rd("<I",4); rd("<Q",8)
    nm=TN.get(t,f"type{t}"); c[nm]+=1
    tag=n.split(".",2)[-1] if n.startswith("blk.") else n
    ex[nm].add(tag.split(".")[0])
for k,v in c.most_common(): print(f"  {k:9s} {v:4d}  e.g. {sorted(ex[k])[:6]}")
