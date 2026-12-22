import json,sys
f=sys.argv[1]
def t(c): return c if isinstance(c,str) else "\n".join(p.get("text","") if isinstance(p,dict) else str(p) for p in (c or []))
for l in open(f):
    r=json.loads(l); b=r["body"]; ms=b["messages"]
    print(r["seq"],r["rule"],r["usage"]["prompt_tokens"],len(ms),len(b.get("tools",[])),"ERR" if r["reply"].get("error") else "")
