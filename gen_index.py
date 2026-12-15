# -*- coding: utf-8 -*-
"""从 petro-registry/data/repos.csv 生成 P 系目录 INDEX.md（确定性，仿 garden-index）。

源数据是同级目录 ../petro-registry/data/repos.csv；表体全部由本脚本生成，不要手改 INDEX.md。
生成前校验源数据：必需列、仓库名去重、tier 与四态状态取值。
用法：python gen_index.py   （生成后 `git diff --exit-code` 应为空）
"""
import collections
import csv
import json
import os

SRC = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "petro-registry",
                   "data", "repos.csv")
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "INDEX.md")
TIERS = ["0", "1", "2"]
STATES = ["proposed", "building", "active", "archived"]
NEED = ["name", "tier", "kind", "axis", "purpose", "state"]


def load(src):
    with open(src, encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))
    if not rows:
        raise SystemExit("源数据为空：%s" % src)
    missing = [c for c in NEED if c not in rows[0]]
    if missing:
        raise SystemExit("源数据缺列 %s：%s" % (missing, src))
    dup = sorted(n for n, c in collections.Counter(r["name"] for r in rows).items() if c > 1)
    if dup:
        raise SystemExit("源数据仓库名重复：%s" % dup)
    bad_tier = sorted(set(r["tier"] for r in rows) - set(TIERS))
    if bad_tier:
        raise SystemExit("源数据 tier 越界：%s" % bad_tier)
    bad_state = sorted(set(r["state"] for r in rows) - set(STATES))
    if bad_state:
        raise SystemExit("源数据 state 越界：%s" % bad_state)
    return rows


def cell(text):
    return " ".join((text or "").split()).replace("|", "\\|")


def render(rows):
    dist = collections.Counter(r["state"] for r in rows)
    lines = ["# P 系目录（自动生成）", "",
             "> 共 %d 仓 · %s" % (len(rows),
                              " · ".join("%s %d" % (s, dist.get(s, 0)) for s in STATES)), ""]
    for t in TIERS:
        grp = [r for r in rows if r["tier"] == t]
        if not grp:
            continue
        lines.append("## Tier %s（%d）" % (t, len(grp)))
        lines.append("")
        lines.append("| 仓 | 轴/类型 | 用途 | 状态 |")
        lines.append("|---|---|---|---|")
        for r in grp:
            axis = r["axis"].strip()
            kind_axis = r["kind"] + ("/" + axis if axis else "")
            lines.append("| %s | %s | %s | %s |" % (cell(r["name"]), cell(kind_axis),
                                                    cell(r["purpose"]), cell(r["state"])))
        lines.append("")
    return "\n".join(lines).rstrip("\n") + "\n"


def main():
    rows = load(SRC)
    with open(OUT, "w", encoding="utf-8", newline="\n") as f:
        f.write(render(rows))
    tiers = collections.Counter(r["tier"] for r in rows)
    dist = collections.Counter(r["state"] for r in rows)
    print(json.dumps({"rows": len(rows),
                      "by_tier": {t: tiers.get(t, 0) for t in TIERS},
                      "by_state": {s: dist.get(s, 0) for s in STATES}}, ensure_ascii=False))


if __name__ == "__main__":
    main()
