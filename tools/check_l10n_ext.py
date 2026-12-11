#!/usr/bin/env python3
"""Blender 插件汉化验收脚本（通用版）。

用法:
    python3 check_l10n.py <原始插件目录> <汉化插件目录> [--ext .py]

检查:
  A. AST 结构一致：除字符串常量外，代码/标识符/数值/运算符必须与原文一致。
  B. 逻辑关键字符串不变：icon、operator idname、prop 属性名、Enum 标识符、bl_idname、比较用字符串。
  C. f-string 中的 '?' 标记前缀保持。
  D. 注释逐字不变。
  E. UI 字符串残留英文扫描（name/description/text/bl_label/bl_description/Enum 显示名/警告文案/report）。
  F. 若存在 blender_manifest.toml：非翻译字段（id/version/tags/license 等）不变。

退出码: 0=PASS, 1=FAIL（问题或残留英文）。
"""
import argparse
import ast
import re
import sys
import tokenize
import tomllib
from pathlib import Path

CJK = re.compile(r'[\u3400-\u9fff\uf900-\ufaff]')
ALLOWED_EN = {
    'HeadsUp', 'GPU', 'CPU', 'ON', 'OFF', 'REC', 'UV', 'UVs', 'Cycles', 'EEVEE',
    'FFMPEG', 'AVI_RAW', 'AVI_JPEG', 'Blender', '3D', 'X', 'Y', 'Z', 'px',
    'Non-Color', 'n', 'd', 'samples', 'HUD', 'Alt+B', 'Ctrl+A', 'Shift', 'Ctrl',
}
TRANSLATABLE_MANIFEST_KEYS = {'name', 'tagline'}


def walk_pairs(a, b, path, problems, changes):
    """递归比对两棵 AST；字符串常量允许变化，其余必须一致。"""
    if type(a) is not type(b):
        problems.append(f'{path}: 节点类型不同 {type(a).__name__} != {type(b).__name__}')
        return
    if isinstance(a, ast.JoinedStr):
        fa = [v for v in a.values if isinstance(v, ast.FormattedValue)]
        fb = [v for v in b.values if isinstance(v, ast.FormattedValue)]
        if len(fa) != len(fb):
            problems.append(f'{path}: f-string 表达式数量不同 {len(fa)} != {len(fb)}')
            return
        for i, (x, y) in enumerate(zip(fa, fb)):
            walk_pairs(x, y, f'{path}[fstring{i}]', problems, changes)
        return
    if isinstance(a, ast.Constant):
        if isinstance(a.value, str):
            changes.append((path, a.value, b.value))
        elif a.value != b.value:
            problems.append(f'{path}: 常量被改 {a.value!r} -> {b.value!r}')
        return
    if isinstance(a, ast.AST):
        for field in a._fields:
            if field == 'ctx':
                continue
            walk_pairs(getattr(a, field), getattr(b, field), f'{path}.{field}', problems, changes)
        return
    if isinstance(a, list):
        if len(a) != len(b):
            problems.append(f'{path}: 列表长度不同 {len(a)} != {len(b)}')
            return
        for i, (x, y) in enumerate(zip(a, b)):
            walk_pairs(x, y, f'{path}[{i}]', problems, changes)
        return
    if a != b:
        problems.append(f'{path}: 非字符串值被改 {a!r} -> {b!r}')


def call_name(call):
    func = call.func
    if isinstance(func, ast.Attribute):
        return func.attr
    if isinstance(func, ast.Name):
        return func.id
    return None


def collect_critical(tree):
    data = {'icon': [], 'operator': [], 'prop': [], 'enum_id': [], 'compare': [], 'bl_idname': []}
    for node in ast.walk(tree):
        if isinstance(node, ast.Call):
            name = call_name(node)
            for kw in node.keywords:
                if kw.arg == 'icon' and isinstance(kw.value, ast.Constant) and isinstance(kw.value.value, str):
                    data['icon'].append(kw.value.value)
            if name == 'operator' and node.args and isinstance(node.args[0], ast.Constant):
                value = node.args[0].value
                if isinstance(value, str) and value:
                    data['operator'].append(value)
            if name == 'prop' and len(node.args) >= 2 and isinstance(node.args[1], ast.Constant):
                value = node.args[1].value
                if isinstance(value, str) and value:
                    data['prop'].append(value)
            for kw in node.keywords:
                if kw.arg == 'items' and isinstance(kw.value, ast.List):
                    for elt in kw.value.elts:
                        if isinstance(elt, ast.Tuple) and elt.elts and isinstance(elt.elts[0], ast.Constant):
                            value = elt.elts[0].value
                            if isinstance(value, str):
                                data['enum_id'].append(value)
        if isinstance(node, ast.Assign):
            for target in node.targets:
                if isinstance(target, ast.Attribute) and target.attr == 'bl_idname' \
                        and isinstance(node.value, ast.Constant) and isinstance(node.value.value, str):
                    data['bl_idname'].append(node.value.value)
        if isinstance(node, ast.Compare) and isinstance(node.comparators[0], ast.Constant) \
                and isinstance(node.comparators[0].value, str):
            data['compare'].append(node.comparators[0].value)
    return data


def check_critical(orig_tree, zh_tree, problems):
    orig, zh = collect_critical(orig_tree), collect_critical(zh_tree)
    for key in ('icon', 'operator', 'prop', 'enum_id', 'bl_idname'):
        for x, y in zip(orig[key], zh[key]):
            if x != y:
                problems.append(f'关键字符串[{key}]被改: {x!r} -> {y!r}')
                break
        if len(orig[key]) != len(zh[key]):
            problems.append(f'关键字符串[{key}]数量不同: {len(orig[key])} != {len(zh[key])}')
    missing_compare = []
    for value in set(orig['compare']):
        if zh['compare'].count(value) < orig['compare'].count(value):
            missing_compare.append(value)
    if missing_compare:
        problems.append(f'比较用字符串丢失/减少: {sorted(missing_compare)}')


def check_markers(orig_tree, zh_tree, problems):
    def joined(tree):
        return [n for n in ast.walk(tree) if isinstance(n, ast.JoinedStr)]

    for a, b in zip(joined(orig_tree), joined(zh_tree)):
        consts_a = [v.value for v in a.values if isinstance(v, ast.Constant) and isinstance(v.value, str)]
        consts_b = [v.value for v in b.values if isinstance(v, ast.Constant) and isinstance(v.value, str)]
        if consts_a and consts_a[0].startswith('?') and not (consts_b and consts_b[0].startswith('?')):
            problems.append(f"'?' 标记前缀丢失: {consts_a[0]!r} -> {consts_b[:1]}")


def check_comments(orig_path, zh_path, problems):
    def comments(path):
        out = []
        with open(path, encoding='utf-8') as handle:
            for token in tokenize.generate_tokens(handle.readline):
                if token.type == tokenize.COMMENT:
                    out.append(token.string)
        return out

    a, b = comments(orig_path), comments(zh_path)
    if a != b:
        for x, y in zip(a, b):
            if x != y:
                problems.append(f'注释被改: {x!r} -> {y!r}')
                break
        if len(a) != len(b):
            problems.append(f'注释数量不同: {len(a)} != {len(b)}')


def collect_ui_strings(tree):
    out = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Call):
            for kw in node.keywords:
                if kw.arg in ('name', 'description', 'text', 'bl_label', 'bl_description') \
                        and isinstance(kw.value, ast.Constant) and isinstance(kw.value.value, str) \
                        and kw.value.value.strip():
                    out.append((kw.arg, kw.value.value, node.lineno))
                if kw.arg == 'items' and isinstance(kw.value, ast.List):
                    for elt in kw.value.elts:
                        if isinstance(elt, ast.Tuple):
                            for value in elt.elts[1:3]:
                                if isinstance(value, ast.Constant) and isinstance(value.value, str) \
                                        and value.value.strip():
                                    out.append(('enum', value.value, node.lineno))
            name = call_name(node)
            if name == 'label':
                for arg in node.args:
                    if isinstance(arg, ast.Constant) and isinstance(arg.value, str) and arg.value.strip():
                        out.append(('label', arg.value, node.lineno))
            if name == 'append' and isinstance(node.func, ast.Attribute):
                base = ast.unparse(node.func.value)
                if 'warn' in base.lower():
                    for arg in node.args:
                        if isinstance(arg, ast.Constant):
                            value = arg.value
                        elif isinstance(arg, ast.JoinedStr):
                            value = ''.join(v.value for v in arg.values
                                            if isinstance(v, ast.Constant) and isinstance(v.value, str))
                        else:
                            continue
                        if isinstance(value, str) and value.strip():
                            out.append(('warning', value, node.lineno))
            if name == 'report':
                for arg in node.args:
                    for sub in ast.walk(arg) if isinstance(arg, ast.AST) else []:
                        if isinstance(sub, ast.Constant) and isinstance(sub.value, str) and len(sub.value) > 8:
                            out.append(('report', sub.value, node.lineno))
        if isinstance(node, ast.Assign):
            for target in node.targets:
                text = ast.unparse(target)
                if text in ('warning_text', 'file_version_text', 'reminder_text', 'warning_message') \
                        and isinstance(node.value, ast.Constant) and isinstance(node.value.value, str):
                    out.append((text, node.value.value, node.lineno))
    return out


def english_leftovers(tree):
    bad = []
    for kind, text, line in collect_ui_strings(tree):
        if not text.strip() or CJK.search(text):
            continue
        if text in EXTRA_EXEMPT:
            continue
        words = [w for w in re.findall(r'[A-Za-z]{2,}', text) if w not in ALLOWED_EN]
        if not words:
            continue
        if text.strip().startswith('HeadsUp'):
            words = [w for w in re.findall(r'[A-Za-z]{2,}', text.strip()[len('HeadsUp'):]) if w not in ALLOWED_EN]
            if not words:
                continue
        bad.append((kind, text, line, words))
    return bad


def check_manifest(orig_dir, zh_dir, problems):
    orig_path, zh_path = orig_dir / 'blender_manifest.toml', zh_dir / 'blender_manifest.toml'
    if not orig_path.exists() and not zh_path.exists():
        return
    if not orig_path.exists() or not zh_path.exists():
        problems.append('blender_manifest.toml 只存在于一侧')
        return
    try:
        orig = tomllib.loads(orig_path.read_text(encoding='utf-8'))
        zh = tomllib.loads(zh_path.read_text(encoding='utf-8'))
    except Exception as error:
        problems.append(f'blender_manifest.toml 解析失败: {error}')
        return

    for key, value in orig.items():
        if key in TRANSLATABLE_MANIFEST_KEYS or key == 'permissions':
            continue
        if key not in zh:
            problems.append(f'manifest 字段丢失: {key}')
        elif zh[key] != value:
            problems.append(f'manifest 字段被改: {key}: {value!r} -> {zh[key]!r}')

    for key, value in orig.get('permissions', {}).items():
        if key not in zh.get('permissions', {}):
            problems.append(f'manifest 权限字段丢失: {key}')
    for key in zh:
        if key not in orig and key not in ('schema_version',):
            problems.append(f'manifest 新增字段: {key}')


EXTRA_EXEMPT = {
    'OBJECT_MT_ml_add_modifier_menu',
    'Vertex_Group',
    'Edge_Group',
    'Face_Group',
    'Lambda：',
    '3D View',
    'Property Editor',
    'Edit Mesh',
}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('orig_dir')
    parser.add_argument('zh_dir')
    parser.add_argument('--ext', default='.py', help='要检查的文件后缀，默认 .py')
    args = parser.parse_args()

    orig_dir, zh_dir = Path(args.orig_dir), Path(args.zh_dir)
    if not orig_dir.is_dir() or not zh_dir.is_dir():
        print(f'目录不存在: {orig_dir} 或 {zh_dir}')
        return 1

    files = sorted(path.relative_to(orig_dir) for path in orig_dir.rglob(f'*{args.ext}'))
    total_problems = total_changes = 0
    for relative in files:
        orig_path, zh_path = orig_dir / relative, zh_dir / relative
        if not zh_path.exists():
            print(f'[缺失] {relative}')
            total_problems += 1
            continue
        try:
            orig_tree = ast.parse(orig_path.read_text(encoding='utf-8'))
            zh_tree = ast.parse(zh_path.read_text(encoding='utf-8'))
        except SyntaxError as error:
            print(f'[语法错误] {relative}: {error}')
            total_problems += 1
            continue

        problems, changes = [], []
        walk_pairs(orig_tree, zh_tree, str(relative), problems, changes)
        check_critical(orig_tree, zh_tree, problems)
        check_markers(orig_tree, zh_tree, problems)
        check_comments(orig_path, zh_path, problems)
        leftovers = english_leftovers(zh_tree)

        print(f'== {relative}: 字符串变化 {len(changes)} 处，问题 {len(problems)} 处，疑似残留英文 {len(leftovers)} 处')
        for problem in problems[:15]:
            print('  [问题]', problem)
        for kind, text, line, words in leftovers[:30]:
            print(f'  [残留] L{line} {kind}: {text[:90]!r} -> {words}')
        total_problems += len(problems) + len(leftovers)
        total_changes += len(changes)

    manifest_problems = []
    check_manifest(orig_dir, zh_dir, manifest_problems)
    for problem in manifest_problems:
        print('  [manifest]', problem)
    total_problems += len(manifest_problems)

    status = 'PASS' if total_problems == 0 else 'FAIL'
    print(f'RESULT: {status} 变化{total_changes}处 问题{total_problems}处')
    return 0 if status == 'PASS' else 1


if __name__ == '__main__':
    sys.exit(main())
