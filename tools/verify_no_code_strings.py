#!/usr/bin/env python3
"""检查汉化版里是否有「非人类可见位置」的字符串被翻译了（会改坏逻辑）。

按 AST 遍历顺序逐项配对（翻译只改字符串值、不改结构，顺序一致），
因此不受同行多字符串长度变化导致的列偏移影响。
"""
import ast
import json
import os
import sys

BASE = "/root/workspace/mlistf"
WORK = os.path.join(BASE, "work")
ZH = os.path.join(BASE, "zh")
RECORDS = os.path.join(BASE, "audit/strings_work.json")

visible = {(r["file"], r["line"], r["col"]) for r in json.load(open(RECORDS, encoding="utf-8"))}


def collect(path):
    tree = ast.parse(open(path, encoding="utf-8").read())
    parents = {}
    for node in ast.walk(tree):
        for child in ast.iter_child_nodes(node):
            parents[child] = node
    nodes = [n for n in ast.walk(tree)
             if isinstance(n, ast.Constant) and isinstance(n.value, str)]
    return nodes, parents


def in_fstring(node, parents):
    cur = parents.get(node)
    depth = 0
    while cur is not None and depth < 8:
        if isinstance(cur, ast.JoinedStr):
            return True
        cur = parents.get(cur)
        depth += 1
    return False


bad = 0
checked = 0
for root, dirs, files in os.walk(WORK):
    dirs[:] = [d for d in dirs if d != "__pycache__"]
    for fname in sorted(files):
        if not fname.endswith(".py"):
            continue
        rel = os.path.relpath(os.path.join(root, fname), WORK)
        wa, wp = collect(os.path.join(WORK, rel))
        za, za_p = collect(os.path.join(ZH, rel))
        # f-string 内部片段与格式串由后处理规则统一改写，不参与配对
        wa2 = [n for n in wa if not in_fstring(n, wp)]
        za2 = [n for n in za if not in_fstring(n, za_p)]
        if len(wa2) != len(za2):
            print(f"[结构] {rel} 非 f-string 字符串数量不一致 {len(wa2)} vs {len(za2)}")
            bad += 1
            continue
        for a, b in zip(wa2, za2):
            checked += 1
            if a.value == b.value:
                continue
            if (rel, a.lineno, a.col_offset) in visible or in_fstring(a, wp):
                continue
            bad += 1
            print(f"[误译] {rel}:{a.lineno} {a.value[:60]!r} -> {b.value[:60]!r}")
print(f"检查字符串 {checked} 个，误译 {bad} 个")
sys.exit(1 if bad else 0)
