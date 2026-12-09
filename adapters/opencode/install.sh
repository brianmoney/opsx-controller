#!/usr/bin/env bash
set -euo pipefail
if [[ "${BASH_SOURCE[0]}" != "${0}" ]]; then echo 'This script must be run with bash, not sourced.' >&2; return 1 2>/dev/null || exit 1; fi
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
source "$SCRIPT_DIR/../../lib/install-common.sh"
ROOT_DIR="$(cd "$SCRIPT_DIR/../.." && pwd)"
usage(){ printf '%s\n' 'Usage:' '  bash adapters/opencode/install.sh --global [--dry-run|--verify]' '  bash adapters/opencode/install.sh --project /path/to/project [--dry-run|--verify]'; }
MODE= PROJECT= DRY=false VERIFY=false
while (($#)); do case "$1" in --global) MODE=global;; --project) MODE=project; shift; PROJECT="${1:-}";; --dry-run) DRY=true;; --verify) VERIFY=true;; -h|--help) usage; exit 0;; *) usage >&2; exit 1;; esac; shift; done
[[ -n "$MODE" ]] || { usage >&2; exit 1; }
[[ "$MODE" != project || -d "$PROJECT" ]] || { echo "Project directory does not exist: $PROJECT" >&2; exit 1; }
if [[ "$DRY" != true && "$VERIFY" != true ]]; then load_model_env opencode; fi
if [[ "$MODE" == global ]]; then cfg="$HOME/.config/opencode"; support="$cfg/opsx-controller"; validator_path="$HOME/.local/lib/opsx-controller"; bin="$HOME/.local/bin"; else cfg="$PROJECT/.opencode"; support="$cfg/opsx-controller"; validator_path="$PROJECT/.opsx-controller"; bin="$PROJECT/.opsx-controller/bin"; fi
agents="$cfg/agents"; skills="$cfg/skills"; commands="$cfg/commands"
retired_agents=(opsx-reviewer opsx-supervisor opsx-acceptance-reviewer opsx-fixer opsx-verifier)
retired_cmds=(opsx-status.md)
retired_skills=(opsx-plan-manifest opsx-plan-ops opsx-supervision)
if [[ "$DRY" != true && "$VERIFY" != true ]]; then
  for n in "${retired_agents[@]}"; do opsx_remove_attributed opencode "$cfg" "agents/$n.md"; done
  for n in "${retired_cmds[@]}"; do opsx_remove_attributed opencode "$cfg" "commands/$n"; done
  for n in "${retired_skills[@]}"; do opsx_remove_attributed opencode "$cfg" "skills/$n"; done
  for n in opsx-usage-emitter.js package.json; do opsx_remove_attributed opencode "$cfg" "plugins/$n"; done
fi
retired_bins=(opsx-plan opsx-run opsx-watch-plan opsx-supervise opsx-worker-exec)
if [[ "$DRY" != true && "$VERIFY" != true ]]; then for n in "${retired_bins[@]}"; do if [[ "$MODE" == global ]]; then opsx_remove_attributed opencode "$HOME" ".local/bin/$n"; else opsx_remove_attributed opencode "$PROJECT" ".opsx-controller/bin/$n"; fi; done; fi
if [[ "$VERIFY" == true ]]; then
  failed=0
  names=(opsx-orchestrator opsx-change-writer opsx-review opsx-integration-auditor opsx-repo-hygiene opsx-split-materializer opsx-implementer opsx-archiver)
  for n in "${names[@]}"; do [[ -f "$agents/$n.md" ]] || { echo "Verify: MISSING $agents/$n.md" >&2; failed=1; }; done
  [[ -f "$skills/opsx-controller/SKILL.md" ]] || { echo "Verify: MISSING $skills/opsx-controller/SKILL.md" >&2; failed=1; }
  [[ -f "$commands/opsx-plan.md" ]] || { echo "Verify: MISSING $commands/opsx-plan.md" >&2; failed=1; }
  [[ -f "$support/README.md" && -f "$support/plan-authoring.md" ]] || { echo "Verify: missing support files at $support" >&2; failed=1; }
  verify_shared_validator "$MODE" "$validator_path" || failed=1
  for n in "${retired_agents[@]}"; do if [[ -e "$agents/$n.md" ]]; then if opsx_is_attributed opencode "$cfg" "agents/$n.md"; then echo "Verify: retired artifact present $agents/$n.md" >&2; failed=1; else echo "Verify: unattributable, kept $agents/$n.md"; fi; fi; done
  for n in "${retired_cmds[@]}"; do if [[ -e "$commands/$n" ]]; then if opsx_is_attributed opencode "$cfg" "commands/$n"; then echo "Verify: retired artifact present $commands/$n" >&2; failed=1; else echo "Verify: unattributable, kept $commands/$n"; fi; fi; done
  for n in "${retired_skills[@]}"; do if [[ -e "$skills/$n" ]]; then if opsx_is_attributed opencode "$cfg" "skills/$n"; then echo "Verify: retired artifact present $skills/$n" >&2; failed=1; else echo "Verify: unattributable, kept $skills/$n"; fi; fi; done
  for n in opsx-usage-emitter.js package.json; do if [[ -e "$cfg/plugins/$n" ]]; then if opsx_is_attributed opencode "$cfg" "plugins/$n"; then echo "Verify: retired artifact present $cfg/plugins/$n" >&2; failed=1; else echo "Verify: unattributable, kept $cfg/plugins/$n"; fi; fi; done
  opsx_verify_retired_inventory opencode "$MODE" "${PROJECT:-}" || failed=1
  exit "$failed"
fi
if [[ "$DRY" == true ]]; then
  for n in opsx-orchestrator opsx-change-writer opsx-review opsx-integration-auditor opsx-repo-hygiene opsx-split-materializer opsx-implementer opsx-archiver; do [[ -e "$agents/$n.md" ]] && echo "Retained present: $agents/$n.md" || echo "Retained absent: $agents/$n.md"; done
  for p in "$skills/opsx-controller/SKILL.md" "$commands/opsx-plan.md" "$support/README.md" "$support/plan-authoring.md"; do [[ -e "$p" ]] && echo "Retained present: $p" || echo "Retained absent: $p"; done
  opsx_preview_inventory opencode "$MODE" "$PROJECT"
  for n in "${retired_agents[@]}"; do p="$agents/$n.md"; [[ ! -e "$p" ]] || { if opsx_is_attributed opencode "$cfg" "agents/$n.md"; then echo "Would remove: $p"; else echo "Would report and keep: $p"; fi; }; done
  for n in "${retired_cmds[@]}"; do p="$commands/$n"; [[ ! -e "$p" ]] || { if opsx_is_attributed opencode "$cfg" "commands/$n"; then echo "Would remove: $p"; else echo "Would report and keep: $p"; fi; }; done
  for n in "${retired_skills[@]}"; do p="$skills/$n"; [[ ! -e "$p" ]] || { if opsx_is_attributed opencode "$cfg" "skills/$n"; then echo "Would remove: $p"; else echo "Would report and keep: $p"; fi; }; done
  for n in opsx-usage-emitter.js package.json; do p="$cfg/plugins/$n"; [[ ! -e "$p" ]] || { if opsx_is_attributed opencode "$cfg" "plugins/$n"; then echo "Would remove: $p"; else echo "Would report and keep: $p"; fi; }; done
  exit 0
fi
opsx_retired_inventory opencode "$MODE" "$PROJECT"
# Preserve inherited unconditional exact-path cleanup verbatim.
mkdir -p "$commands" "$agents"
dest_dir="$commands"
  for legacy in opsx-author.md opsx-archive-no-prompt.md opsx-verify-auto.md opsx-review.md opsx-drive.md opsx-ship.md; do
    rm -f "$dest_dir/$legacy"
done
dest_dir="$agents"
  rm -f "$dest_dir/opsx-controller.md"
  rm -f "$dest_dir/opsx-ship.md"
mkdir -p "$agents" "$skills" "$commands" "$support"
for n in opsx-orchestrator opsx-change-writer opsx-review opsx-integration-auditor opsx-repo-hygiene opsx-split-materializer opsx-implementer opsx-archiver; do install_agent "$ROOT_DIR/adapters/opencode/agents/$n.md" "$agents/$n.md"; done
cp -R "$ROOT_DIR/skills/opsx-controller" "$skills/"
install -m 0644 "$ROOT_DIR/adapters/opencode/commands/opsx-plan.md" "$commands/opsx-plan.md"
install -m 0644 "$ROOT_DIR/adapters/opencode/support/opsx-controller-state-README.md" "$support/README.md"
install -m 0644 "$ROOT_DIR/core/plan-authoring.md" "$support/plan-authoring.md"
install_shared_validator "$MODE" "$validator_path"
echo "Installed OpenCode inventory under $cfg"
