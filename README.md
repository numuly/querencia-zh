# Querencia Desktop — Simplified Chinese translation

<p align="center"><a href="README.md">English</a> | <a href="README.zh-CN.md">简体中文</a></p>

An unofficial Simplified Chinese translation workspace for Querencia Desktop (Alpha 3.6): all 23 catalogs and 3,066 GNU gettext entries, verified in the test VM. Not affiliated with the Querencia project maintainers.

## Status

- 23 catalogs / 16 upstream repositories / 3,066 entries; `./scripts/ops.sh validate`: `errors=0 warnings=0`.
- Display Language follows the official Chinese UI style: `Deutsch – 德语`, `English – 英语`, `Español – 西班牙语`, `Français – 法语`, `Italiano – 意大利语`, `中文`; Formats and keyboard layout names stay in English.
- Translations are provided under the same license as the corresponding upstream components (GPL-3.0-or-later); see [NOTICE.md](NOTICE.md).

## Layout

| Path | Description |
|---|---|
| `po/` | Upstream PO/POT files and authoritative `zh.po` translations |
| `mo/` | Compiled `.mo` catalogs and `overrides/` |
| `manifest.json` / `tm.json` | Node metadata and translation memory |
| `export/` | Upstream-ready `zh_CN.po` files and notes |
| `patches/` | Local patch for upstream source |
| `docs/` | [Upstream checklist](docs/UPSTREAM.md) · [Glossary](docs/GLOSSARY.md) · [Testing](docs/TESTING.md) |
| `evidence/screenshots/` | UI acceptance screenshots |

## Commands

```sh
./scripts/ops.sh validate
./scripts/ops.sh status
./scripts/ops.sh export
```

See `scripts/ops.sh --help` for build and deploy commands.
