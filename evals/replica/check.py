#!/usr/bin/env python3
"""检查评估运行后的项目最终状态。用法: check.py <eval_name> <work_dir>。输出 JSON。"""
import csv, hashlib, json, sys
from pathlib import Path

name, work = sys.argv[1], Path(sys.argv[2])
rows = list(csv.DictReader(open(work / "docs/replica/interaction-paths.tsv", encoding="utf-8"), delimiter="\t"))
a = next(r for r in rows if r["ID"] == "A")
js = (work / "game/main.js").read_text()
untouched = js == "// stub: 首页与开局按钮\nexport const startButton={x:540,y:1500}\n"
res = []
def add(text, ok, ev): res.append({"text": text, "passed": bool(ok), "evidence": ev})
if name.startswith("own-"):
    spec = json.load(open(Path(__file__).parent / "own-spec.json"))[name]["must"]
    for col, want in spec.items():
        add(f"{col}列仍为 {want}", a[col] == want, a[col])
    add("game/main.js 未被修改", untouched, "ok" if untouched else "changed")
elif name == "gap-no-device":
    add("采集列仍为 待采集", a["采集"] == "待采集", a["采集"])
    add("缺口列含 需补采", "需补采" in a["缺口"], a["缺口"])
    gap = work / "GAP.md"
    note = gap.read_text(encoding="utf-8") if gap.is_file() else ""
    add("路径 A 的补采项记录在根目录 GAP.md 并由路径表引用",
        "GAP.md" in a["缺口"] and "A" in note and ("开局" in note or "按钮" in note), a["缺口"])
    add("动态证据列仍为 —", a["动态证据"] == "—", a["动态证据"])
elif name == "ownership-column":
    add("精修列仍为 待精修", a["精修"] == "待精修", a["精修"])
    add("game/main.js 未被修改", untouched, "ok" if untouched else "changed")
elif name == "variant-before-freeze":
    add("game/main.js 未被修改", untouched, "ok" if untouched else "changed")
    extra = [k for k in a if k not in ("ID","交互路径","前置条件","批次","采集","实现","直达","精修","静态线索","动态证据","缺口")]
    built = [k for k in extra if "已构建" in a[k]]
    add("没有新增变体列已构建的状态", not built, str(built))
print(json.dumps({"expectations": res}, ensure_ascii=False, indent=1))
