# Checklist for upstreaming (not a local deployment guide)

Goal: turn the locally verified Chinese translation into changes that can be merged into the official Querencia repositories. **Open an issue first to ask the maintainer** (`querencia-desktop/querencia`, in English or German; the project currently has 0 issues and no discussion/WeChat/Weblate). Confirm whether Chinese is accepted, whether per-component PRs are acceptable, and the maintainer's position on AI-assisted translation. The `querencia-files` CONTRIBUTING file explicitly forbids AI-authored commits; the other repos do not state this explicitly. Use a human identity for commits and review the translation manually.

## 1. Each component repository (15 repos with a POT)

- Add `po/zh_CN.po` (or the project's agreed `zh.po`; upstream should standardize on `zh_CN`), and add `zh_CN` to `po/LINGUAS`.
- `querencia-anmeldung` has no `.pot`: add `po/zh_CN.po` (or follow the upstream convention), and update `tests/sprache-texte.txt` with a Chinese column and, if needed, extend the expected text in `tests/uebersetzung-pruefen.sh`.
- Maintain with `werkzeug/i18n.py`:
  - Add Chinese to `HEADER_PLURALS`: `"zh_CN": "nplurals=1; plural=0;"` (needed by `i18n.py update`).
  - `python3 werkzeug/i18n.py pruefen` should PASS; note that `pruefen` checks placeholders, the number of `_` accelerators, trailing newlines, and whether the `.pot` is up to date.
  - `python3 werkzeug/i18n.py desktop` regenerates `.desktop` files (the default `Name=Tastenkürzel` / `Lautstärkeregler` in Kuerzel/Lautstaerke need separate handling: either add a msgid to `.desktop.in`, or special-case the generator; locally this was mapped manually in `desktop_map.json`).
- In each repo run `cargo test --locked` (many tests assert the catalogs are complete for de/en etc.), `cargo fmt/clippy`, isolated GUI tests (1024×768 and 1920×1080 screenshots, per each CONTRIBUTING) and update CHANGELOG.

## 2. Required code changes in `querencia-einstellungen`

File: `crates/querencia-einstellungen/src/sprache.rs`

1. **Language list filtering** (near `zeigen()`):
   ```rust
   .filter(|s| self.installiert.iter().any(|l| sprache_von(l) == s))
   ```
   `s` is the catalog directory name (e.g. `zh_CN`), while `sprache_von("zh_CN.UTF-8")` returns `zh`, so they do not match. Support region codes: compare base languages in the filter (`sprache_von(s) == sprache_von(l)`), or use directory name `zh` (not recommended: it diverges from standard Debian directory naming).
2. **`lang_fuer(sprache, formate, installiert)`**:
   - The current `format!("{s}_{}.UTF-8", s.to_ascii_uppercase())` produces `zh_ZH.UTF-8` for `zh` and `zh_CN_CN.UTF-8` for `zh_CN`.
   - Add an explicit mapping/rule: map both `zh` and `zh_CN` to `zh_CN.UTF-8` (or find a locale in `installiert` with the same base and a `_{LAND}` suffix, with at least a `zh`/`zh_CN` special case); add `lang_fuer("zh", ...)` and `lang_fuer("zh_CN", ...)` tests.
3. **`sprachname(code)`**: currently hardcodes `de/en/fr/es/it/nl`, while Chinese falls back to iso-codes. To follow the official style as requested (native name + current UI language name when different), add `"zh" => Some("中文")` to the `eigen` table in `sprache.rs`; in Chinese the Display Language list shows `Deutsch – 德语`, `English – 英语`, `Español – 西班牙语`, `Français – 法语`, `Italiano – 意大利语`, `中文`. The local patch also makes `sprachname()` read the Chinese names from the separate domain `iso_639-2-names` (see `patches/querencia-einstellungen-sprachname-zh.patch` and `mo/overrides/iso_639-2-names.po`), while `xkb::dgettext` uses the identity `iso_639-2`/`iso_3166-1` domains so that Formats and keyboard layouts keep their original English names. If upstream adopts the same preference, it should also separate the gettext domain for Display Language names from the one used for Formats/keyboard names. If upstream uses the standard `zh_CN` directory, `sprachname()` should also use the base language normalized by `sprache_von()`, or handle both `"zh" | "zh_CN"`.
4. The written `environment.d/zz-querencia-einstellungen.env`: after selecting Chinese, `LANGUAGE=zh_CN` (or `zh`) and `LANG=zh_CN.UTF-8` need to be consistent; install `language-pack-zh-hans` + `language-pack-gnome-zh-hans` for GTK/PAM text to be Chinese.

## 3. `labwc_seite.rs` sentence-splitting bug (recommended fix)

File: `crates/querencia-einstellungen/src/labwc_seite.rs` (in `laden()`):

```rust
let (kopf, rest) = hinweis
    .split_once(". ")
    .map_or((hinweis.as_str(), ""), |(a, b)| (a, b));
self.hinweis.set_markup(&format!(
    "<b>{}.</b> {}",
    glib::markup_escape_text(kopf.trim_end_matches('.')),
    glib::markup_escape_text(rest)
));
```

Chinese translations end with `。`, so `split_once(". ")` fails; `kopf` still contains `。`, and the appended `.` renders as `。.`. Suggested fix: split on Unicode sentence-ending punctuation (`.!?。！？`, followed by a space or directly), and only append `.` when `kopf` does not already end with sentence-ending punctuation (or preserve the original punctuation). Local workaround: 9 settings-page sentences use ASCII `. ` as the first-sentence boundary (see special exceptions in `docs/GLOSSARY.md`); after the upstream fix they can all be changed back to `。 ` and rebuilt/redeployed with `$OPS build && $OPS deploy`.

## 4. Packaging / ISO

- `querencia-packaging/common/querencia.mk`'s `mo_install` automatically installs `/usr/share/locale/<lang>/LC_MESSAGES/<domain>.mo` according to `po/LINGUAS`; no logic change is needed. `querencia-anmeldung/debian/rules` installs `po/*.po`.
- The ISO/Calamares language list and disk image need `language-pack-zh-hans` + `language-pack-gnome-zh-hans` (and base); the website/manual (`querencia-doku` currently has only de/en sources) is separate work and does not block the UI.
- After installation, `language-pack-*` installs to `/usr/share/locale-langpack/zh_CN` and `iso-codes` to `/usr/share/locale/zh_CN`; upstream using standard `zh_CN` directories will not need the 388 local symlinks.

## 5. Review and quality

- The current translations come from AI translation on 2026-12-15 plus two rounds of independent review (3,066 entries total; `tm.json`/`zh.po` are authoritative); before formal submission they need native-speaker review:
  - consistent terminology (`docs/GLOSSARY.md`);
  - whether `(_X)` accelerators conflict in their original menus/dialogs (`kuerzel` physical key caps were changed back to English; other menus follow the source letter and theoretically retain English uniqueness);
  - whether long Chinese text is truncated at 1024×768 / 1920×1080 (the About window title `关于 Querencia Termi…` is already known to be long; that is a layout issue);
  - do not accidentally merge `Alpha 版——尚未面向日常使用发布。` or `报告错误`/`报告问题`, which differ in the source text.
- Suggested submission: small per-component PRs; each PR runs the project's CONTRIBUTING checks for build/fmt/clippy/test and isolated GUI screenshots; `querencia-anmeldung` additionally needs Chinese support in `tests/uebersetzung-pruefen.sh` and `sprache-probe.sh`.
- Optional UI fix (not translation): the single-item `PopoverMenu` on the panel context menu ("添加到面板…") has a minimum content height of about 46px under GTK 4.24, leaving about 24px of blank space in the menu frame; check `GtkScrolledWindow`/theme minimum height or report it upstream.
