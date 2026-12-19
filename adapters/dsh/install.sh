#!/usr/bin/env bash
set -euo pipefail
if [[ "${BASH_SOURCE[0]}" != "${0}" ]]; then echo 'This script must be run with bash, not sourced.' >&2; return 1 2>/dev/null || exit 1; fi
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"; source "$SCRIPT_DIR/../../lib/install-common.sh"; ROOT_DIR="$(cd "$SCRIPT_DIR/../.." && pwd)"
usage(){ printf '%s\n' 'Usage: bash adapters/dsh/install.sh (--global|--project PATH) [--dry-run|--verify]'; }
mode= project= dry=false verify=false
while (($#)); do case "$1" in --global) mode=global;; --project) mode=project; shift; project="${1:-}";; --dry-run) dry=true;; --verify) verify=true;; -h|--help) usage; exit 0;; *) usage >&2; exit 1;; esac; shift; done
[[ -n "$mode" ]] || { usage >&2; exit 1; }; [[ "$mode" != project || -d "$project" ]] || { echo "Project directory does not exist: $project" >&2; exit 1; }
if [[ "$mode" == global ]]; then support="$HOME/.config/opsx-controller/dsh"; else support="$project/.opsx-controller/dsh"; fi
bundle_src="$SCRIPT_DIR/opsx-modes"
bundle_dest="$support/opsx-modes"
retired_agents=(opsx-orchestrator opsx-change-writer opsx-review opsx-integration-auditor opsx-repo-hygiene opsx-split-materializer opsx-implementer opsx-reviewer opsx-archiver)
bundle_files=(
  package.json
  cordis.patch.yml
  index.js
  README.md
  modes/opsx-orchestrator.md
  modes/opsx-change-writer.md
  modes/opsx-review.md
  modes/opsx-integration-auditor.md
  modes/opsx-repo-hygiene.md
  modes/opsx-split-materializer.md
  modes/opsx-implementer.md
  modes/opsx-archiver.md
  modes/opsx-explore.md
)
persona_files=(
  modes/opsx-orchestrator.md
  modes/opsx-change-writer.md
  modes/opsx-review.md
  modes/opsx-integration-auditor.md
  modes/opsx-repo-hygiene.md
  modes/opsx-split-materializer.md
  modes/opsx-implementer.md
  modes/opsx-archiver.md
  modes/opsx-explore.md
)
required_preset_ids=(
  opsx-orchestrator
  opsx-change-writer
  opsx-review
  opsx-integration-auditor
  opsx-repo-hygiene
  opsx-split-materializer
  opsx-implementer
  opsx-archiver
  opsx-explore
)

remove_retired_agents() {
  local dir="$support/agents" path rel
  [[ -e "$dir" ]] || return 0
  if [[ -L "$dir" || ! -d "$dir" ]]; then
    if [[ -f "$dir" ]] && opsx_file_is_attributed dsh "$support" "agents" "$dir"; then
      rm -f "$dir"; echo "Removed attributed: $dir"
    else
      echo "Unattributed; keeping: $dir"
    fi
    return 0
  fi
  while IFS= read -r -d '' path; do
    rel="${path#"$support"/}"
    if [[ -L "$path" || ! -f "$path" ]]; then
      echo "Unattributed; keeping: $path"
    elif opsx_file_is_attributed dsh "$support" "$rel" "$path"; then
      rm -f "$path"; echo "Removed attributed: $path"
    else
      echo "Unattributed; keeping: $path"
    fi
  done < <(find "$dir" -mindepth 1 ! -type d -print0 2>/dev/null)
  find "$dir" -depth -type d -empty -delete 2>/dev/null || true
  [[ -d "$dir" && ! -L "$dir" ]] && rmdir "$dir" 2>/dev/null || true
}

preview_retired_agents() {
  local dir="$support/agents" path rel
  [[ -e "$dir" ]] || return 0
  if [[ -L "$dir" || ! -d "$dir" ]]; then
    if [[ -f "$dir" ]] && opsx_file_is_attributed dsh "$support" "agents" "$dir"; then
      echo "Would remove: $dir"
    else
      echo "Would report and keep: $dir"
    fi
    return 0
  fi
  while IFS= read -r -d '' path; do
    rel="${path#"$support"/}"
    if [[ -L "$path" || ! -f "$path" ]]; then
      echo "Would report and keep: $path"
    elif opsx_file_is_attributed dsh "$support" "$rel" "$path"; then
      echo "Would remove: $path"
    else
      echo "Would report and keep: $path"
    fi
  done < <(find "$dir" -mindepth 1 ! -type d -print0 2>/dev/null)
}

verify_retired_agents() {
  local dir="$support/agents" path rel failed=0
  [[ -e "$dir" ]] || return 0
  if [[ -L "$dir" || ! -d "$dir" ]]; then
    if [[ -f "$dir" ]] && opsx_file_is_attributed dsh "$support" "agents" "$dir"; then
      echo "Verify: retired artifact present $dir" >&2; return 1
    fi
    echo "Verify: unattributable, kept $dir"; return 0
  fi
  while IFS= read -r -d '' path; do
    rel="${path#"$support"/}"
    if opsx_is_attributed dsh "$support" "$rel"; then
      echo "Verify: retired artifact present $path" >&2; failed=1
    else
      echo "Verify: unattributable, kept $path"
    fi
  done < <(find "$dir" -mindepth 1 ! -type d -print0 2>/dev/null)
  return "$failed"
}

resolve_dsh_role_models() {
  local role model provider model_id model_var
  for role in CONTROLLER IMPLEMENTER REVIEWER ARCHIVER; do
    model_var="OPSX_${role}_MODEL"
    model="${!model_var:-}"
    if [[ -z "$model" ]]; then
      printf 'dsh: unresolved required role model %s\n' "$model_var" >&2
      exit 1
    fi
    if [[ "$model" != */* ]]; then
      printf 'dsh: %s must be provider/model; got %q\n' "$model_var" "$model" >&2
      exit 1
    fi
    provider="${model%%/*}"
    model_id="${model#*/}"
    if [[ -z "$provider" || -z "$model_id" ]]; then
      printf 'dsh: %s must have a non-empty provider and model; got %q\n' "$model_var" "$model" >&2
      exit 1
    fi
    export "OPSX_${role}_PROVIDER=$provider"
    export "OPSX_${role}_MODEL_ID=$model_id"
  done
}

if [[ "$verify" == true ]]; then
  failed=0
  for f in README.md plan-authoring.md; do [[ -f "$support/$f" ]] || { echo "Verify: MISSING $support/$f" >&2; failed=1; }; done
  for rel in "${bundle_files[@]}"; do [[ -f "$bundle_dest/$rel" ]] || { echo "Verify: MISSING $bundle_dest/$rel" >&2; failed=1; }; done
  if [[ -f "$support/README.md" ]] && ! cmp -s "$SCRIPT_DIR/support/opsx-controller-state-README.md" "$support/README.md"; then
    echo "Verify: content differs $support/README.md" >&2; failed=1
  fi
  if [[ -f "$support/plan-authoring.md" ]] && ! cmp -s "$ROOT_DIR/core/plan-authoring.md" "$support/plan-authoring.md"; then
    echo "Verify: content differs $support/plan-authoring.md" >&2; failed=1
  fi
  render_dir="$(mktemp -d)"
  if ! python3 "$ROOT_DIR/scripts/generate-phase-agents.py" --root "$ROOT_DIR" --output-root "$render_dir" >/dev/null 2>&1; then
    echo "Verify: could not render the generated OPSX mode bundle" >&2; failed=1
  else
    for rel in modes/opsx-orchestrator.md modes/opsx-change-writer.md modes/opsx-review.md modes/opsx-integration-auditor.md modes/opsx-repo-hygiene.md modes/opsx-split-materializer.md modes/opsx-implementer.md modes/opsx-archiver.md modes/opsx-explore.md package.json index.js README.md; do
      if [[ -f "$bundle_dest/$rel" ]] && ! cmp -s "$render_dir/adapters/dsh/opsx-modes/$rel" "$bundle_dest/$rel"; then
        echo "Verify: content differs $bundle_dest/$rel" >&2; failed=1
      fi
    done
  fi
  rm -rf "$render_dir"
  if [[ -f "$bundle_dest/cordis.patch.yml" ]]; then
    if grep -Fq '{env:' "$bundle_dest/cordis.patch.yml"; then
      echo "Verify: unresolved model placeholder in $bundle_dest/cordis.patch.yml" >&2; failed=1
    fi
    grep -Fq '@deepseek-ai/dsh-agent-preset' "$bundle_dest/cordis.patch.yml" || { echo "Verify: mode bundle patch is missing its preset rows" >&2; failed=1; }
    for id in "${required_preset_ids[@]}"; do
      if ! grep -Eq "(^|[[:space:]])id:[[:space:]]*['\"]?${id}['\"]?([[:space:]]|$)" "$bundle_dest/cordis.patch.yml"; then
        echo "Verify: mode bundle patch missing preset $id" >&2; failed=1
      fi
    done
  fi
  verify_retired_agents || failed=1
  opsx_verify_retired_inventory dsh "$mode" "${project:-}" || failed=1
  exit "$failed"
fi
if [[ "$dry" == true ]]; then
  echo "Bundle path: $bundle_dest"
  for p in "$support/README.md" "$support/plan-authoring.md"; do [[ -e "$p" ]] && echo "Retained present: $p" || echo "Retained absent: $p"; done
  opsx_preview_inventory dsh "$mode" "${project:-}"
  preview_retired_agents
  exit 0
fi
load_model_env dsh
resolve_dsh_role_models
opsx_retired_inventory dsh "$mode" "$project"
mkdir -p "$bundle_dest/modes"
remove_retired_agents
install_support_readme(){ local dest_dir="$1"; mkdir -p "$dest_dir"; install -m 0644 "$SCRIPT_DIR/support/opsx-controller-state-README.md" "$dest_dir/README.md"; }
install_support_readme "$support"
install -m 0644 "$ROOT_DIR/core/plan-authoring.md" "$support/plan-authoring.md"
for f in package.json index.js README.md; do install -m 0644 "$bundle_src/$f" "$bundle_dest/$f"; done
install_agent "$bundle_src/cordis.patch.yml" "$bundle_dest/cordis.patch.yml"
for rel in "${persona_files[@]}"; do install -m 0644 "$bundle_src/$rel" "$bundle_dest/$rel"; done
echo "Installed dsh authoring docs and OPSX mode bundle under $support"
echo "Activate the mode bundle with: dsh plugin --profile <profile> add $bundle_dest"
