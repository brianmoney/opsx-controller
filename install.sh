#!/usr/bin/env bash
set -euo pipefail

if [[ "${BASH_SOURCE[0]}" != "${0}" ]]; then
  printf '%s\n' \
    'This script must be run with bash, not sourced.' \
    'Usage: bash install.sh --global' >&2
  return 1 2>/dev/null || exit 1
fi

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
# shellcheck source=lib/install-common.sh
source "$SCRIPT_DIR/lib/install-common.sh"

# Fixed, deterministic adapter install order (matches the design).
OPSX_ADAPTERS=(opencode claude-code codex-cli dsh)

usage() {
  printf '%s\n' \
    'Usage:' \
    '  bash install.sh --global' \
    '  bash install.sh --global --verify' \
    '  bash install.sh --global --dry-run' \
    '  bash install.sh --global --only opencode,claude-code' \
    '  bash install.sh --project /path/to/project' \
    '  bash install.sh --project /path/to/project --verify' \
    '  bash install.sh --project /path/to/project --dry-run' \
    '  bash install.sh --project /path/to/project --only codex-cli' \
    '  bash install.sh --global --only dsh --dsh-profile web' \
    '  bash install.sh --help' \
    '' \
    'Installs every supported adapter (opencode, claude-code, codex-cli, dsh).' \
    'Run --verify separately after installation; --dry-run previews without writes.' \
    'Each adapter also remains directly runnable.' \
    '' \
    'Flags:' \
    '  --global              Install adapter files and the shared validator pair' \
    '                        (plan_validator.py and opsx-validate).' \
    '  --project <path>      Install adapter files and validator pair under' \
    '                        <path>/.opsx-controller.' \
    '  --verify              Run each adapter installer with its verification' \
    '                        path and report any missing artifacts.' \
    '  --only <adapters>     Comma-separated subset of adapters to install.' \
    '                        Defaults to all adapters when omitted.' \
    '                        Valid adapters: opencode, claude-code, codex-cli, dsh' \
    '  --dsh-profile <name>  DSH profile to activate the mode bundle in; forwarded' \
    '                        only to the dsh adapter. Defaults to DSH_PROFILE, then' \
    '                        a single initialized profile for --global installs.' \
    '  --no-activate         Install DSH files and skills without activating a' \
    '                        DSH profile (forwarded only to the dsh adapter).' \
    '  --dry-run             Preview retained and retired inventory decisions.' \
    '  --help                Show this help.' \
    'No deterministic runtime, watcher, supervisor, or systemd packaging is installed.'
}

ROOT_DIR="$SCRIPT_DIR"

MODE=""
PROJECT_DIR=""
VERIFY=false
DRY_RUN=false
ONLY=()
DSH_PROFILE_ARG=""
NO_ACTIVATE=false

# Parse flags. --verify and --only may appear in any order; the mode
# (--global / --project) must be present exactly once.
while (($#)); do
  case "$1" in
    --global)
      [[ -z "$MODE" ]] || { usage >&2; exit 1; }
      MODE="--global"
      ;;
    --project)
      [[ -z "$MODE" ]] || { usage >&2; exit 1; }
      [[ $# -ge 2 ]] || { usage >&2; exit 1; }
      MODE="--project"
      PROJECT_DIR="$2"
      shift
      ;;
    --verify)
      VERIFY=true
      ;;
    --dry-run)
      DRY_RUN=true
      ;;
    --only)
      [[ $# -ge 2 ]] || { usage >&2; exit 1; }
      ONLY+=("$2")
      shift
      ;;
    --dsh-profile)
      [[ $# -ge 2 ]] || { usage >&2; exit 1; }
      [[ -n "$2" ]] || { usage >&2; exit 1; }
      DSH_PROFILE_ARG="$2"
      shift
      ;;
    --no-activate)
      NO_ACTIVATE=true
      ;;
    -h|--help)
      usage
      exit 0
      ;;
    *)
      usage >&2
      exit 1
      ;;
  esac
  shift
done

if [[ -z "$MODE" ]]; then
  usage >&2
  exit 1
fi

# --only must not be combined with other selector-bearing flags; a bare
# `--global --only` without a value is caught above.
if [[ "${#ONLY[@]}" -gt 1 ]]; then
  printf '%s\n' 'Error: --only accepts a single comma-separated value.' >&2
  usage >&2
  exit 1
fi

# Resolve the selected adapters. Default to every adapter when --only is
# omitted. Reject unknown adapter names with a usage error listing the valid
# names so a typo never silently installs nothing.
if [[ "${#ONLY[@]}" -eq 0 ]]; then
  SELECTED=("${OPSX_ADAPTERS[@]}")
else
  IFS=',' read -r -a SELECTED <<< "${ONLY[0]}"
  local_adapter_valid=1
  for name in "${SELECTED[@]}"; do
    local_adapter_valid=0
    for known in "${OPSX_ADAPTERS[@]}"; do
      if [[ "$name" == "$known" ]]; then
        local_adapter_valid=1
        break
      fi
    done
    if [[ "$local_adapter_valid" -ne 1 ]]; then
      printf 'Error: unknown adapter: %s\n' "$name" >&2
      printf 'Valid adapters: %s\n' "${OPSX_ADAPTERS[*]}" >&2
      usage >&2
      exit 1
    fi
  done
fi

if [[ -n "$DSH_PROFILE_ARG" || "$NO_ACTIVATE" == true ]]; then
  dsh_selected=false
  for name in "${SELECTED[@]}"; do
    if [[ "$name" == "dsh" ]]; then dsh_selected=true; fi
  done
  if [[ "$dsh_selected" != true ]]; then
    printf '%s\n' 'Error: --dsh-profile and --no-activate require the dsh adapter to be selected.' >&2
    usage >&2
    exit 1
  fi
fi

MODE_ARGS=()
if [[ "$MODE" == "--global" ]]; then
  MODE_ARGS=(--global)
else
  MODE_ARGS=(--project "$PROJECT_DIR")
fi
if $VERIFY; then
  MODE_ARGS+=(--verify)
fi
if $DRY_RUN; then
  MODE_ARGS+=(--dry-run)
fi

# Run each selected adapter in the fixed order, tracking per-adapter success
# or failure so a partial failure reports exactly which adapters completed and
# which failed. `set -e` aborts on the first failing adapter; the reporting
# below runs in an explicit trap so the partial state is still visible.
FAILED_ADAPTERS=()
COMPLETED_ADAPTERS=()
run_adapter() {
  local adapter="$1"
  local -a adapter_args=("${MODE_ARGS[@]}")
  if [[ "$adapter" == "dsh" ]]; then
    if [[ -n "$DSH_PROFILE_ARG" ]]; then adapter_args+=(--profile "$DSH_PROFILE_ARG"); fi
    if $NO_ACTIVATE; then adapter_args+=(--no-activate); fi
  fi
  if bash "$ROOT_DIR/adapters/$adapter/install.sh" "${adapter_args[@]}"; then
    COMPLETED_ADAPTERS+=("$adapter")
    printf '%s\n' "[install] $adapter: OK"
  else
    FAILED_ADAPTERS+=("$adapter")
    printf '%s\n' "[install] $adapter: FAILED" >&2
    return 1
  fi
}

report_partial() {
  if [[ "${#FAILED_ADAPTERS[@]}" -gt 0 ]]; then
    printf '%s\n' '' \
      'Universal install finished with errors.' \
      "Completed adapters: ${COMPLETED_ADAPTERS[*]:-none}" \
      "Failed adapters:    ${FAILED_ADAPTERS[*]}" >&2
    printf '%s\n' \
      'Rerun with --only to retry just the failed adapter(s).' >&2
  fi
}
trap 'report_partial' EXIT

for adapter in "${SELECTED[@]}"; do
  if $VERIFY; then
    run_adapter "$adapter" || true
  else
    run_adapter "$adapter"
  fi
done
if $VERIFY && [[ "${#FAILED_ADAPTERS[@]}" -gt 0 ]]; then exit 1; fi
