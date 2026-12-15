#!/usr/bin/env python3
"""长期记忆账守门检查（agent-handoff-kit）。

只做安全整理：验五类栏目、条目字段（日期/结论/出处/状态）、完全重复、
已取代须指取代者；--update-index 自动更新目录区（内容不变不写文件，
防 WatchPaths 循环触发）。语义冲突只报告，绝不自作主张改结论。
用法：python3 memory_check.py [--path 记忆账路径] [--update-index] [--popup]
退出码：0=通过，1=有问题，2=文件缺失读不了。
"""
from __future__ import annotations
import argparse, datetime, pathlib, re, subprocess, sys

DEFAULT_PATH = pathlib.Path("memory-ledger.md")
CATEGORIES = ["一、规矩偏好", "二、已拍板决定", "三、项目状态",
              "四、踩坑教训", "五、重要人物"]
INDEX_START = "<!-- MEMORY-INDEX:START -->"
INDEX_END = "<!-- MEMORY-INDEX:END -->"
ENTRY_RE = re.compile(r"^- \[(\d{4}-\d{2}-\d{2})\]\s*(.+)$")


def parse(text: str):
    """返回 (entries, problems)。entry: dict(类别/日期/结论/出处/状态/原文)"""
    entries, problems = [], []
    current = None
    for line in text.splitlines():
        h = re.match(r"^##\s+(.+?)\s*$", line)
        if h:
            current = h.group(1)
            continue
        if current in CATEGORIES and line.startswith("- "):
            m = ENTRY_RE.match(line)
            if not m:
                problems.append(f"条目格式不对（应为 - [日期] 结论｜出处：…｜状态：…）：{line[:60]}")
                continue
            date_s, rest = m.group(1), m.group(2)
            try:
                when = datetime.date.fromisoformat(date_s)
                if when > datetime.date.today() + datetime.timedelta(days=1):
                    problems.append(f"条目日期在未来：{line[:60]}")
            except ValueError:
                problems.append(f"条目日期解析不了：{date_s}（{rest[:40]}）")
                continue
            parts = [p.strip() for p in rest.split("｜")]
            conclusion = parts[0] if parts else ""
            source = next((p[3:].strip() for p in parts if p.startswith("出处：")), "")
            status = next((p[3:].strip() for p in parts if p.startswith("状态：")), "")
            if not conclusion:
                problems.append(f"条目缺结论：{line[:60]}")
            if not source:
                problems.append(f"条目缺出处：{conclusion[:40]}")
            if not status:
                problems.append(f"条目缺状态：{conclusion[:40]}")
            elif status.startswith("已取代"):
                if "取代者" not in status:
                    problems.append(f"已取代条目没写取代者：{conclusion[:40]}")
            elif status != "生效":
                problems.append(f"条目状态只能是生效/已取代：{conclusion[:40]}（现为 {status}）")
            entries.append({"类别": current, "日期": date_s, "结论": conclusion,
                            "出处": source, "状态": status, "原文": line})
    return entries, problems


def check_memory(path: pathlib.Path):
    """供 relay_check.py 复用：返回 (problems, notes, code)。"""
    if not path.exists():
        return [f"长期记忆账不存在：{path}"], [], 2
    text = path.read_text(encoding="utf-8")
    problems = []
    for cat in CATEGORIES:
        if not re.search(rf"^##\s+{re.escape(cat)}\s*$", text, re.M):
            problems.append(f"长期记忆账缺栏目：{cat}")
    if INDEX_START not in text or INDEX_END not in text:
        problems.append("长期记忆账缺目录区标记（MEMORY-INDEX）")
    entries, parse_problems = parse(text)
    problems += parse_problems
    seen = {}
    for e in entries:
        key = re.sub(r"\s+", "", e["结论"])
        if key in seen:
            problems.append(f"完全重复条目：{e['结论'][:40]}（{seen[key]} 与 {e['日期']}）")
        else:
            seen[key] = e["日期"]
    active = sum(1 for e in entries if e["状态"] == "生效")
    notes = [f"长期记忆账共 {len(entries)} 条（生效 {active} 条）"]
    return problems, notes, (1 if problems else 0)


def build_index(entries) -> str:
    lines = []
    for cat in CATEGORIES:
        items = [e for e in entries if e["类别"] == cat]
        lines.append(f"- **{cat}**（{len(items)} 条）")
        for e in items:
            mark = "" if e["状态"] == "生效" else "（已取代）"
            lines.append(f"  - [{e['日期']}] {e['结论']}{mark}")
    return "\n".join(lines)


def update_index(path: pathlib.Path) -> str:
    """更新目录区；内容不变不写。返回 'updated'/'unchanged'/'no-marker'。"""
    text = path.read_text(encoding="utf-8")
    if INDEX_START not in text or INDEX_END not in text:
        return "no-marker"
    entries, _ = parse(text)
    new_block = f"{INDEX_START}\n{build_index(entries)}\n{INDEX_END}"
    new_text = re.sub(re.escape(INDEX_START) + r".*?" + re.escape(INDEX_END),
                      lambda _: new_block, text, flags=re.S)
    if new_text == text:
        return "unchanged"
    path.write_text(new_text, encoding="utf-8")
    return "updated"


def popup(problems):
    msg = "长期记忆账有问题：" + "；".join(problems[:3])
    safe = msg.replace("\\", "\\\\").replace('"', '\\"')
    script = f'display notification "{safe}" with title "agent-handoff-kit 记忆账"'
    subprocess.run(["osascript", "-e", script], check=False,
                   stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


def main():
    ap = argparse.ArgumentParser(description="长期记忆账守门检查")
    ap.add_argument("--path", default=str(DEFAULT_PATH))
    ap.add_argument("--update-index", action="store_true",
                    help="自动更新目录区（不变不写）")
    ap.add_argument("--popup", action="store_true",
                    help="有问题时弹窗提醒（后台 LaunchAgent 用）")
    args = ap.parse_args()
    path = pathlib.Path(args.path).expanduser()
    print(f"[{datetime.datetime.now():%F %T}] memory_check {path}")
    if not path.exists():
        print(f"❌ 长期记忆账不存在：{path}")
        return 2
    if args.update_index:
        result = update_index(path)
        print({"updated": "ℹ️ 目录区已自动更新",
               "unchanged": "ℹ️ 目录区无变化，未写文件",
               "no-marker": "❌ 缺目录区标记，没法自动更新"}[result])
    problems, notes, code = check_memory(path)
    for n in notes:
        print(f"ℹ️ {n}")
    if problems:
        print(f"❌ 长期记忆账有 {len(problems)} 个问题：")
        for p in problems:
            print(f"  - {p}")
        if args.popup:
            popup(problems)
    else:
        print("✅ 长期记忆账检查通过：五类齐全、条目字段齐、无重复、已取代都指了取代者。")
    return code


if __name__ == "__main__":
    sys.exit(main())
