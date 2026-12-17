#!/usr/bin/env python3
"""Medians per start from results.jsonl. Reading speed = new prompt tokens / time to first token (turns with > 1,000 new tokens)."""
import json, os, statistics as st, sys
R=[json.loads(l) for l in open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'results.jsonl'))]
m=lambda x: f"{st.median(x):7.1f}" if x else "      -"
print(f"{'start':10} write1.0 write0  edits  needle60k-read  agent:write agent:read  agent wall s  fails")
for L in dict.fromkeys(r['label'] for r in R):
    q=[r for r in R if r['label']==L]; d=lambda k:[r['decode_tps'] for r in q if r['kind']==k and r.get('decode_tps')]
    new=lambda r:(r.get('prompt_tokens') or 0)-(r.get('cached_tokens') or 0)
    rd=lambda rs:[new(r)/r['ttft_s'] for r in rs if r.get('ttft_s') and new(r)>1000]
    a=[r for r in q if r['kind']=='agent']
    print(f"{L:10}{m(d('short'))} {m(d('greedy'))} {m(d('edit'))}    {m(rd([r for r in q if r['name']=='needle_60k']))}      {m(d('agent'))}    {m(rd(a))}     {sum(r.get('wall_s',0) for r in a):7.1f}  ", [r['name'] for r in q if r['ok'] is False])
