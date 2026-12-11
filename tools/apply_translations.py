#!/usr/bin/env python3
"""把英文基线（work/）复制成汉化版（zh/）并按抽取结果替换人类可见字符串。

用法: python3 apply_translations.py [--dry]
"""
import ast
import json
import os
import re
import shutil
import sys

BASE = "/root/workspace/mlistf"
SRC = os.path.join(BASE, "work")
DST = os.path.join(BASE, "zh")
RECORDS = os.path.join(BASE, "audit/strings_work.json")
MANUAL = os.path.join(BASE, "audit/translations_manual.json")
PO = os.path.join(BASE, "audit/po_ctx.json")

# 这些字符串是标识符/内部名字，绝不能翻译
NEVER = {
    "OBJECT_MT_ml_add_modifier_menu",
    "LATTICE",
    "Vertex_Group",
    "Edge_Group",
    "Face_Group",
    "Edit Mesh Data",
}


def pick_po(po, name):
    for ctx, s in po.get(name, []):
        if ctx is None and s:
            return s
    return None


def py_literal(text):
    out = ['"']
    for ch in text:
        if ch == "\\":
            out.append("\\\\")
        elif ch == '"':
            out.append('\\"')
        elif ch == "\n":
            out.append("\\n")
        elif ch == "\t":
            out.append("\\t")
        elif ch == "\r":
            out.append("\\r")
        else:
            out.append(ch)
    out.append('"')
    return "".join(out)


def main():
    dry = "--dry" in sys.argv
    manual = json.load(open(MANUAL, encoding="utf-8"))
    po = json.load(open(PO, encoding="utf-8"))
    records = json.load(open(RECORDS, encoding="utf-8"))

    if not dry:
        if os.path.exists(DST):
            shutil.rmtree(DST)
        shutil.copytree(SRC, DST)

    # 按文件分组，从后往前替换，避免偏移错乱
    by_file = {}
    for r in records:
        by_file.setdefault(r["file"], []).append(r)

    translated = 0
    untranslated = []
    for rel, items in sorted(by_file.items()):
        src_path = os.path.join(SRC, rel)
        dst_path = os.path.join(DST, rel)
        text = open(src_path, encoding="utf-8").read()
        lines = text.splitlines(keepends=True)
        # 行首绝对偏移
        line_off = [0]
        for ln in lines:
            line_off.append(line_off[-1] + len(ln))

        def abs_off(line, col):
            return line_off[line - 1] + col

        edits = []
        for r in items:
            original = r["text"]
            if original in NEVER:
                continue
            zh = manual.get(original)
            if zh is None:
                zh = pick_po(po, original)
            if zh is None:
                untranslated.append((rel, r["line"], original))
                continue
            if zh == original:
                continue
            # 中文里用全角标点
            if zh.endswith(":") and re.search(r"[\u4e00-\u9fff]", zh):
                zh = zh[:-1] + "："
            start = abs_off(r["line"], r["col"])
            end = abs_off(r["end_line"], r["end_col"])
            seg = text[start:end]
            try:
                ok = not seg or ast.literal_eval("(" + seg + ")") == original
            except (SyntaxError, ValueError):
                ok = False
            if not ok:
                # 源码片段与记录不符，跳过并提示
                untranslated.append((rel, r["line"], "位置不符: " + original))
                continue
            edits.append((start, end, py_literal(zh)))

        # 合并重叠：相同范围只保留一个
        dedup = {}
        for s, e, lit in edits:
            dedup[(s, e)] = lit
        for (s, e) in sorted(dedup, reverse=True):
            text = text[:s] + dedup[(s, e)] + text[e:]
            translated += 1

        if not dry:
            open(dst_path, "w", encoding="utf-8").write(text)

    post_changed = 0 if dry else apply_post_rules()

    print("替换条目:", translated)
    print("f-string/拼接补充替换:", post_changed)
    print("未翻译:", len(untranslated))
    seen = set()
    for rel, line, t in untranslated:
        key = (rel, t)
        if key in seen:
            continue
        seen.add(key)
        print(f"  {rel}:{line}  {t[:90]!r}")


# f-string / 字符串拼接里的人类可见文案：按源码片段精确替换
POST_RULES = [
    ("modules/operators/modifier_add.py",
     'f"Cannot add {modifier_name} modifier for one or more object types"',
     'f"无法为一个或多个物体类型添加 {modifier_name} 修改器"'),
    ("modules/operators/modifier_copy.py",
     '"Pasted Modifier: " + str(modifier_name)',
     '"已粘贴修改器：" + str(modifier_name)'),
    ("modules/operators/modifier_copy.py",
     '"Pasted Failed: Modifier: " + str(modifier_name) + " - Object: " + str(source_object_name) + " does not Exist or has changed Name"',
     '"粘贴失败：修改器 " + str(modifier_name) + " - 物体：" + str(source_object_name) + " 不存在或已更改名称"'),
    ("modules/operators/modifier_copy.py",
     '"Copied Modifier: " + str(mod.name)',
     '"已复制修改器：" + str(mod.name)'),
    ("modules/operators/object_apply_all_modifiers.py",
     'f"Some modifier(s) couldn\'t be applied on {failed_obs}"',
     'f"在 {failed_obs} 上有些修改器无法应用"'),
    ("modules/operators/object_show_references_popup.py",
     'f"Unparented {obj.name}"',
     'f"已取消父级 {obj.name}"'),
    ("modules/ui/properties_data_modifier.py",
     'text=f"Render {render:.2f} px, Viewport {preview:.2f} px"',
     'text=f"渲染 {render:.2f} 像素，视口 {preview:.2f} 像素"'),
    ("modules/ui/properties_data_modifier.py",
     'text=f"Render {render:.3f} , Viewport {preview:.3f} "',
     'text=f"渲染 {render:.3f}，视口 {preview:.3f}"'),
    ("modules/ui/properties_data_modifier.py",
     'text=f"Render {render:.2f} px, Preview {preview:.2f} px"',
     'text=f"渲染 {render:.2f} 像素，预览 {preview:.2f} 像素"'),
]


def apply_post_rules():
    changed = 0
    for rel, old, new in POST_RULES:
        p = os.path.join(DST, rel)
        s = open(p, encoding="utf-8").read()
        n = s.count(old)
        if n:
            s = s.replace(old, new)
            open(p, "w", encoding="utf-8").write(s)
            changed += n
    return changed


if __name__ == "__main__":
    main()
