#!/usr/bin/env bash
set -euo pipefail
if [[ "${BASH_SOURCE[0]}" != "${0}" ]]; then echo 'This script must be run with bash, not sourced.' >&2; return 1 2>/dev/null || exit 1; fi
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"; source "$SCRIPT_DIR/../../lib/install-common.sh"; ROOT_DIR="$(cd "$SCRIPT_DIR/../.." && pwd)"
usage(){ printf '%s\n' 'Usage: bash adapters/dsh/install.sh (--global|--project PATH) [--dry-run|--verify]'; }
mode= project= dry=false verify=false
while (($#)); do case "$1" in --global) mode=global;; --project) mode=project; shift; project="${1:-}";; --dry-run) dry=true;; --verify) verify=true;; -h|--help) usage; exit 0;; *) usage >&2; exit 1;; esac; shift; done
[[ -n "$mode" ]] || { usage >&2; exit 1; }; [[ "$mode" != project || -d "$project" ]] || { echo "Project directory does not exist: $project" >&2; exit 1; }
if [[ "$mode" == global ]]; then support="$HOME/.config/opsx-controller/dsh"; else support="$project/.opsx-controller/dsh"; fi
retired_agents=(opsx-orchestrator opsx-change-writer opsx-review opsx-integration-auditor opsx-repo-hygiene opsx-split-materializer opsx-implementer opsx-reviewer opsx-archiver)
if [[ "$verify" == true ]]; then
 failed=0
 for f in README.md plan-authoring.md; do [[ -f "$support/$f" ]] || { echo "Verify: MISSING $support/$f" >&2; failed=1; }; done
  if [[ -e "$support/agents" ]]; then if opsx_is_attributed dsh "$support" agents; then echo "Verify: retired artifact present $support/agents" >&2; failed=1; else echo "Verify: unattributable, kept $support/agents"; fi; fi
 opsx_verify_retired_inventory dsh "$mode" "${project:-}" || failed=1
 exit "$failed"
fi
 if [[ "$dry" == true ]]; then
  for p in "$support/README.md" "$support/plan-authoring.md"; do [[ -e "$p" ]] && echo "Retained present: $p" || echo "Retained absent: $p"; done
  opsx_preview_inventory dsh "$mode" "${project:-}"
  [[ ! -e "$support/agents" ]] || { if opsx_is_attributed dsh "$support" agents; then echo "Would remove: $support/agents"; else echo "Would report and keep: $support/agents"; fi; }
  exit 0
 fi
opsx_retired_inventory dsh "$mode" "$project"
load_model_env dsh
mkdir -p "$support"
opsx_remove_attributed dsh "$support" agents
install_support_readme(){ local dest_dir="$1"; mkdir -p "$dest_dir"; install -m 0644 "$SCRIPT_DIR/support/opsx-controller-state-README.md" "$dest_dir/README.md"; }
install_support_readme "$support"
install -m 0644 "$ROOT_DIR/core/plan-authoring.md" "$support/plan-authoring.md"
echo "Installed dsh authoring docs under $support"
