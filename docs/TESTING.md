# GUI acceptance checklist

After every translation change or deployment, at least run a smoke test; for major releases, walk through the full checklist below and archive screenshots to `/root/querencia-zh/evidence/screenshots/`.

## 0. General checks

```sh
cd /root/querencia-zh
./scripts/ops.sh validate
./scripts/ops.sh build
./scripts/ops.sh deploy     # reboots the VM
virsh domstate ubuntu25.10
```
Start a SPICE viewer:
```sh
Xvfb :99 -screen 0 1400x900x24 &
DISPLAY=:99 virt-viewer --connect qemu:///system --wait ubuntu25.10 &
```
Login: click Login / enter the password (test password in local `state/private.md`, not committed to the repository). If the lock screen appears automatically, click once, clear the input field (Ctrl+A/Backspace), then enter the password.

## 1. Login and desktop

- [ ] Greeter: user / session / password / Log In / Cancel / Restart / Shut Down; Chinese date/time format
- [ ] Desktop: Applications / Places / System menus; Computer / Home / Trash; clock; Places menu
- [ ] Lock screen: date, enter password and press Enter, wrong-password message
- [ ] Session dialog (System → Shut Down…): Cancel / Restart / Shut Down

## 2. All 15 settings pages (click each page + screenshot)

Appearance, Background, Desktop Icons, Window Design, Fonts, Panels, Keyboard, Mouse, Screen, Workspaces, Default Applications, Network, Language and Region, Drivers, About Querencia.

Key checks:
- [ ] No `。.` or doubled punctuation in the explanatory sentence at the top (the 9 `labwc_seite` workaround sentences are expected to look normal)
- [ ] "Language and Region": Display Language follows the official `sprachname()` style (in the Chinese UI: `Deutsch – 德语`, `English – 英语`, `Español – 西班牙语`, `Français – 法语`, `Italiano – 意大利语`, `中文`); format names stay in English (`Chinese (China)`, `English (United States)`, etc.); `中文` is selected; after switching English – 英语 → Apply → 中文 → Apply and logging in again, Chinese remains active
- [ ] "Keyboard": language and country names in the current layout/layout picker stay in English (`English (US)`, `German`, `Chinese`, etc.) and are not translated to “英语/德语/美国”; search examples `German、Switzerland、Dvorak` work, and searching `Chinese` shows `Chinese` as the first item
- [ ] "About Querencia": system/compositor/desktop/GTK/license/website/online help/report a problem/version
- [ ] Long text in Default Applications, Drivers, Workspaces etc. is not truncated

## 3. All applications and multi-level submenus

- [ ] **Applications › Accessories** (Find Files, Archive Manager, Calculator, Keyboard Shortcuts, Screenshot, Notification Center, Text Editor, Files, Terminal)
- [ ] **Applications › Graphics › Image Viewer**
- [ ] **Applications › Office › Document Viewer**
- [ ] **Applications › Internet** (empty is fine)
- [ ] **Applications › System Tools › System Monitor**
- [ ] **System › Preferences** (Settings, Volume Control); **System › Administration** (Drivers, Software)
- [ ] Files: File / Edit / View / Go / Bookmarks / Help + context menus
  - [ ] File → New Document → No templates installed / Empty file
  - [ ] View → Sort Items → By Name / By Size / By Type / By Modification Date / Reverse Order
  - [ ] Help → Online Help / Report a Bug / About; About dialog
- [ ] Document Viewer: File → Open Recent → No recent documents; other menus; About
- [ ] System Monitor: Monitor / Edit / View / Help; View → Update Interval (1/2/3/5/10 seconds); View → Columns (User/PID/% CPU/Memory/Nice/Status); About
- [ ] Text Editor: all menus (including View/Search/Document) → About; CTRL+O GTK file dialog in Chinese
- [ ] Terminal: all menus (File/Edit/View/Tabs/Help) → About; keyboard shortcuts window
- [ ] Image Viewer: Image/Edit/View/Go/Help menus → About; key names Left/Right/Home/End stay in English
- [ ] Archive Manager: Archive/Edit/View/Help → About ("Delete" key cap stays in English)
- [ ] Calculator: Calculator/Help → About
- [ ] Find Files: choose more options, Help window (Online Help/Report a Bug/About/Close), About
- [ ] Screenshot: selection UI + editor (File/Edit/Tools/View; Tools/Color/Line Width menus)
- [ ] Notification Center: notification menu (Mark All as Read / Clear All / Close Escape)
- [ ] Volume Control: Playback/Recording/Applications tabs, File/Help → About
- [ ] Keyboard Shortcuts: Desktop/Programs pages and scrollable content; physical key caps stay in English (Enter/Delete/Insert/Print/Space/Backspace/Home/End/Page Up/Page Down/Menu; combinations Shift+Delete, Alt+Home, Ctrl+Page Up, Enter / =, Menu / Shift+F10)
- [ ] Software Manager: initial catalog, categories, search, File/Edit/View/Help → About
- [ ] All "About" dialogs: version, Alpha wording, license, website, component/library notes, Close button

## 4. Verification result for this session (2026-12-15)

- Three rounds of checks: round 1 full translation; round 2 full review + all 15 settings pages + About/Help/lock screen/GTK dialogs; round 3 all remaining applications + multi-level submenus + unified English key caps in Keyboard Shortcuts.
- Result: `validated 23 nodes / 3066 entries; errors=0 warnings=0`; all the pages/menus above display Chinese correctly; no new mistranslations were found.
- Known non-translation issues: the Terminal About dialog title is truncated to “关于 Querencia Termi…” because the product name is long (window layout); AppStream/PackageKit software descriptions come from the Ubuntu archive and are not part of the Querencia translation scope; when right-clicking an empty panel area and the menu contains only “添加到面板…”, the GTK4 single-item PopoverMenu has a minimum content height of about 46px, leaving about 24px of blank space above or below the text in the menu frame (not line wrapping/truncation; it also occurs in the English UI and is an upstream GTK/panel issue).
- Round 4 fix (2026-12-15): final state — Display Language follows the official Chinese UI style: `Deutsch – 德语`, `English – 英语`, `Español – 西班牙语`, `Français – 法语`, `Italiano – 意大利语`, `中文`; Formats and keyboard layouts keep their original English names (`Chinese (China)`, `Chinese`, `German`, etc.). The VM's `querencia-einstellungen` has `patches/querencia-einstellungen-sprachname-zh.patch` applied (Display Language uses the `iso_639-2-names` domain); screenshots in `evidence/screenshots/round4/` (including evidence for the panel single-item menu blank-space issue).
