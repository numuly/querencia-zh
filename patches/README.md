# Local upstream patch

## `querencia-einstellungen-sprachname-zh.patch`

- Upstream repository: `querencia-desktop/querencia-einstellungen`
- Base commit: `60e5230005d3216338454bf2a0a6e02aa237a998`
- Change: `crates/querencia-einstellungen/src/sprache.rs`, in `sprachname()`:
  1. Add `"zh" => Some("中文")` to the `eigen` table;
  2. Read UI-language names from the `iso_639-2-names` gettext domain (falling back to the English msgid).
- Purpose: follow the official Display Language style (`native name – current UI language name` when different). In the Chinese UI this shows `Deutsch – 德语`, `English – 英语`, `Español – 西班牙语`, `Français – 法语`, `Italiano – 意大利语`, `中文`. At the same time, the English identity overrides in `mo/overrides/iso_639-2.mo` / `iso_3166-1.mo` keep language/country/format names in the Formats list and keyboard layout picker in their original English form (`Chinese (China)`, `Chinese`, `German`, etc.).
- Local VM: `/usr/bin/querencia-einstellungen` was replaced with the patched build (stripped, sha256 `a4a5b67b4edae55ce596f02b55a2cced2360484ef08e0c9c9e99fe115448a9d4`); the original binary is backed up in the VM at `/var/lib/querencia-zh/querencia-einstellungen.orig`.

Rebuilding and deploying (the host needs GTK 4 development libraries and cargo):

```sh
git clone https://github.com/querencia-desktop/querencia-einstellungen.git
cd querencia-einstellungen
git checkout 60e5230005d3216338454bf2a0a6e02aa237a998
# querencia-software-paketkit (tag paketkit/0.1.0) must be in the adjacent directory
patch -p1 < /root/querencia-zh/patches/querencia-einstellungen-sprachname-zh.patch
cargo build --release -p querencia-einstellungen
strip target/release/querencia-einstellungen
QUERENCIA_EINSTELLUNGEN_BIN=$PWD/target/release/querencia-einstellungen \
  /root/querencia-zh/scripts/ops.sh deploy
```

The Chinese Display Language name data lives in `mo/overrides/iso_639-2-names.po` (compiled to a `.mo` of the same name, which the deploy script installs into the VM). After editing it, run `msgfmt --check -o mo/overrides/iso_639-2-names.mo mo/overrides/iso_639-2-names.po` and deploy again.

For upstream adoption, the standard `zh_CN` directory name still needs to be handled: the current `sprache.rs` `kataloge()` / `sprachname()` match on directory name and alpha-2 code; look up using the normalized `sprache_von()` result. See [`docs/UPSTREAM.md`](../docs/UPSTREAM.md).
