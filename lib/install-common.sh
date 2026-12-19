#!/usr/bin/env bash
# Common installer utilities for opsx-controller adapters.
# Source this file from adapter install.sh scripts.
set -euo pipefail

_OPSX_install_common_sourced=1

OPSX_CONTROLLER_ROOT="${OPSX_CONTROLLER_ROOT:-$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)}"

# ---------------------------------------------------------------------------
# Model environment helpers
# ---------------------------------------------------------------------------

# Resolve models for <adapter> through the non-runner model-configuration
# entry point (reached via the controller source tree, not PATH, so installing
# one adapter never depends on another adapter's orchestrator install) and
# export OPSX_*_MODEL / OPSX_*_VARIANT into the current shell.
#
# Only stdout is captured: the entry point's diagnostics — identifier-syntax
# findings, advisory variant labels, and the seeded-file note — stay on the
# installer's stderr instead of becoming shell text that `eval` would run.
#
# The entry point seeds the user-global configuration file itself on a first
# run with a complete environment. There is no second attempt: a non-zero exit
# means the configuration must be fixed, so the install aborts before its first
# write and no artifact is ever installed with an empty model value.
load_model_env() {
  local adapter="$1"
  local output
  local status=0
  local config_path="$HOME/.config/opsx-controller/models.toml"
  local invocation="\"$OPSX_CONTROLLER_ROOT/scripts/opsx-models\" --adapter \"$adapter\""

  output="$("$OPSX_CONTROLLER_ROOT/scripts/opsx-models" --adapter "$adapter")" || status=$?

  if (( status == 0 )); then
    eval "$output"
    return 0
  fi

  printf 'Could not resolve model configuration for adapter: %s\n' "$adapter" >&2
  if (( status == 1 )); then
    printf 'The model configuration is incomplete; see the diagnostic above.\n' >&2
  else
    printf 'The model configuration entry point could not run as asked (exit %d):\n' "$status" >&2
    printf '  %s\n' "$invocation" >&2
  fi
  printf '\nEdit %s to configure your models.\n' "$config_path" >&2
  printf 'Example:\n' >&2
  printf '  [defaults]\n' >&2
  printf '  controller = "openai/gpt-5.2"\n' >&2
  printf '  implementer = "openai/gpt-5.2"\n' >&2
  printf '  reviewer = "openai/gpt-5.2"\n' >&2
  printf '  archiver = "openai/gpt-5.2"\n' >&2
  printf '\nThen re-run the installer.\n' >&2
  exit 1
}

# ---------------------------------------------------------------------------
# Shared install inventory and validator helpers
# ---------------------------------------------------------------------------

OPSX_MODEL_ROLES=(CONTROLLER IMPLEMENTER REVIEWER ARCHIVER)

# Built-in reasoning-variant defaults per role, used when no
# OPSX_<ROLE>_VARIANT is resolved from models.toml or the environment.
# Every default is a canonical label (low/medium/high/max). Provider-specific
# labels such as `xhigh` are not valid for every model, so they are never used
# as a default; configure one explicitly with `<role>_variant` when the
# selected model exposes it.
OPSX_VARIANT_DEFAULT_CONTROLLER=high
OPSX_VARIANT_DEFAULT_IMPLEMENTER=high
OPSX_VARIANT_DEFAULT_REVIEWER=high
OPSX_VARIANT_DEFAULT_ARCHIVER=high
# Line-based {env:OPSX_<ROLE>_MODEL} / {env:OPSX_<ROLE>_VARIANT}
# substitution. Works for any text agent format (OpenCode's .md frontmatter,
# Codex's .toml) since it only ever rewrites matching placeholder tokens on
# each line. An unset variant resolves to the role's built-in default so the
# installed file always carries a concrete value.
install_agent() {
  local src="$1"
  local dest="$2"
  local tmp
  tmp="$(mktemp)"

  while IFS= read -r line || [[ -n "$line" ]]; do
    local role var variant_var default_var variant_value
    for role in "${OPSX_MODEL_ROLES[@]}"; do
      var="OPSX_${role}_MODEL"
      line="${line//\{env:${var}\}/${!var:-}}"
      provider_var="OPSX_${role}_PROVIDER"
      line="${line//\{env:${provider_var}\}/${!provider_var:-}}"
      model_id_var="OPSX_${role}_MODEL_ID"
      line="${line//\{env:${model_id_var}\}/${!model_id_var:-}}"
      variant_var="OPSX_${role}_VARIANT"
      default_var="OPSX_VARIANT_DEFAULT_${role}"
      variant_value="${!variant_var:-${!default_var:-}}"
      line="${line//\{env:${variant_var}\}/${variant_value}}"
    done
    printf '%s\n' "$line"
  done <"$src" >"$tmp"

  if grep -Fq '{env:' "$tmp"; then
    printf 'Unresolved model placeholder while rendering %s\n' "$src" >&2
    rm -f "$tmp"
    return 1
  fi
  install -m 0644 "$tmp" "$dest"
  rm -f "$tmp"
}

OPSX_ATTRIBUTION_ROLES=(CONTROLLER IMPLEMENTER REVIEWER ARCHIVER SUPERVISOR ACCEPTANCE_REVIEWER FIXER VERIFIER)
OPSX_ATTRIBUTION_VARIANT_DEFAULT_SUPERVISOR=high
OPSX_ATTRIBUTION_VARIANT_DEFAULT_ACCEPTANCE_REVIEWER=high
OPSX_ATTRIBUTION_VARIANT_DEFAULT_FIXER=high
OPSX_ATTRIBUTION_VARIANT_DEFAULT_VERIFIER=high

# Exact inventories are intentionally data-only; adapters select their surface.
OPSX_RETAINED_GLOBAL=(".local/lib/opsx-controller/plan_validator.py" ".local/bin/opsx-validate")
OPSX_RETAINED_PROJECT=(".opsx-controller/lib/plan_validator.py" ".opsx-controller/bin/opsx-validate")
OPSX_RETAINED_DSH_GLOBAL=(
  ".config/opsx-controller/dsh/README.md"
  ".config/opsx-controller/dsh/plan-authoring.md"
  ".config/opsx-controller/dsh/opsx-modes/package.json"
  ".config/opsx-controller/dsh/opsx-modes/cordis.patch.yml"
  ".config/opsx-controller/dsh/opsx-modes/index.js"
  ".config/opsx-controller/dsh/opsx-modes/README.md"
  ".config/opsx-controller/dsh/opsx-modes/modes/opsx-orchestrator.md"
  ".config/opsx-controller/dsh/opsx-modes/modes/opsx-change-writer.md"
  ".config/opsx-controller/dsh/opsx-modes/modes/opsx-review.md"
  ".config/opsx-controller/dsh/opsx-modes/modes/opsx-integration-auditor.md"
  ".config/opsx-controller/dsh/opsx-modes/modes/opsx-repo-hygiene.md"
  ".config/opsx-controller/dsh/opsx-modes/modes/opsx-split-materializer.md"
  ".config/opsx-controller/dsh/opsx-modes/modes/opsx-implementer.md"
  ".config/opsx-controller/dsh/opsx-modes/modes/opsx-archiver.md"
  ".config/opsx-controller/dsh/opsx-modes/modes/opsx-explore.md"
)
OPSX_RETAINED_DSH_PROJECT=(
  ".opsx-controller/dsh/README.md"
  ".opsx-controller/dsh/plan-authoring.md"
  ".opsx-controller/dsh/opsx-modes/package.json"
  ".opsx-controller/dsh/opsx-modes/cordis.patch.yml"
  ".opsx-controller/dsh/opsx-modes/index.js"
  ".opsx-controller/dsh/opsx-modes/README.md"
  ".opsx-controller/dsh/opsx-modes/modes/opsx-orchestrator.md"
  ".opsx-controller/dsh/opsx-modes/modes/opsx-change-writer.md"
  ".opsx-controller/dsh/opsx-modes/modes/opsx-review.md"
  ".opsx-controller/dsh/opsx-modes/modes/opsx-integration-auditor.md"
  ".opsx-controller/dsh/opsx-modes/modes/opsx-repo-hygiene.md"
  ".opsx-controller/dsh/opsx-modes/modes/opsx-split-materializer.md"
  ".opsx-controller/dsh/opsx-modes/modes/opsx-implementer.md"
  ".opsx-controller/dsh/opsx-modes/modes/opsx-archiver.md"
  ".opsx-controller/dsh/opsx-modes/modes/opsx-explore.md"
)
# Literal installed-path => source mappings for retired executables.
declare -A OPSX_RETIRED_SOURCE_GLOBAL=(
)
declare -A OPSX_RETIRED_SOURCE_PROJECT=(
)
declare -A OPSX_RETIRED_DIRECTORY_GLOBAL=(
  [".local/lib/opsx-controller/lib/metrics"]="lib/metrics"
  [".local/lib/opsx-controller/lib/pricing"]="lib/pricing"
  [".local/lib/opsx-controller/lib/models"]="lib/models"
  [".local/lib/opsx-controller/docs"]="docs"
)
declare -A OPSX_RETIRED_DIRECTORY_PROJECT=(
  [".opsx-controller/lib/metrics"]="lib/metrics"
  [".opsx-controller/lib/pricing"]="lib/pricing"
  [".opsx-controller/lib/models"]="lib/models"
  [".opsx-controller/docs"]="docs"
)
OPSX_RETIRED_SOURCE_GLOBAL[".local/lib/opsx-controller/plan-authoring.md"]="core/plan-authoring.md"
OPSX_RETIRED_SOURCE_PROJECT[".opsx-controller/plan-authoring.md"]="core/plan-authoring.md"

opsx_retired_source() {
  local surface="$1" suffix="$2" mapped="" key tail scope
  for scope in GLOBAL PROJECT; do
    local -n exact="OPSX_RETIRED_SOURCE_${scope}" dirs="OPSX_RETIRED_DIRECTORY_${scope}"
    mapped="${exact[$suffix]:-}"
    if [[ -n "$mapped" && -f "$OPSX_CONTROLLER_ROOT/$mapped" ]]; then printf '%s' "$OPSX_CONTROLLER_ROOT/$mapped"; return 0; fi
    for key in "${!dirs[@]}"; do
      if [[ "$suffix" == "$key" || "$suffix" == "$key/"* ]]; then
        tail="${suffix#"$key"}"; tail="${tail#/}"
        mapped="${dirs[$key]}${tail:+/$tail}"
        if [[ -f "$OPSX_CONTROLLER_ROOT/$mapped" ]]; then printf '%s' "$OPSX_CONTROLLER_ROOT/$mapped"; return 0; fi
      fi
    done
  done
  for key in "$OPSX_CONTROLLER_ROOT/adapters/$surface/$suffix" "$OPSX_CONTROLLER_ROOT/$suffix"; do
    if [[ -f "$key" ]]; then printf '%s' "$key"; return 0; fi
  done
  return 1
}
OPSX_RETIRED_GLOBAL=(".local/bin/opsx-plan" ".local/bin/opsx-run" ".local/bin/opsx-watch-plan" ".local/bin/opsx-supervise" ".local/bin/opsx-worker-exec" ".local/bin/opsx-dsh-worker" ".local/lib/opsx-controller/plan-authoring.md" ".local/lib/opsx-controller/lib/orchestrator" ".local/lib/opsx-controller/lib/supervisor" ".local/lib/opsx-controller/lib/metrics" ".local/lib/opsx-controller/lib/pricing" ".local/lib/opsx-controller/lib/models" ".local/lib/opsx-controller/docs" ".local/lib/opsx-controller/systemd" ".local/lib/opsx-controller/samples")
OPSX_RETIRED_PROJECT=(".opsx-controller/bin/opsx-plan" ".opsx-controller/bin/opsx-run" ".opsx-controller/bin/opsx-watch-plan" ".opsx-controller/bin/opsx-supervise" ".opsx-controller/bin/opsx-worker-exec" ".opsx-controller/bin/opsx-dsh-worker" ".opsx-controller/plan-authoring.md" ".opsx-controller/lib/orchestrator" ".opsx-controller/lib/supervisor" ".opsx-controller/lib/metrics" ".opsx-controller/lib/pricing" ".opsx-controller/lib/models" ".opsx-controller/docs" ".opsx-controller/systemd" ".opsx-controller/samples")

opsx_render_attribution() {
  local src="$1" out="$2" line role var variant_var default_var variant_value
  while IFS= read -r line || [[ -n "$line" ]]; do
    for role in "${OPSX_ATTRIBUTION_ROLES[@]}"; do
      var="OPSX_${role}_MODEL"; line="${line//\{env:${var}\}/${!var:-}}"
      variant_var="OPSX_${role}_VARIANT"
      default_var="OPSX_VARIANT_DEFAULT_${role}"
      variant_value="${!variant_var:-${!default_var:-}}"
      if [[ -z "$variant_value" ]]; then
        case "$role" in SUPERVISOR|ACCEPTANCE_REVIEWER|FIXER|VERIFIER) variant_value="${!variant_var:-high}";; esac
      fi
      line="${line//\{env:${variant_var}\}/${variant_value}}"
    done
    printf '%s\n' "$line"
  done <"$src" >"$out"
}

opsx_file_is_attributed() {
  local surface="$1" root="$2" rel="$3" file="$4" src tmp
  src="$(opsx_retired_source "$surface" "$rel" || true)"
  if [[ -f "$src" ]]; then
    tmp="$(mktemp)"; opsx_render_attribution "$src" "$tmp"
    if cmp -s "$tmp" "$file"; then rm -f "$tmp"; return 0; fi
    rm -f "$tmp"
  fi
  grep -Eq '# Generated by scripts/generate-phase-agents.py from .*; do not edit by hand\.|<!-- Generated by scripts/generate-phase-agents.py from .*; do not edit by hand\. -->' "$file"
}

# Shared directory decision for removal and verification. Directories are
# ordinary tree structure; only regular files are attributed. Any other node
# type, or any failed traversal/read, makes the whole tree unsafe to remove.
opsx_directory_is_wholly_attributed() {
  local surface root suffix path entry rel
  surface="$1"; root="$2"; suffix="$3"; path="$root/$suffix"
  [[ ! -L "$path" ]] || return 1
  local entries
  entries="$(mktemp)" || return 1
  if ! find "$path" -mindepth 1 -print0 >"$entries" 2>/dev/null; then rm -f "$entries"; return 1; fi
  while IFS= read -r -d '' entry; do
    if [[ -L "$entry" ]]; then rm -f "$entries"; return 1; fi
    if [[ -d "$entry" ]]; then continue; fi
    if [[ -f "$entry" ]]; then
      rel="${entry#"$root"/}"
      if ! opsx_file_is_attributed "$surface" "$root" "$rel" "$entry"; then rm -f "$entries"; return 1; fi
      continue
    fi
    rm -f "$entries"; return 1
  done <"$entries"
  rm -f "$entries"
}

opsx_remove_attributed() {
  local surface="$1" root="$2" suffix="$3" path src tmp file all_attributed rel candidate
  path="$root/$suffix"
  rel="$suffix"
  [[ -e "$path" ]] || return 0
  if [[ -L "$path" ]]; then printf 'Unattributed; keeping: %s\n' "$path"; return 0; fi
  if [[ -d "$path" ]]; then
    if opsx_directory_is_wholly_attributed "$surface" "$root" "$suffix"; then rm -rf "$path"; printf 'Removed attributed: %s\n' "$path"; else printf 'Unattributed; keeping: %s\n' "$path"; fi
    return 0
  fi
  if [[ -f "$path" ]] && opsx_file_is_attributed "$surface" "$root" "$suffix" "$path"; then
    rm -f "$path"; printf 'Removed attributed: %s\n' "$path"; return 0
  fi
  printf 'Unattributed; keeping: %s\n' "$path"
}

opsx_is_attributed() {
  local surface root suffix path file
  surface="$1"; root="$2"; suffix="$3"; path="$root/$suffix"
  [[ -e "$path" ]] || return 1
  [[ ! -L "$path" ]] || return 1
  if [[ -d "$path" ]]; then
    opsx_directory_is_wholly_attributed "$surface" "$root" "$suffix"
    return $?
  fi
  opsx_file_is_attributed "$surface" "$root" "$suffix" "$path"
}

opsx_retired_inventory() {
  local surface="$1" scope="$2" root="$3" entry
  local -n inventory="OPSX_RETIRED_${scope^^}"
  for entry in "${inventory[@]}"; do
    if [[ "$scope" == global ]]; then opsx_remove_attributed "$surface" "$HOME" "$entry"; else opsx_remove_attributed "$surface" "$root" "$entry"; fi
  done
}

opsx_verify_retired_inventory() {
  local surface="$1" scope="$2" root="$3" entry path failed=0 base
  local retained_name="OPSX_RETAINED_${scope^^}"
  if [[ "$surface" == dsh ]]; then retained_name="OPSX_RETAINED_DSH_${scope^^}"; fi
  local -n retired="OPSX_RETIRED_${scope^^}" retained="$retained_name"
  for entry in "${retired[@]}"; do
    if [[ "$scope" == global ]]; then path="$HOME/$entry"; else path="$root/$entry"; fi
    if [[ -e "$path" ]]; then
      if [[ "$scope" == global ]]; then base="$HOME"; else base="$root"; fi
      if opsx_is_attributed "$surface" "$base" "$entry"; then printf 'Verify: retired artifact present %s\n' "$path" >&2; failed=1; else printf 'Verify: unattributable, kept %s\n' "$path"; fi
    fi
  done
  for entry in "${retained[@]}"; do
    if [[ "$scope" == global ]]; then path="$HOME/$entry"; else path="$root/$entry"; fi
    [[ -e "$path" ]] || { printf 'Verify: retained artifact missing %s\n' "$path" >&2; failed=1; }
  done
  return "$failed"
}

opsx_preview_inventory() {
  local surface="$1" scope="$2" root="$3" entry path base retained_name
  retained_name="OPSX_RETAINED_${scope^^}"
  [[ "$surface" != dsh ]] || retained_name="OPSX_RETAINED_DSH_${scope^^}"
  local -n retained="$retained_name" retired="OPSX_RETIRED_${scope^^}"
  base="$HOME"; [[ "$scope" != project ]] || base="$root"
  for entry in "${retained[@]}"; do
    path="$base/$entry"
    if [[ -e "$path" ]]; then printf 'Retained present: %s\n' "$path"; else printf 'Retained absent: %s\n' "$path"; fi
  done
  for entry in "${retired[@]}"; do
    path="$base/$entry"
    [[ -e "$path" ]] || continue
    if opsx_is_attributed "$surface" "$base" "$entry"; then printf 'Would remove: %s\n' "$path"; else printf 'Would report and keep: %s\n' "$path"; fi
  done
}

# ---------------------------------------------------------------------------
# .gitignore helpers
# ---------------------------------------------------------------------------

sure_gitignore() {
  local gitignore_path="$1"
  local ignore_line="$2"

  mkdir -p "$(dirname "$gitignore_path")"
  if [[ -f "$gitignore_path" ]]; then
    if ! grep -Fxq "$ignore_line" "$gitignore_path"; then
      printf '\n%s\n' "$ignore_line" >> "$gitignore_path"
    fi
  else
    printf '%s\n' "$ignore_line" > "$gitignore_path"
  fi
}

# ---------------------------------------------------------------------------
# Verification helpers
# ---------------------------------------------------------------------------

verify_command_available() {
  local cmd="$1"
  if command -v "$cmd" >/dev/null 2>&1; then
    return 0
  fi
  return 1
}

install_shared_validator() {
  local scope="$1" path="$2" module entry
  module="$path/lib/plan_validator.py"; entry="$path/bin/opsx-validate"
  if [[ "$scope" == global ]]; then
    mkdir -p "$(dirname "$HOME/.local/lib/opsx-controller/plan_validator.py")" "$(dirname "$HOME/.local/bin/opsx-validate")"
    install -m 0644 "$OPSX_CONTROLLER_ROOT/scripts/plan_validator.py" "$HOME/.local/lib/opsx-controller/plan_validator.py"
    install -m 0755 "$OPSX_CONTROLLER_ROOT/scripts/opsx-validate" "$HOME/.local/bin/opsx-validate"
    return
  fi
  mkdir -p "$path/lib" "$path/bin"
  install -m 0644 "$OPSX_CONTROLLER_ROOT/scripts/plan_validator.py" "$module"
  install -m 0755 "$OPSX_CONTROLLER_ROOT/scripts/opsx-validate" "$entry"
  sure_gitignore "$(dirname "$path")/.opsx-controller/.gitignore" 'lib/'
  sure_gitignore "$(dirname "$path")/.opsx-controller/.gitignore" 'bin/'
}

verify_shared_validator() {
  local scope="$1" path="$2" module entry failed=0 smoke
  if [[ "$scope" == global ]]; then module="$HOME/.local/lib/opsx-controller/plan_validator.py"; entry="$HOME/.local/bin/opsx-validate"
  else module="$path/lib/plan_validator.py"; entry="$path/bin/opsx-validate"; fi
  [[ -f "$module" ]] || { echo "Verify: MISSING $module" >&2; failed=1; }
  [[ -x "$entry" ]] || { echo "Verify: missing/non-executable $entry" >&2; failed=1; }
  if [[ -f "$module" ]] && ! cmp -s "$OPSX_CONTROLLER_ROOT/scripts/plan_validator.py" "$module"; then
    echo "Verify: validator module differs from source $module" >&2; failed=1
  fi
  if [[ $failed -eq 0 ]]; then
    if ! (cd /tmp && "$entry" "$OPSX_CONTROLLER_ROOT/openspec/plans/archived/agent-first-architecture-overhaul-plan.md"); then
      echo "Verify: validator smoke run failed: $entry" >&2; failed=1
    fi
  fi
  [[ $failed -eq 0 ]]
}

print_verify_notice() {
  local client="$1"
  printf '\n%s\n' "Verification: $client CLI not found in PATH. Skipping post-install verification."
}
