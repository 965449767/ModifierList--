#!/usr/bin/env python3
"""带上下文地抽取 Blender 插件里人类可见的字符串字面量（v2）。

沿父节点向上找，识别：关键字参数、bl_label/bl_description 赋值、report、
枚举三元组、以及这些位置里的拼接/条件表达式内的字符串片段。
"""
import ast
import json
import os
import sys

SRC = sys.argv[1] if len(sys.argv) > 1 else "/root/workspace/mlistf/work"
OUT = sys.argv[2] if len(sys.argv) > 2 else "/root/workspace/mlistf/audit/strings_work.json"

KEYWORD_ARGS = {"text", "name", "description", "bl_label", "bl_description"}
VISIBLE_ATTRS = {"bl_label", "bl_description"}
STOP = (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef, ast.Module)


def is_identlike(s):
    return bool(s) and s.upper() == s and any(c.isalpha() for c in s)


def enum_tuple(node):
    """(标识符, 显示名, 描述[, 数字]) 这类枚举项。"""
    if not isinstance(node, ast.Tuple) or not (2 <= len(node.elts) <= 5):
        return False
    first = node.elts[0]
    if not (isinstance(first, ast.Constant) and isinstance(first.value, str)):
        return False
    if not is_identlike(first.value):
        return False
    rest = node.elts[1:]
    return any(isinstance(e, ast.Constant) and isinstance(e.value, str) for e in rest)


API_NAME_FUNCS = ("keymaps.new", "node_groups.new", "modifiers.new", "collections.new",
                  "menus.new", "call_menu", "attribute_add")


def api_name_kwarg(parent, parents):
    """name= 但调用的是 Blender API（键位图、节点组、修改器名、菜单 idname 等）。"""
    call = parent
    depth = 0
    while call is not None and not isinstance(call, ast.Call) and depth < 3:
        call = parents.get(call)
        depth += 1
    if not isinstance(call, ast.Call):
        return False
    try:
        fn = ast.unparse(call.func)
    except Exception:
        return False
    if fn.startswith("bpy.ops."):
        return True
    return any(fn.endswith(x) for x in API_NAME_FUNCS)


def classify(node, parents):
    """返回字符串节点所在的人类可见位置类型，找不到则 None。"""
    child = node
    parent = parents.get(node)
    depth = 0
    while parent is not None and depth < 8:
        # f-string 内部片段单独按整串处理，report 的级别集合不算文案
        if isinstance(parent, (ast.JoinedStr, ast.Set)):
            return None
        if isinstance(parent, ast.keyword) and parent.arg in KEYWORD_ARGS:
            if parent.arg == "name" and api_name_kwarg(parent, parents):
                return None
            return "kwarg:" + parent.arg
        if isinstance(parent, (ast.Assign, ast.AnnAssign)):
            targets = parent.targets if isinstance(parent, ast.Assign) else [parent.target]
            for t in targets:
                if isinstance(t, ast.Name) and t.id in VISIBLE_ATTRS:
                    return "attr:" + t.id
                if isinstance(t, ast.Attribute) and t.attr in VISIBLE_ATTRS:
                    return "attr:" + t.attr
        if isinstance(parent, ast.Call):
            fn = parent.func
            fname = getattr(fn, "attr", getattr(fn, "id", ""))
            if fname == "report":
                return "report"
        if isinstance(parent, ast.Tuple) and enum_tuple(parent):
            idx = parent.elts.index(child) if child in parent.elts else None
            # 第 1 项标识符、第 2/3 项显示名与描述、第 4 项图标名、第 5 项数字
            if idx in (1, 2):
                return "enum"
        if isinstance(parent, STOP):
            return None
        child, parent, depth = parent, parents.get(parent), depth + 1
    return None


def main():
    records = []
    for root, dirs, files in os.walk(SRC):
        dirs[:] = [d for d in dirs if d not in ("__pycache__", ".git")]
        for fname in sorted(files):
            if not fname.endswith(".py"):
                continue
            path = os.path.join(root, fname)
            rel = os.path.relpath(path, SRC)
            tree = ast.parse(open(path, encoding="utf-8").read())
            parents = {}
            for n in ast.walk(tree):
                for c in ast.iter_child_nodes(n):
                    parents[c] = n

            for node in ast.walk(tree):
                if not (isinstance(node, ast.Constant) and isinstance(node.value, str)):
                    continue
                text = node.value
                if not text.strip():
                    continue
                kind = classify(node, parents)
                if kind is None:
                    continue
                records.append({
                    "file": rel,
                    "line": node.lineno,
                    "col": node.col_offset,
                    "end_line": node.end_lineno,
                    "end_col": node.end_col_offset,
                    "kind": kind,
                    "text": text,
                })

    json.dump(records, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    kinds = {}
    for r in records:
        kinds[r["kind"]] = kinds.get(r["kind"], 0) + 1
    print("抽取条目:", len(records))
    print("按类型:", kinds)


if __name__ == "__main__":
    main()
