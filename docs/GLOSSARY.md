# Glossary and Chinese style

> Whenever a term or style rule changes, update this file. `validate.py` only enforces hard rules; meaning and naturalness are checked during review.

## Hard rules (enforced by scripts)

1. Keep placeholders such as `{name}`, `{n}`, `{percent}` exactly as-is, with the same names and count; do not translate inside placeholders.
2. Accelerators:
   - Source single `_X` → translation `中文(_X)` (e.g. `_Open` → `打开(_O)`; `Save _As…` → `另存为(_A)…`; `_Report a Bug` → `报告错误(_R)`).
   - Never put `_` before or inside Chinese characters (no `_打开`, `作_为`); never use `_` outside `中文(_X)`.
   - Key combinations and physical key caps stay in English: `Ctrl`, `Alt`, `Shift`, `Super`, `Esc`, `Enter`, `Delete`, `Insert`, `Print`, `Space`, `Backspace`, `Home`, `End`, `Page Up`, `Page Down`, `Menu`, `F1`…, `INS`, `OVR`; combinations such as `Shift+Delete`, `Alt+Home`, `Ctrl+Page Up`, `Enter / =`, `Menu / Shift+F10`.
   - Descriptive key names that are not literal key caps are still translated: `Middle mouse button` → `鼠标中键`; `Volume Up key` → `音量加键`.
3. URLs (`http(s)://`) stay completely unchanged (do not rewrite to `/zh/`).
4. Pure format/symbol entries without ASCII letters stay as-is: `.`, `,`, `%Y-%m-%d %H:%M`, `+ - * / %`, `← / →`, `0 … 9 / ,`, `% _CPU` (note: `% _CPU` contains an underscore but is a format string, not an accelerator).
5. Keyword lists (e.g. `Image;Picture;Photo;Viewer;`) translate the words but keep ASCII `;` separators and a trailing `;`; do not use `；`.
6. Preserve leading/trailing spaces and trailing newlines; use `…` for ellipsis without a space before the Chinese ellipsis; keep spaces in ranges like `Alt+1 … Alt+9`.
7. Do not translate product names/technical identifiers: Querencia, Querencia Desktop, Querencia Dateien, Querencia Editor, Querencia Terminal, Querencia Software, Querencia Archiv, Querencia Bilder, Querencia Dokumente, Schnatter, Firefox, WhatsApp, GTK, GNOME, labwc, PackageKit, NVIDIA, PDF, GPL, MIT, PID, CPU, GPU, URI, UTF-8, CSS, opengl, nvidia, nouveau, amd, intel, etc.
8. Non-translatable literals: `GPL-3.0-or-later`, `GTK 4.22.4`, `Querencia Desktop contributors`, command lines/paths/environment variables/XML tags stay as-is.
9. Plurals: Chinese has one form; use a general singular/plural phrasing in `msgstr[0]`; keep `{n}` if present in the source.
10. **Language / country / region name style**: The settings page "Display Language" follows the official `sprachname()` style ("native name – UI language name" when different). In the Chinese UI it shows `Deutsch – 德语`, `English – 英语`, `Español – 西班牙语`, `Français – 法语`, `Italiano – 意大利语`, `中文`. Language, country and format names in the "Formats" list and keyboard layout list stay in their original English form, e.g. `Chinese (China)`, `English (United States)`, `German`, `English (US)`, `English (US) – labwc 默认`; the Chinese layout appears as `Chinese` (these lists are intentionally not translated per the project preference). Corresponding `querencia-einstellungen` keyboard entries `US`, `UK`, `Germany`, `Austria`, `Switzerland`, `France`, and the search hint example names `German、Switzerland、Dvorak` keep their original form. Local implementation: identity overrides in `mo/overrides/iso_639-2.mo` and `iso_3166-1.mo` keep Formats/keyboard layouts in English; `mo/overrides/iso_639-2-names.mo` supplies the Chinese names for Display Language; the VM settings binary applies `patches/querencia-einstellungen-sprachname-zh.patch` (`sprachname()` adds `"zh" => Some("中文")` and uses the `iso_639-2-names` domain). If upstream adopts the same mixed style, Display Language names and Formats/keyboard names need separate gettext domains as in the patch.

## Consistent wording

- Use **您** as the second-person pronoun (not “你”).
- No space before an ellipsis: `正在处理…`, `“添加到面板…”`, `安装 ubuntu-drivers-common…`; ranges like `Alt+1 … Alt+9` are the exception.
- Punctuation: use Chinese `。，、：；！？`; Chinese quotes `“ ”` without extra spaces; full-width parentheses `（）`, except technical placeholders such as `(SSID)` that follow the source's half-width form.
- Alpha/Beta wording: `Alpha – not released for everyday use.` → `Alpha 版——尚未面向日常使用发布。`; `Beta …` → `测试版——尚未……`.
- `_Report a Bug` → `报告错误(_R)`; `Report a Problem` / `_Report a Problem` → `报告问题` (preserve the source difference: Bug=错误, Problem=问题).
- `Lock Screen` → `锁定屏幕`; `Quit` → `退出`; `Close` → `关闭`; `Save` → `保存`; `Save As…` → `另存为…`; `Apply` → `应用`; `OK` → `确定`; `Cancel` → `取消`.
- `File` 文件; `Folder` 文件夹; `Directory` 目录; `Trash` 回收站; `Move to Trash` 移到回收站; `Empty Trash` 清空回收站.
- `Settings` 设置; `Preferences` 首选项; `Properties` 属性; `Default Applications` 默认应用程序; `Language and Region` 语言和地区.
- `Workspace(s)` 工作区; `Panel` 面板; `Desktop` 桌面; `Notification Area` 通知区域; `System Monitor` 系统监视器.
- `Archive` 归档; `Archive Manager` 归档管理器; `Extract` 解压; `Compress` 压缩; `Compression` 压缩格式.
- `Read-only` 只读; `Hidden` 隐藏; `Show Hidden Files` 显示隐藏文件.
- `Search` 搜索; `Find` 查找; `Replace` 替换; `Go to` 转到; `Recent Documents` 最近文档.
- `Localized name of days/months`: source `Yesterday, %H:%M` → `昨天 %H:%M` (no ASCII comma).
- `Querencia Settings` → `Querencia 设置`; `About Querencia` → `关于 Querencia`; `Online Help` → `在线帮助`.
- `Background` 背景图片 (settings sidebar); `Window Design` 窗口样式; `Fonts` 字体; `Keyboard` 键盘; `Mouse` 鼠标; `Screen` 屏幕; `Drivers` 驱动; `Additional Drivers` 附加驱动.

## Special exceptions (local workaround for a current program bug)

`querencia-einstellungen`'s `labwc_seite.rs` uses `split_once(". ")` to bold the first sentence and then always appends `.` before `<b>`; if a Chinese translation ends with `。 `, it renders as `。.`. Locally the following 9 translations use **ASCII period + space `. ` as the first-sentence boundary** (for single sentences, drop the final punctuation so the program appends `.`):

- `Icons, theme, color scheme and pointer take effect immediately …` (2 entries)
- `Changes take effect immediately after “Apply” (labwc reloads its configuration).`
- `Effective from the next login. The running session does not read the user copy …`
- `No Querencia default for labwc was found, labwc’s built-in values are shown. …`
- `Effective from the next login. There is no user copy yet, Querencia’s default is shown; …`
- `The program fonts take effect immediately …` (2 entries)
- `Effective from the next login. Programs receive language and formats …`

**Do not change these `. ` back to `。 `** unless upstream `labwc_seite.rs` has been fixed to split on Unicode punctuation and avoid appending a duplicate period. After the upstream fix, change them all back to full-width full stops and re-run `$OPS build`.

## Translation/review style

- Keep menu items short (2–6 Chinese characters); buttons use common verb-object phrases; descriptive sentences should read naturally, avoiding word-for-word literal translation.
- Do not introduce information absent from the source or omit key conditions; when unsure, read the German comments in `comments` and the `ctxt` context.
- Keep the same English msgid consistent across components (`ops.sh build` updates `tm.json` but does not automatically overwrite each `zh.po`; search globally for duplicates during review).
- Be cautious with machine-polished text: prioritize accuracy, comprehensibility and GNOME/Windows Chinese conventions.
