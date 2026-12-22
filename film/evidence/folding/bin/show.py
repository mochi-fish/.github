import json,sys
for k,v in json.load(sys.stdin).items():
    p=v.pop('每次压缩之后'); print('##',k,json.dumps(v,ensure_ascii=False)); print('   ',[(x['轮'],x['谁写'],f"{x['还剩原话']}/{x['已说过']}") for x in p])
