# Modifier List 修改器列表 · 简体中文汉化版

Blender 插件 [Modifier List](https://github.com/Dangry98/Modifier_List_Fork)（Modifier List Fork）**2.0.4** 的简体中文汉化版本，并回移植了官方后续已修复的 bug、补上了 Blender 5.0+ 的「新版几何节点资产修改器」菜单。

- 适用 Blender：**4.2 及以上**（中文名/新版资产菜单等特性在 5.0+ 生效）
- 许可证：GPL-3.0-or-later（与上游一致，见 `LICENSE`）

## 安装

1. Blender → 编辑 → 偏好设置 → **扩展** → 右上角下拉菜单 → **从磁盘安装…**
2. 选择 `dist/modifier-list-fork-2.0.4-zh_CN.zip`，安装后启用
3. 重启 Blender

> 安装前请先卸载/禁用旧的英文版，避免两份同时启用导致快捷键冲突。

## 仓库结构

| 路径 | 说明 |
| --- | --- |
| `src/` | 汉化版插件源码（`blender_manifest.toml` 在根，可直接打包/开发） |
| `dist/` | 打包好的安装包 `modifier-list-fork-2.0.4-zh_CN.zip` |
| `docs/` | 汉化说明：装好后该检查哪些地方、已知限制 |
| `tools/` | 汉化与审计工具：字符串抽取、译文应用、验收脚本、术语表、审计报告 |
| `CHANGELOG.md` | 相对官方原版改了什么 |

## 已做的改动

- 全量简体中文汉化（约 650 处 UI 文本与提示）
- 修改器显示名中文化（采用 Blender 官方 zh_HANS 译名），并兼容旧的英文收藏夹配置
- 修复（回移植官方后续提交）：烘焙静默失败、弹窗快捷键重启丢失、无上下文搜索报错、跨版本偏好导致启用失败、配置目录不存在时保存失败、收藏夹空槽报错
- 新增：Blender 5.0+ 添加菜单里的 essentials 资产修改器入口（新版阵列等），内置旧版标注「（旧版）」

## 复现汉化流程

```bash
# 1. 准备英文基线（含 bug 修复）后重新抽取字符串
python3 tools/collect_strings.py <英文基线目录> tools/strings_work.json
# 2. 生成汉化版
python3 tools/apply_translations.py
# 3. 验收
python3 tools/check_l10n_ext.py <英文基线目录> <汉化目录>
python3 tools/verify_no_code_strings.py
```

## 致谢

原始插件作者：Antti Tikka、Draise、Dan-Gry；本仓库仅做简体中文汉化与少量修复，版权归原作者，遵循 GPL-3.0-or-later。
