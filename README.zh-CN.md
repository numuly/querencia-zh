# Querencia Desktop — 简体中文翻译

<p align="center"><a href="README.zh-CN.md">简体中文</a> | <a href="README.md">English</a></p>

Querencia Desktop（Alpha 3.6）的非官方简体中文翻译工作区，包含全部 23 个 catalog、3,066 条 GNU gettext 译文，并已在测试 VM 中完成界面验收。与 Querencia 项目维护者无隶属关系。

## 状态

- 23 个 catalog / 16 个上游仓库 / 3,066 条词条；`./scripts/ops.sh validate`：`errors=0 warnings=0`。
- 显示语言按官方中文界面风格显示 `Deutsch – 德语`、`English – 英语`、`Español – 西班牙语`、`Français – 法语`、`Italiano – 意大利语`、`中文`；格式与键盘布局名称保持英文原名。
- 译文按对应上游组件的同一许可（GPL-3.0-or-later）提供，详见 [NOTICE.md](NOTICE.md)。

## 目录

| 路径 | 说明 |
|---|---|
| `po/` | 上游 PO/POT 与权威译文 `zh.po` |
| `mo/` | 编译后的 `.mo` 与 `overrides/` |
| `manifest.json` / `tm.json` | 节点信息与翻译记忆 |
| `export/` | 可提交上游的 `zh_CN.po` 与说明 |
| `patches/` | 上游源码本地补丁 |
| `docs/` | [上游落地清单](docs/UPSTREAM.md) · [术语表](docs/GLOSSARY.md) · [验收清单](docs/TESTING.md) |
| `evidence/screenshots/` | 界面验收截图 |

## 命令

```sh
./scripts/ops.sh validate
./scripts/ops.sh status
./scripts/ops.sh export
```

构建与部署命令见 `scripts/ops.sh --help`。
