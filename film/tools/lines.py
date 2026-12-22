#!/usr/bin/env python3
"""台词时刻表：../venv/bin/python tools/lines.py [b03 …]   时间都是镜头内秒；末列是每个字的开口时刻"""
import json,sys
v=json.load(open('data/vo.json'))['lines']; c=json.load(open('data/cut.json')); want=sys.argv[1:]
for k,q in c.items():
    if want and k not in want: continue
    print(f"## {k}  全片 {q['start']:.2f}–{q['end']:.2f}  长 {q['end']-q['start']:.2f}")
    for i,l in v.items():
        if i.startswith(k): print(f"  {i}  {l['start']-q['start']:.2f}–{l['end']-q['start']:.2f}  {l['text']}   "+' '.join(f"{w['c']}{w['start']-q['start']:.2f}" for w in l['words']))
