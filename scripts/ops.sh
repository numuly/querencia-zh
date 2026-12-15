#!/usr/bin/env bash
# Querencia zh translation maintenance entry point.
set -euo pipefail
ROOT="${QUERENCIA_ZH_ROOT:-$(cd "$(dirname "$0")/.." && pwd)}"
cd "$ROOT"
cmd="${1:-status}"; shift || true
case "$cmd" in
  status)
    python3 scripts/status.py
    ;;
  sync)
    echo "[sync] fetching latest upstream po/pot ..."
    bash scripts/fetch_po.sh
    python3 scripts/make_manifest.py --fetch-commits
    echo "[sync] dry-run merge (no files changed):"
    python3 scripts/sync_po.py
    echo "Run '$0 merge' to apply msgmerge+tm fill, then translate remaining empty entries." ;;
  merge)
    python3 scripts/sync_po.py --apply
    python3 scripts/validate.py
    ;;
  validate)
    python3 scripts/validate.py
    ;;
  missing)
    python3 scripts/list_missing.py
    ;;
  build)
    python3 scripts/make_desktop_map.py
    python3 scripts/build_mo.py
    python3 scripts/make_tm.py
    python3 scripts/make_manifest.py
    python3 scripts/validate.py
    ;;
  export)
    python3 scripts/export_upstream.py
    ;;
  deploy)
    bash scripts/deploy_vm_offline.sh "$@"
    ;;
  *)
    echo "usage: $0 {status|sync|merge|missing|validate|build|export|deploy}" >&2
    exit 2 ;;
esac
