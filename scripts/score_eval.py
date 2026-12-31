#!/usr/bin/env python3
"""分数表生成 — 读 judge 输出 JSON + rubric JSON → Markdown 分数表（stdout）。

用法: score_eval.py --rubric rubric.json --judge judge.json [--expect-dirs task-01,task-02]
数据缺失、JSON 非法或目录集合与 --expect-dirs 不一致 →
错误写 stderr 并以非零码退出（守则 13：失败要暴露）。
格式约定见 eval_playbook.md 第 1/3/4 节。
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any, NoReturn

VALID_CAPS = (0, 1, 2)  # rubric 项分值：0/1 硬门槛 或 0-2 质量梯度


def die(msg: str) -> NoReturn:
    print(f"score_eval: ERROR {msg}", file=sys.stderr)
    raise SystemExit(1)


def load_json(path: Path, label: str) -> Any:
    try:
        text = path.read_text(encoding="utf-8")
    except (OSError, ValueError) as exc:  # ValueError 含 UnicodeDecodeError（非 UTF-8 文件）
        die(f"无法读取{label}文件 {path}: {exc}")
    try:
        return json.loads(text)
    except json.JSONDecodeError as exc:
        die(f"{label} JSON 非法 {path}: {exc}")


def parse_rubric(data: Any) -> tuple[str, list[dict[str, Any]]]:
    if not isinstance(data, dict):
        die("rubric 顶层必须是 JSON 对象")
    task = data.get("task")
    if not isinstance(task, str) or not task.strip():
        die("rubric 缺少非空 task 字段")
    items = data.get("items")
    if not isinstance(items, list) or not items:
        die("rubric 缺少非空 items 数组")
    parsed: list[dict[str, Any]] = []
    seen: set[str] = set()
    for idx, item in enumerate(items):
        if not isinstance(item, dict):
            die(f"rubric items[{idx}] 必须是 JSON 对象")
        iid = item.get("id")
        if not isinstance(iid, str) or not iid.strip():
            die(f"rubric items[{idx}] 缺少非空 id")
        if iid in seen:
            die(f"rubric id 重复: {iid}")
        seen.add(iid)
        for key in ("描述", "判据"):
            value = item.get(key)
            if not isinstance(value, str) or not value.strip():
                die(f"rubric 项 {iid} 缺少非空 {key}")
        cap = item.get("分值")
        if isinstance(cap, bool) or not isinstance(cap, int) or cap not in VALID_CAPS:
            die(f"rubric 项 {iid} 的分值必须是 0/1/2 的整数，实际: {cap!r}")
        parsed.append({"id": iid, "描述": item["描述"], "判据": item["判据"], "分值": cap})
    return task, parsed


def parse_judge(data: Any, items: list[dict[str, Any]]) -> list[dict[str, Any]]:
    if not isinstance(data, dict):
        die("judge 输出顶层必须是 JSON 对象")
    results = data.get("results")
    if not isinstance(results, list) or not results:
        die("judge 输出缺少非空 results 数组")
    caps = {item["id"]: item["分值"] for item in items}
    parsed: list[dict[str, Any]] = []
    seen_dirs: set[str] = set()
    for idx, entry in enumerate(results):
        if not isinstance(entry, dict):
            die(f"judge results[{idx}] 必须是 JSON 对象")
        directory = entry.get("dir")
        if not isinstance(directory, str) or not directory.strip():
            die(f"judge results[{idx}] 缺少非空 dir")
        if directory in seen_dirs:
            die(f"judge 结果中目录重复: {directory}")
        seen_dirs.add(directory)
        scores = entry.get("scores")
        if not isinstance(scores, dict):
            die(f"judge 结果 {directory} 缺少 scores 对象（数据缺失）")
        extra = sorted(set(scores) - set(caps))
        if extra:
            die(f"judge 结果 {directory} 含 rubric 之外的项: {extra}")
        row: dict[str, int] = {}
        for iid, cap in caps.items():
            if iid not in scores:
                die(f"judge 结果 {directory} 缺少 rubric 项 {iid} 的得分（数据缺失）")
            value = scores[iid]
            if isinstance(value, bool) or not isinstance(value, int):
                die(f"judge 结果 {directory} 项 {iid} 得分必须是整数，实际: {value!r}")
            if not 0 <= value <= cap:
                die(f"judge 结果 {directory} 项 {iid} 得分 {value} 超出范围 0..{cap}")
            row[iid] = value
        parsed.append({"dir": directory, "scores": row})
    return parsed


def render_table(task: str, items: list[dict[str, Any]], rows: list[dict[str, Any]]) -> str:
    ids = [item["id"] for item in items]
    max_total = sum(item["分值"] for item in items)
    header = "| 目录 | " + " | ".join(ids) + " | 总分 | 满分 |"
    sep = "|" + "---|" * (len(ids) + 3)
    lines = [f"# 分数表 — {task}", "", header, sep]
    totals: list[int] = []
    for row in rows:
        scores = [row["scores"][iid] for iid in ids]
        total = sum(scores)
        totals.append(total)
        cells = " | ".join(str(value) for value in scores)
        lines.append(f"| {row['dir']} | {cells} | {total} | {max_total} |")
    n = len(rows)
    means = [round(sum(row["scores"][iid] for row in rows) / n, 2) for iid in ids]
    mean_total = round(sum(totals) / n, 2)
    mean_cells = " | ".join(f"{value:g}" for value in means)
    lines.append(f"| **均分** | {mean_cells} | {mean_total:g} | — |")
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="读 judge 输出 + rubric JSON，输出 Markdown 分数表"
    )
    parser.add_argument("--rubric", required=True, type=Path, help="rubric JSON 路径")
    parser.add_argument("--judge", required=True, type=Path, help="judge 输出 JSON 路径")
    parser.add_argument(
        "--expect-dirs",
        default=None,
        help="逗号分隔的期望目录集合（如 task-01,task-02）；"
        "提供时校验 judge 的 dir 集合与其完全一致（不增不漏）",
    )
    args = parser.parse_args(argv)

    task, items = parse_rubric(load_json(args.rubric, "rubric"))
    rows = parse_judge(load_json(args.judge, "judge 输出"), items)
    if args.expect_dirs is not None:
        expected = [d.strip() for d in args.expect_dirs.split(",") if d.strip()]
        if not expected:
            die("--expect-dirs 未解析出任何目录（检查逗号分隔写法）")
        actual = {row["dir"] for row in rows}
        missing = sorted(set(expected) - actual)
        extra = sorted(actual - set(expected))
        if missing or extra:
            die(f"judge 目录集合与 --expect-dirs 不一致：缺少 {missing}，多出 {extra}")
    print(render_table(task, items, rows))
    return 0


if __name__ == "__main__":
    sys.exit(main())
