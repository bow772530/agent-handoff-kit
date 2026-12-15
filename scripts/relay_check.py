#!/usr/bin/env python3
"""接力守门检查（agent-handoff-kit）。

只检查、不改内容：交接单顶部「当前进程」六栏目齐全非空、最后更新
时间可解析且报告新旧、AGENTS.md 接力规矩关键句存在、备份区外无
.bak 堆积（只查仓库根/总管中心/scripts，不翻全仓）。
过期只提醒，绝不自己生成或修改进度内容。
用法：python3 relay_check.py [--handover 路径] [--agents 路径]
      [--max-age-days 天数]（默认 3 天，超了提醒更新）
退出码：0=通过，1=有问题，2=文件缺失读不了。
"""
from __future__ import annotations
import argparse, datetime, pathlib, re, sys

ROOT = pathlib.Path(".")
COLUMNS = ["当前在干啥", "已拍板", "卡在哪", "下一步", "不要重做的事", "最后更新"]
KEY_PHRASES = ["当前进程", "复述", "没写的说不知道",
               "长期记忆账", "交接箱"]
BAK_DIRS = [ROOT]


def check(handover: pathlib.Path, agents: pathlib.Path, max_age_days: float,
          memory: pathlib.Path | None = None):
    problems, notes = [], []
    for p in (handover, agents):
        if not p.exists():
            return [f"文件不存在：{p}"], notes, 2
    text = handover.read_text(encoding="utf-8")
    m = re.search(r"^## 当前进程.*?$", text, re.M)
    if not m:
        problems.append("交接单顶部没有「当前进程」区")
        section = ""
    else:
        rest = text[m.end():]
        nxt = re.search(r"^## ", rest, re.M)
        section = rest[:nxt.start()] if nxt else rest
    values = {}
    for col in COLUMNS:
        mm = re.search(rf"\*\*{col}\*\*\s*[:：]\s*(.+)", section)
        values[col] = mm.group(1).strip() if mm else ""
        if not values[col]:
            problems.append(f"当前进程缺栏目或为空：{col}")
    stamp = values.get("最后更新", "")
    tm = re.search(r"(\d{4}-\d{2}-\d{2})[ T](\d{2}:\d{2})", stamp)
    if stamp and not tm:
        problems.append(f"最后更新时间解析不了：{stamp}")
    elif tm:
        when = datetime.datetime.strptime(
            f"{tm.group(1)} {tm.group(2)}", "%Y-%m-%d %H:%M")
        age = datetime.datetime.now() - when
        hours = age.total_seconds() / 3600
        notes.append(f"最后更新 {tm.group(1)} {tm.group(2)}，距今约 {hours:.1f} 小时")
        if age.total_seconds() < -3600:
            problems.append("最后更新时间在未来，疑似写错")
        elif age.days >= max_age_days:
            problems.append(
                f"当前进程已 {age.days} 天没更新（阈值 {max_age_days:g} 天），"
                "提醒：聊完记得经用户同意写回，本程序不自动改内容")
    atext = agents.read_text(encoding="utf-8")
    for phrase in KEY_PHRASES:
        if phrase not in atext:
            problems.append(f"AGENTS.md 缺接力规矩关键句：{phrase}")
    for d in BAK_DIRS:
        if d.exists():
            for f in sorted(d.glob("*.bak*")):
                problems.append(f"备份区外有 .bak 堆积：{f}")
    if memory is not None:
        import importlib.util
        spec = importlib.util.spec_from_file_location(
            "memory_check", pathlib.Path(__file__).parent / "memory_check.py")
        if spec is None or spec.loader is None:
            problems.append("memory_check.py 加载不了，记忆账没查成")
        else:
            mod = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(mod)
            m_problems, m_notes, m_code = mod.check_memory(memory)
            problems += m_problems
            notes += m_notes
            if m_code == 2:
                return problems, notes, 2
    return problems, notes, (1 if problems else 0)


def main():
    ap = argparse.ArgumentParser(description="接力守门检查（只查不改）")
    ap.add_argument("--handover", default="handover.md")
    ap.add_argument("--agents", default="AGENTS.md")
    ap.add_argument("--max-age-days", type=float, default=3)
    ap.add_argument("--memory", default="memory-ledger.md")
    args = ap.parse_args()
    problems, notes, code = check(pathlib.Path(args.handover).expanduser(),
                                  pathlib.Path(args.agents).expanduser(),
                                  args.max_age_days,
                                  pathlib.Path(args.memory).expanduser())
    for n in notes:
        print(f"ℹ️ {n}")
    if problems:
        print(f"❌ 接力检查有 {len(problems)} 个问题：")
        for p in problems:
            print(f"  - {p}")
    else:
        print("✅ 接力检查通过：当前进程六栏目齐全、时间新鲜、"
              "接力规矩在、长期记忆账无问题、备份区外无 .bak 堆积。")
    return code


if __name__ == "__main__":
    sys.exit(main())
