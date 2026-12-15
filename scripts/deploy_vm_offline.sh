#!/usr/bin/env bash
# Deploy translations + desktop [zh] entries into libvirt VM ubuntu25.10 offline.
# Usage: deploy_vm_offline.sh [--set-locale]
#   --set-locale  also rewrite /etc/default/locale and user env (first-time setup only)
set -euo pipefail
ROOT="${QUERENCIA_ZH_ROOT:-$(cd "$(dirname "$0")/.." && pwd)}"
VM=ubuntu25.10
IMG=/var/lib/libvirt/images/ubuntu25.10.qcow2
MNT=/mnt/ubu
NBD=/dev/nbd0
SET_LOCALE=0
[ "${1:-}" = "--set-locale" ] && SET_LOCALE=1
[ "$(id -u)" = 0 ] || { echo "must be root" >&2; exit 1; }
[ -f "$IMG" ] || { echo "missing VM image $IMG" >&2; exit 1; }
[ -d "$ROOT/mo/zh/LC_MESSAGES" ] || { echo "run ops.sh build first" >&2; exit 1; }
exec 9>/var/lock/querencia-zh-deploy.lock
flock -n 9 || { echo "another deploy is running" >&2; exit 1; }
was_running=0
if virsh domstate "$VM" 2>/dev/null | grep -qE 'running|运行'; then
  was_running=1
  virsh shutdown "$VM" >/dev/null || true
  for _ in $(seq 1 60); do
    virsh domstate "$VM" 2>/dev/null | grep -qE 'shut off|关闭' && break
    sleep 2
  done
  if virsh domstate "$VM" 2>/dev/null | grep -qE 'running|运行'; then
    echo "VM did not shut down gracefully" >&2; exit 1
  fi
fi
cleanup() {
  set +e
  if mountpoint -q "$MNT"; then sync; umount "$MNT"; fi
  qemu-nbd --disconnect "$NBD" >/dev/null 2>&1
  if [ "$was_running" = 1 ]; then virsh start "$VM" >/dev/null; fi
}
trap cleanup EXIT
qemu-nbd --disconnect "$NBD" >/dev/null 2>&1 || true
modprobe nbd max_part=8
qemu-nbd -c "$NBD" -f qcow2 --cache=writeback "$IMG"
for _ in $(seq 1 20); do [ -b "${NBD}p1" ] && break; sleep 1; done
[ -b "${NBD}p1" ] || { echo "partition ${NBD}p1 not found" >&2; exit 1; }
mkdir -p "$MNT"
mount "${NBD}p1" "$MNT"
# Ubuntu zh-Hans language packs (dpkg-deb extract; not registered in dpkg)
if [ ! -f "$MNT/usr/share/locale-langpack/zh_CN/LC_MESSAGES/gtk40.mo" ]; then
  for d in "$ROOT"/debs/*.deb; do [ -e "$d" ] && dpkg-deb -x "$d" "$MNT"; done
fi
# Querencia .mo files
install -d "$MNT/usr/share/locale/zh/LC_MESSAGES"
cp -f "$ROOT"/mo/zh/LC_MESSAGES/*.mo "$MNT/usr/share/locale/zh/LC_MESSAGES/"
chmod 644 "$MNT/usr/share/locale/zh/LC_MESSAGES/"querencia-*.mo
# Symlink system zh_CN catalogs into zh dir so LANGUAGE=zh resolves iso-codes/GTK too
n=0
for src in "$MNT"/usr/share/locale/zh_CN/LC_MESSAGES/*.mo "$MNT"/usr/share/locale-langpack/zh_CN/LC_MESSAGES/*.mo; do
  [ -e "$src" ] || continue
  name=$(basename "$src")
  case "$name" in querencia-*) continue;; esac
  dst="$MNT/usr/share/locale/zh/LC_MESSAGES/$name"
  if [ -e "$dst" ] || [ -L "$dst" ]; then continue; fi
  base=$(dirname $(dirname $(dirname "$src")))
  rel="/usr/share/${base#/mnt/ubu/usr/share/}/zh_CN/LC_MESSAGES/$name"
  ln -s "$rel" "$dst"
  n=$((n+1))
done
ln -sfn zh_CN "$MNT/usr/share/locale-langpack/zh"
# Keep iso-codes language/country names in their original English form in the
# Chinese UI (Display Language, Formats, keyboard layouts).  Install identity
# catalogs over the zh symlinks so gettext returns the English msgid.
for dom in iso_639-2 iso_3166-1; do
  rm -f "$MNT/usr/share/locale/zh/LC_MESSAGES/$dom.mo"
  install -m 644 "$ROOT/mo/overrides/$dom.mo" "$MNT/usr/share/locale/zh/LC_MESSAGES/$dom.mo"
done
# Localized names for Display Language (official "native – UI language" style).
install -m 644 "$ROOT/mo/overrides/iso_639-2-names.mo" "$MNT/usr/share/locale/zh/LC_MESSAGES/iso_639-2-names.mo"
# Optional locally patched settings binary (see patches/README.md).
if [ -n "${QUERENCIA_EINSTELLUNGEN_BIN:-}" ]; then
  [ -f "$QUERENCIA_EINSTELLUNGEN_BIN" ] || { echo "missing QUERENCIA_EINSTELLUNGEN_BIN=$QUERENCIA_EINSTELLUNGEN_BIN" >&2; exit 1; }
  install -d "$MNT/var/lib/querencia-zh"
  [ -e "$MNT/var/lib/querencia-zh/querencia-einstellungen.orig" ] || cp -a "$MNT/usr/bin/querencia-einstellungen" "$MNT/var/lib/querencia-zh/querencia-einstellungen.orig"
  install -m 755 "$QUERENCIA_EINSTELLUNGEN_BIN" "$MNT/usr/bin/querencia-einstellungen"
fi
# Desktop entries with [zh] fields
python3 "$ROOT/scripts/patch_desktop.py" --root "$MNT" --map "$ROOT/desktop_map.json"
# Optional first-time locale setup
if [ "$SET_LOCALE" = 1 ]; then
  cat > "$MNT/etc/default/locale" <<'EOF'
LANG=zh_CN.UTF-8
LANGUAGE=zh_CN:zh
LC_ADDRESS=zh_CN.UTF-8
LC_IDENTIFICATION=zh_CN.UTF-8
LC_MEASUREMENT=zh_CN.UTF-8
LC_MONETARY=zh_CN.UTF-8
LC_NAME=zh_CN.UTF-8
LC_NUMERIC=zh_CN.UTF-8
LC_PAPER=zh_CN.UTF-8
LC_TELEPHONE=zh_CN.UTF-8
LC_TIME=zh_CN.UTF-8
EOF
  install -d "$MNT/home/aaaa/.config/querencia/labwc/environment.d"
  cat > "$MNT/home/aaaa/.config/querencia/labwc/environment.d/zz-querencia-einstellungen.env" <<'EOF'
LANG=zh_CN.UTF-8
LANGUAGE=zh_CN:zh
LC_TIME=zh_CN.UTF-8
LC_NUMERIC=zh_CN.UTF-8
LC_MONETARY=zh_CN.UTF-8
LC_PAPER=zh_CN.UTF-8
LC_MEASUREMENT=zh_CN.UTF-8
EOF
  chown 1000:1000 "$MNT/home/aaaa/.config/querencia/labwc/environment.d/zz-querencia-einstellungen.env" || true
fi
# Remove any leftover test remote shell service
rm -f "$MNT/etc/systemd/system/querencia-zh-remote.service" \
      "$MNT/etc/systemd/system/multi-user.target.wants/querencia-zh-remote.service" \
      "$MNT/usr/local/sbin/querencia-zh-remote.py"
echo "deployed $(ls "$MNT/usr/share/locale/zh/LC_MESSAGES/"querencia-*.mo | wc -l) Querencia catalogs; system-mo symlinks touched=$n"
