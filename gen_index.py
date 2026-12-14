# 从 repos.csv 生成 P 系目录（确定性，仿 garden-index）
import csv,os
SRC=os.path.join(os.path.dirname(__file__),"..","petro-registry","data","repos.csv")
OUT=os.path.join(os.path.dirname(__file__),"INDEX.md")
rows=list(csv.DictReader(open(SRC,encoding="utf-8")))
L=["# P 系目录（自动生成）",""]
for t in ["0","1","2"]:
    grp=[r for r in rows if r["tier"]==t]
    if not grp: continue
    L.append(f"## Tier {t}")
    L.append("")
    L.append("| 仓 | 轴/类型 | 用途 | 状态 |")
    L.append("|---|---|---|---|")
    for r in grp:
        L.append(f"| {r['name']} | {r['kind']}/{r['axis']} | {r['purpose']} | {r['state']} |")
    L.append("")
open(OUT,"w",encoding="utf-8").write("\n".join(L)+"\n")
print("INDEX.md rows:",len(rows))
