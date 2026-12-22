#!/usr/bin/env python3
"""analyze.py <corpus.json> <臂目录…> —— 数数。规则先写死，再跑：
 - 代笔请求：台子规则命中 writer（最后一条是「写摘要」的指令、或没有工具的旁路请求，标题不算）。
 - 她的请求：带工具、最后落在主人那句话上的。折叠后接着的那一发（after-tool）算「压缩花的」。
 - 被接口退回（超窗 400）的请求单独数，不算进前两项。
 - 字符数 = messages 里全部文字（含工具调用参数）+ tools 定义的 JSON。只数发出去的，不数回来的。
 - 留住几句 = 那次请求的消息里（系统提示除外）一字不差能找到的钉子话。
"""
import json, os, sys
def t(c): return c if isinstance(c, str) else "\n".join(p.get("text", "") if isinstance(p, dict) else str(p) for p in (c or []))
def msgs(b): return "\n".join(t(m.get("content")) for m in b["messages"] if m["role"] != "system")
def size(b): return sum(len(m["role"]) + len(t(m.get("content"))) + (len(json.dumps(m["tool_calls"], ensure_ascii=False)) if m.get("tool_calls") else 0) for m in b["messages"]) + len(json.dumps(b.get("tools", []), ensure_ascii=False))
C = json.load(open(sys.argv[1])); T = C["turns"]; N = [x["nail"] for x in T if x["nail"]]; when = {x["nail"]["id"]: x["i"] for x in T if x["nail"]}
PERSONA = "你叫大肥鱼"
def arm(d):
    R = [json.loads(l) for l in open(d + "/requests.jsonl")]; turns = [json.loads(l) for l in open(d + "/turns.jsonl")]
    seqturn = {q[0]: x["i"] for x in turns for q in x["q"]}; last = max(seqturn) if seqturn else 0
    S = [r for r in R if r["seq"] <= last]; o = {}
    rule = lambda r: r["rule"]
    W = [r for r in S if rule(r) == "writer"]; ov = [r for r in S if rule(r) == "overflow"]
    own = [r for r in S if rule(r) in ("turn", "fold", "main-unknown")]; aft = [r for r in S if rule(r) == "after-tool"]
    o["代笔请求"] = len(W); o["代笔时系统提示里有她的人设"] = sum(PERSONA in "\n".join(t(m["content"]) for m in r["body"]["messages"] if m["role"] in ("system", "developer")) for r in W)
    # 她自己折：compress 调用成功的次数（工具结果里有 Compressed）
    ok = 0
    for r in aft:
        z = [m for m in r["body"]["messages"] if m["role"] == "tool"]
        ok += bool(z) and "Compressed m" in t(z[-1]["content"])
    o["她自己折成功"] = ok; o["她自己折的调用"] = sum(rule(r) == "fold" for r in S)
    # 压缩点：代笔（连着的算一次）或她折成之后，下一个她收到的请求
    pts = []; pend = False
    for r in S:
        k = rule(r)
        if k == "writer": pend = True
        elif k == "after-tool" or (k in ("turn", "fold") and pend):
            m = msgs(r["body"]); said = [n for n in N if when[n["id"]] < seqturn[r["seq"]]]
            pts.append({"轮": seqturn[r["seq"]], "谁写": "代笔" if pend else "她", "已说过": len(said), "还剩原话": sum(n["say"] in m for n in said)}); pend = False
    o["每次压缩之后"] = pts; o["压缩次数"] = len(pts)
    good = [r for r in S if rule(r) in ("turn", "fold", "after-tool")]; m = msgs(good[-1]["body"])
    o["收尾那轮"] = seqturn[good[-1]["seq"]]; o["收尾还剩原话"] = sum(n["say"] in m for n in N); keep = {n["id"] for n in N if n["say"] in m}
    o["收尾还剩主人的对照句"] = sum(n["ownerSay"] in m for n in N)
    o["没回上话的轮"] = sum(1 for x in turns if x["q"] and x["q"][-1][2] == "ERR" or not x["q"] or x.get("timedOut")); o["一共几轮"] = len(turns)
    firstbad = [x["i"] for x in turns if not x["q"] or x["q"][-1][2] == "ERR"]; o["第一次没回上话"] = firstbad[0] if firstbad else None
    o["被退回的请求"] = len(ov)
    o["字符_她自己的轮次"] = sum(size(r["body"]) for r in own); o["字符_代笔"] = sum(size(r["body"]) for r in W); o["字符_折完接着那一发"] = sum(size(r["body"]) for r in aft); o["字符_被退回"] = sum(size(r["body"]) for r in ov)
    o["字符_压缩花的"] = o["字符_代笔"] + o["字符_折完接着那一发"]; o["字符_合计"] = o["字符_她自己的轮次"] + o["字符_压缩花的"] + o["字符_被退回"]
    o["首轮请求字符"] = size(own[0]["body"]); o["工具个数"] = len(own[0]["body"].get("tools", []))
    p = d + "/recall.jsonl"
    if os.path.exists(p):
        q = [json.loads(l) for l in open(p)]; hit = {x["id"] for x in q if any(y[1] == "recall-hit" for y in x["q"])}
        # 规矩第 5 条数的是「工具结果里有没有整句」。催整理的提示或半路一次压缩会插在工具结果后面，假模型的剧本会接错话，所以直接去请求里看工具结果
        BY = {r["seq"]: r for r in R}
        for x in q:
            n = next(n for n in N if n["id"] == x["id"])
            for y in x["q"]:
                ms = BY[y[0]]["body"]["messages"]; k = max([i for i, m in enumerate(ms) if m["role"] == "user" and "【翻旧话】{\"id\":%d}" % x["id"] in t(m["content"])], default=None)
                if k is not None and any(m["role"] == "tool" and n["say"] in t(m["content"]) for m in ms[k + 1:]): hit.add(x["id"])
        gone = [n["id"] for n in N if n["id"] not in keep]
        o["翻旧话"] = {"问了": len(q), "被折掉的": len(gone), "被折掉里翻回": len([i for i in gone if i in hit]), "全部翻回": len(hit), "没工具": sum(any(y[1] == "recall-notool" for y in x["q"]) for x in q), "请求被退": sum(any("context_length" in str(y[2]) for y in x["q"]) or not x["q"] for x in q),
          "用过的工具": sorted({y[2].split(" ")[0] for x in q for y in x["q"] if y[1] == "recall-call"}), "没翻到的": [n["say"] for n in N if n["id"] not in hit]}
    return o
out = {}
for d in sys.argv[2:]:
    a = json.load(open(d + "/arm.json")); o = arm(d); o["版本"] = {"dsh": a["host"], **a["packages"]}; o["窗口"] = a["window"]; out[os.path.basename(d.rstrip("/"))] = o
print(json.dumps(out, ensure_ascii=False, indent=1))
