#!/usr/bin/env python3
"""盘点 Modifier List Fork 2.0.4 中人类可见的英文字符串，输出 inventory.json 与统计摘要。

不去改任何源码。风险标记是启发式的，最终需人工复核。
"""
import json
import os
import re
import sys
from collections import Counter, defaultdict

SRC = sys.argv[1] if len(sys.argv) > 1 else "/root/workspace/mlistf/src"
OUT_JSON = "/root/workspace/mlistf/audit/inventory.json"

IDNAME = re.compile(r"^[A-Z][A-Z0-9_]*$")          # 全大写标识符（枚举标识符/图标名）
HAS_CJK = re.compile(r"[\u4e00-\u9fff]")

# 类别 -> (正则, 取第几个分组)
PATTERNS = [
    ("bl_label",       re.compile(r"bl_label\s*=\s*['\"]([^'\"]+)['\"]")),
    ("bl_description", re.compile(r"bl_description\s*=\s*['\"]([^'\"]+)['\"]")),
    ("label_text",     re.compile(r"(?:label|prop)\s*\([^)]*?text\s*=\s*['\"]([^'\"]+)['\"]")),
    ("text_kw",        re.compile(r"\btext\s*=\s*['\"]([^'\"]+)['\"]")),
    ("prop_name",      re.compile(r"(?<![\w.])name\s*=\s*['\"]([^'\"]+)['\"]")),
    ("prop_desc",      re.compile(r"(?<![\w.])description\s*=\s*['\"]([^'\"]+)['\"]")),
    ("report",         re.compile(r"report\(\s*\{[^}]*\}\s*,\s*['\"]([^'\"]+)['\"]")),
    ("enum_triple",    re.compile(r"\(\s*['\"][A-Za-z0-9_]+['\"]\s*,\s*['\"]([^'\"]+)['\"]\s*,\s*['\"]([^'\"]*)['\"]")),
]

records = []
file_counter = Counter()
cat_counter = Counter()


def risk_flags(text, path, src, category):
    flags = []
    if HAS_CJK.search(text):
        flags.append("ALREADY_CJK")
    if IDNAME.match(text) or "_" in text and text.isupper():
        flags.append("NO_TRANSLATE_ID")
    if "{" in text:
        flags.append("FSTRING")
    if "[" in text or "]" in text:
        flags.append("BRACKET")
    if "\n" in text:
        flags.append("MULTILINE")
    # 是否被当作比较值/字典键/查找值
    esc = re.escape(text)
    if re.search(r"(==|!=)\s*['\"]%s['\"]" % esc, src) or re.search(r"['\"]%s['\"]\s*(==|!=)" % esc, src):
        flags.append("LOOKUP_COMPARE")
    if re.search(r"\.get\(\s*['\"]%s['\"]" % esc, src) or re.search(r"\[\s*['\"]%s['\"]\s*\]" % esc, src):
        flags.append("LOOKUP_KEY")
    if re.search(r"[^A-Za-z]%s\.(startswith|split|find|format)[^A-Za-z]" % esc, src):
        flags.append("CODE_INSPECTS_STRING")
    return flags


for root, dirs, files in os.walk(SRC):
    dirs[:] = [d for d in dirs if d not in ("__pycache__", ".git")]
    for fname in sorted(files):
        if not fname.endswith(".py"):
            continue
        path = os.path.join(root, fname)
        rel = os.path.relpath(path, SRC)
        src = open(path, encoding="utf-8", errors="replace").read()
        lines = src.splitlines()
        seen = set()
        for category, pat in PATTERNS:
            for m in pat.finditer(src):
                text = m.group(1).strip()
                if not text or not re.search(r"[A-Za-z]", text):
                    continue
                if not HAS_CJK.search(text) and re.match(r"^[\d.,:\s%\-]+$", text):
                    continue
                lineno = src.count("\n", 0, m.start()) + 1
                key = (rel, lineno, text)
                if key in seen:
                    continue
                seen.add(key)
                flags = risk_flags(text, rel, src, category)
                # enum 三元组的第三项（描述）如为空则跳过
                if category == "enum_triple" and text == "":
                    continue
                records.append({
                    "file": rel,
                    "line": lineno,
                    "category": category,
                    "text": text,
                    "translatable": not ({"NO_TRANSLATE_ID", "LOOKUP_KEY", "LOOKUP_COMPARE",
                                           "CODE_INSPECTS_STRING"} & set(flags)),
                    "risk": flags,
                })
                file_counter[rel] += 1
                cat_counter[category] += 1

records.sort(key=lambda r: (r["file"], r["line"]))
json.dump(records, open(OUT_JSON, "w", encoding="utf-8"), ensure_ascii=False, indent=1)

print("TOTAL", len(records))
print("按类别:", dict(cat_counter))
print("\n按文件 TOP15:")
for f, n in file_counter.most_common(15):
    print(f"  {n:4d}  {f}")
risky = [r for r in records if r["risk"]]
print("\n带风险标记:", len(risky))
rc = Counter(x for r in risky for x in r["risk"])
print("风险分布:", dict(rc))
print("\n不可翻译/高风险明细:")
for r in risky[:400]:
    if not r["translatable"]:
        print(f"  {r['file']}:{r['line']} [{','.join(r['risk'])}] {r['text'][:70]}")
