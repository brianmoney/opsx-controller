#!/usr/bin/env bash
set -euo pipefail
if [[ "${BASH_SOURCE[0]}" != "${0}" ]]; then echo 'This script must be run with bash, not sourced.' >&2; return 1 2>/dev/null || exit 1; fi
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
source "$SCRIPT_DIR/../../lib/install-common.sh"
ROOT_DIR="$(cd "$SCRIPT_DIR/../.." && pwd)"
usage(){ printf '%s\n' 'Usage: bash adapters/claude-code/install.sh (--global|--project PATH) [--dry-run|--verify]'; }
mode= project= dry=false verify=false
while (($#)); do case "$1" in --global) mode=global;; --project) mode=project; shift; project="${1:-}";; --dry-run) dry=true;; --verify) verify=true;; -h|--help) usage; exit 0;; *) usage >&2; exit 1;; esac; shift; done
[[ -n "$mode" ]] || { usage >&2; exit 1; }
[[ "$mode" != project || -d "$project" ]] || { echo "Project directory does not exist: $project" >&2; exit 1; }
if [[ "$mode" == global ]]; then root="$HOME/.claude"; val="$HOME/.local/lib/opsx-controller"; else root="$project/.claude"; val="$project/.opsx-controller"; fi
support="$root/opsx-controller"; skills="$root/skills"; agents="$root/agents"
retired_agents=(opsx-implementer opsx-reviewer opsx-archiver); retired_skills=(opsx-plan-manifest opsx-plan-ops opsx-supervision)
if [[ "$verify" == true ]]; then
 failed=0
 [[ -f "$agents/opsx-plan-author.md" ]] || { echo "Verify: MISSING $agents/opsx-plan-author.md" >&2; failed=1; }
 for n in opsx-plan opsx-controller; do [[ -f "$skills/$n/SKILL.md" ]] || { echo "Verify: MISSING $skills/$n/SKILL.md" >&2; failed=1; }; done
 for f in README.md plan-authoring.md; do [[ -f "$support/$f" ]] || { echo "Verify: MISSING $support/$f" >&2; failed=1; }; done
 cmp -s "$ROOT_DIR/core/plan-authoring.md" "$support/plan-authoring.md" || failed=1
 verify_shared_validator "$mode" "$val" || failed=1
  for n in "${retired_agents[@]}"; do if [[ -e "$agents/$n.md" ]]; then if opsx_is_attributed claude-code "$root" "agents/$n.md"; then echo "Verify: retired artifact present $agents/$n.md" >&2; failed=1; else echo "Verify: unattributable, kept $agents/$n.md"; fi; fi; done
  for n in "${retired_skills[@]}"; do if [[ -e "$skills/$n" ]]; then if opsx_is_attributed claude-code "$root" "skills/$n"; then echo "Verify: retired artifact present $skills/$n" >&2; failed=1; else echo "Verify: unattributable, kept $skills/$n"; fi; fi; done
 opsx_verify_retired_inventory claude-code "$mode" "${project:-}" || failed=1
 exit "$failed"
fi
if [[ "$dry" == true ]]; then
 for p in "$agents/opsx-plan-author.md" "$skills/opsx-plan/SKILL.md" "$skills/opsx-controller/SKILL.md" "$support/README.md" "$support/plan-authoring.md"; do [[ -e "$p" ]] && echo "Retained present: $p" || echo "Retained absent: $p"; done
 opsx_preview_inventory claude-code "$mode" "$project"
 for n in "${retired_agents[@]}"; do p="$agents/$n.md"; [[ ! -e "$p" ]] || { if opsx_is_attributed claude-code "$root" "agents/$n.md"; then echo "Would remove: $p"; else echo "Would report and keep: $p"; fi; }; done
 for n in "${retired_skills[@]}"; do p="$skills/$n"; [[ ! -e "$p" ]] || { if opsx_is_attributed claude-code "$root" "skills/$n"; then echo "Would remove: $p"; else echo "Would report and keep: $p"; fi; }; done
 exit 0
fi
opsx_retired_inventory claude-code "$mode" "$project"
load_model_env claude-code
# Inherited exact-path cleanup; intentionally unconditional.
dest_root="$skills"
  rm -rf "$dest_root/opsx-drive"
  rm -rf "$dest_root/opsx-ship"
mkdir -p "$skills" "$agents" "$support"
for n in "${retired_agents[@]}"; do opsx_remove_attributed claude-code "$root" "agents/$n.md"; done
for n in "${retired_skills[@]}"; do opsx_remove_attributed claude-code "$root" "skills/$n"; done
install_agent "$SCRIPT_DIR/agents/opsx-plan-author.md" "$agents/opsx-plan-author.md"
for n in opsx-plan opsx-controller; do src="$SCRIPT_DIR/skills/$n"; [[ -d "$src" ]] || src="$ROOT_DIR/skills/$n"; mkdir -p "$skills/$n"; cp -R "$src"/. "$skills/$n/"; done
install_support_readme(){ local d="$1"; mkdir -p "$d"; install -m 0644 "$SCRIPT_DIR/support/opsx-controller-state-README.md" "$d/README.md"; }
install_support_readme "$support"
install -m 0644 "$ROOT_DIR/core/plan-authoring.md" "$support/plan-authoring.md"
install_shared_validator "$mode" "$val"
if [[ "$mode" == project ]]; then ensure_project_gitignore(){ sure_gitignore "$project/.claude/.gitignore" 'opsx-controller/*.json'; }; ensure_project_gitignore; fi
echo "Installed Claude Code inventory under $root"
