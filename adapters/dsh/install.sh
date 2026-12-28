#!/usr/bin/env bash
set -euo pipefail
if [[ "${BASH_SOURCE[0]}" != "${0}" ]]; then echo 'This script must be run with bash, not sourced.' >&2; return 1 2>/dev/null || exit 1; fi
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"; source "$SCRIPT_DIR/../../lib/install-common.sh"; ROOT_DIR="$(cd "$SCRIPT_DIR/../.." && pwd)"
usage(){ printf '%s\n' 'Usage: bash adapters/dsh/install.sh (--global|--project PATH) [--profile NAME] [--no-activate] [--dry-run|--verify]'; }
mode= project= dry=false verify=false profile_arg= no_activate=false
while (($#)); do
  case "$1" in
    --global) mode=global;;
    --project) mode=project; shift; project="${1:-}";;
    --profile) shift; profile_arg="${1:-}"; [[ -n "$profile_arg" ]] || { usage >&2; exit 1; };;
    --no-activate) no_activate=true;;
    --dry-run) dry=true;;
    --verify) verify=true;;
    -h|--help) usage; exit 0;;
    *) usage >&2; exit 1;;
  esac
  shift
done
[[ -n "$mode" ]] || { usage >&2; exit 1; }; [[ "$mode" != project || -d "$project" ]] || { echo "Project directory does not exist: $project" >&2; exit 1; }
dsh_home="${DSH_HOME:-$HOME/.dsh}"
if [[ "$mode" == global ]]; then support="$HOME/.config/opsx-controller/dsh"; skill_root="$dsh_home/skills"; else support="$project/.opsx-controller/dsh"; skill_root="$project/.dsh/skills"; fi
bundle_src="$SCRIPT_DIR/opsx-modes"
bundle_dest="$support/opsx-modes"
skills_src=("$ROOT_DIR/skills/opsx-controller" "$SCRIPT_DIR/skills/opsx-plan" "$SCRIPT_DIR/skills/opsx-subagent-orchestration")
skill_names=(opsx-controller opsx-plan opsx-subagent-orchestration)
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

profile_is_initialized() {
  local candidate="$1"
  python3 - "$candidate/package.json" <<'PY'
import json
import sys
try:
    with open(sys.argv[1], encoding="utf-8") as handle:
        manifest = json.load(handle)
except Exception:
    sys.exit(1)
profile = manifest.get("dsh", {}).get("profile") if isinstance(manifest, dict) else None
sys.exit(0 if isinstance(profile, dict) else 1)
PY
}

list_initialized_profiles() {
  local base="$dsh_home/profiles" candidate
  [[ -d "$base" ]] || return 0
  for candidate in "$base"/*; do
    [[ -d "$candidate" && -f "$candidate/package.json" ]] || continue
    if profile_is_initialized "$candidate"; then basename "$candidate"; fi
  done
}

resolve_profile_target() {
  activation_target= activation_skipped_reason= requested= requested_from=
  if [[ "$no_activate" == true ]]; then activation_skipped_reason='--no-activate'; return 0; fi
  if [[ -n "$profile_arg" ]]; then requested="$profile_arg"; requested_from='--profile'
  elif [[ -n "${DSH_PROFILE:-}" ]]; then requested="$DSH_PROFILE"; requested_from='DSH_PROFILE'; fi
  if [[ -n "$requested" ]]; then
    if [[ ! -f "$dsh_home/profiles/$requested/package.json" ]]; then
      printf 'dsh: selected DSH profile does not exist (%s): %s\n' "$requested_from" "$dsh_home/profiles/$requested" >&2
      return 2
    fi
    activation_target="$requested"
    return 0
  fi
  if [[ "$mode" == project ]]; then
    activation_skipped_reason='project install without a selected profile'
    return 0
  fi
  local -a profiles=()
  mapfile -t profiles < <(list_initialized_profiles)
  if (( ${#profiles[@]} == 0 )); then
    activation_skipped_reason='no initialized DSH profile'
    return 0
  fi
  if (( ${#profiles[@]} > 1 )); then
    printf 'dsh: multiple initialized DSH profiles found under %s: %s\n' "$dsh_home/profiles" "${profiles[*]}" >&2
    printf 'dsh: select one with --profile <name> or DSH_PROFILE=<name>.\n' >&2
    return 2
  fi
  activation_target="${profiles[0]}"
  return 0
}

verify_skill_dir() {
  local src="$1" dest="$2" file rel failed=0
  [[ -d "$src" ]] || return 0
  while IFS= read -r -d '' file; do
    rel="${file#"$src"/}"
    if [[ ! -f "$dest/$rel" ]]; then
      echo "Verify: MISSING $dest/$rel" >&2
      failed=1
    elif ! cmp -s "$file" "$dest/$rel"; then
      echo "Verify: content differs $dest/$rel" >&2
      failed=1
    fi
  done < <(find "$src" -type f -print0 2>/dev/null)
  return "$failed"
}

verify_profile_activation() {
  local profile="$1" expected="$2"
  python3 - "$dsh_home/profiles/$profile/package.json" "$expected" "$dsh_home/profiles/$profile" "$profile" <<'PY'
import json
import os
import sys

manifest_path, expected_bundle, profile_dir, profile_name = sys.argv[1:5]
try:
    with open(manifest_path, encoding="utf-8") as handle:
        manifest = json.load(handle)
except Exception as exc:
    print(f"Verify: cannot read DSH profile manifest {manifest_path}: {exc}", file=sys.stderr)
    sys.exit(1)
bundle = "@local/opsx-modes"
dependencies = manifest.get("dependencies") if isinstance(manifest, dict) else None
spec = dependencies.get(bundle) if isinstance(dependencies, dict) else None
selected = (((manifest.get("dsh") or {}).get("profile") or {}).get("bundles") or []) if isinstance(manifest, dict) else []
problem = None
if spec is None:
    problem = f"missing dependency {bundle}"
elif bundle not in selected:
    problem = f"does not select {bundle} in dsh.profile.bundles"
else:
    raw = str(spec)
    if raw.startswith("link:") or raw.startswith("file:"):
        path = raw.split(":", 1)[1]
    elif raw.startswith("~"):
        path = os.path.expanduser(raw)
    else:
        path = raw
    if not os.path.isabs(path):
        path = os.path.join(profile_dir, path)
    if os.path.realpath(path) != os.path.realpath(expected_bundle):
        problem = f"links {spec} instead of {expected_bundle}"
    else:
        installed_dir = os.path.join(profile_dir, "node_modules", "@local", "opsx-modes")
        installed = os.path.join(installed_dir, "package.json")
        if not os.path.isfile(installed):
            problem = f"has no installed bundle at {installed}"
        elif os.path.realpath(installed_dir) != os.path.realpath(expected_bundle):
            problem = (
                f"installed bundle resolves to {os.path.realpath(installed_dir)} "
                f"instead of {expected_bundle}"
            )
if problem:
    print(f"Verify: DSH profile {profile_name} not active: {problem}", file=sys.stderr)
    sys.exit(1)
PY
}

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

# DSH sub-agents carry no baked role models: the delegation tools omit
# agentOptions, and omitted route fields would silently inherit the
# orchestrator session's route. The opsx-subagent-orchestration skill and
# the sub-agent-models.md policy govern the required explicit
# provider/model choice on every dispatch; the mode guard denies
# route-less delegation calls.

# Report runtime mismatches a file install cannot fix: a running DSH host
# that loaded the bundle before its files changed, and another profile whose
# @local/opsx-modes entry resolves somewhere other than this install.
# Preset rows are recomposed live by DSH, but a mounted plugin's module code
# (including this bundle's mode guard) stays loaded until that host restarts.
check_dsh_deployment_state() {
  local phase="$1" selected="$2"
  python3 - "$dsh_home" "$bundle_dest" "$selected" "$phase" <<'PY'
import datetime
import json
import os
import sys

dsh_home, bundle, selected, phase = sys.argv[1:5]
expected = os.path.realpath(bundle)
profiles_root = os.path.join(dsh_home, "profiles")
problems = []
hosts = []
linked_profiles = {}


def manifest_for(pname):
    path = os.path.join(profiles_root, pname, "package.json")
    try:
        with open(path, encoding="utf-8") as handle:
            return json.load(handle)
    except Exception:
        return None


def resolve_bundle(profile_dir, manifest, pname):
    if not isinstance(manifest, dict):
        return None, "unreadable profile manifest"
    deps = manifest.get("dependencies")
    spec = deps.get("@local/opsx-modes") if isinstance(deps, dict) else None
    link = os.path.join(profile_dir, "node_modules", "@local", "opsx-modes")
    if spec is None:
        if os.path.lexists(link):
            return os.path.realpath(link), "has an unreferenced bundle link"
        return None, None
    raw = str(spec)
    if raw.startswith(("link:", "file:")):
        path = raw.split(":", 1)[1]
    elif raw.startswith("~"):
        path = os.path.expanduser(raw)
    else:
        path = raw
    if not os.path.isabs(path):
        path = os.path.join(profile_dir, path)
    return os.path.realpath(path), None


profile_names = []
if os.path.isdir(profiles_root):
    profile_names = sorted(
        name
        for name in os.listdir(profiles_root)
        if os.path.isdir(os.path.join(profiles_root, name))
    )
for pname in profile_names:
    pdir = os.path.join(profiles_root, pname)
    manifest = manifest_for(pname)
    resolved, note = resolve_bundle(pdir, manifest, pname)
    if resolved is None:
        continue
    if note:
        line = f"{note}: {os.path.join(pdir, 'node_modules', '@local', 'opsx-modes')}"
        if phase == "verify":
            problems.append(f"Verify: DSH profile {pname} {line}")
        else:
            print(f"Warning: DSH profile {pname} {line}")
        continue
    if resolved == expected:
        linked_profiles[pname] = resolved
    else:
        line = (
            f"DSH profile {pname} resolves @local/opsx-modes to {resolved}, "
            f"expected {expected}"
        )
        if phase == "verify":
            problems.append(f"Verify: {line}")
        else:
            print(f"Warning: {line}")
    installed_dir = os.path.join(pdir, "node_modules", "@local", "opsx-modes")
    installed_manifest = os.path.join(installed_dir, "package.json")
    if os.path.isfile(installed_manifest):
        installed_real = os.path.realpath(installed_dir)
        if installed_real != expected:
            line = (
                f"DSH profile {pname} installed @local/opsx-modes resolves to "
                f"{installed_real}, expected {expected}"
            )
            if phase == "verify":
                problems.append(f"Verify: {line}")
            else:
                print(f"Warning: {line}")


def newest_bundle_mtime(root):
    newest = None
    if not os.path.isdir(root):
        return None
    for dirpath, _dirnames, filenames in os.walk(root):
        for name in filenames:
            try:
                mtime = os.path.getmtime(os.path.join(dirpath, name))
            except OSError:
                continue
            newest = mtime if newest is None else max(newest, mtime)
    return newest


def proc_start_ticks(pid):
    try:
        with open(f"/proc/{pid}/stat", encoding="utf-8", errors="replace") as handle:
            stat = handle.read()
    except OSError:
        return None
    close = stat.rfind(")")
    if close == -1:
        return None
    parts = stat[close + 2:].split()
    try:
        return int(parts[19])
    except (IndexError, ValueError):
        return None


def proc_env(pid):
    try:
        with open(f"/proc/{pid}/environ", "rb") as handle:
            data = handle.read()
    except OSError:
        return {}
    result = {}
    for entry in data.split(b"\0"):
        if b"=" in entry:
            key, value = entry.split(b"=", 1)
            result[key.decode("utf-8", "replace")] = value.decode("utf-8", "replace")
    return result


def proc_cmdline(pid):
    try:
        with open(f"/proc/{pid}/cmdline", "rb") as handle:
            data = handle.read()
    except OSError:
        return []
    return [part.decode("utf-8", "replace") for part in data.split(b"\0") if part]


def clk_tck():
    try:
        return os.sysconf("SC_CLK_TCK")
    except (ValueError, OSError):
        return 100


def boot_time():
    try:
        with open("/proc/stat", encoding="utf-8") as handle:
            for line in handle:
                if line.startswith("btime "):
                    return int(line.split()[1])
    except (OSError, ValueError):
        pass
    return None


btime = boot_time()
newest = newest_bundle_mtime(bundle)
proc_names = os.listdir("/proc") if os.path.isdir("/proc") else []
for pid_name in proc_names:
    if not pid_name.isdigit():
        continue
    pid = int(pid_name)
    args = proc_cmdline(pid)
    dsh_index = next(
        (index for index, arg in enumerate(args) if os.path.basename(arg) == "dsh"),
        None,
    )
    if dsh_index is None:
        continue
    env = proc_env(pid)
    home = env.get("DSH_HOME")
    if not home and env.get("HOME"):
        home = os.path.join(env["HOME"], ".dsh")
    if not home or os.path.realpath(home) != os.path.realpath(dsh_home):
        continue
    proc_profile = None
    index = dsh_index + 1
    while index < len(args):
        arg = args[index]
        if arg == "--profile" and index + 1 < len(args):
            proc_profile = args[index + 1]
            break
        if not arg.startswith("-"):
            proc_profile = arg
            break
        index += 1
    if not proc_profile:
        continue
    if selected:
        if proc_profile != selected:
            continue
    elif proc_profile not in linked_profiles:
        continue
    ticks = proc_start_ticks(pid)
    if ticks is None or btime is None:
        continue
    hosts.append((pid, proc_profile, btime + ticks / clk_tck()))


def stamp(epoch):
    return datetime.datetime.fromtimestamp(epoch, datetime.timezone.utc).strftime(
        "%Y-%m-%dT%H:%M:%SZ"
    )


for pid, proc_profile, started in sorted(hosts):
    stale = newest is None or started + 2 < newest
    if phase == "preview":
        if stale:
            print(
                f"Would require restart: running DSH host PID {pid} "
                f"(profile {proc_profile}); preset rows reload live, but the "
                "mode guard module is not reloaded until that host restarts."
            )
        continue
    if stale:
        message = (
            f"running DSH host PID {pid} (profile {proc_profile}) started "
            f"{stamp(started)} before the installed OPSX mode bundle changed "
            f"{stamp(newest)}; preset rows reload live, but the guard module "
            "stays loaded until the host restarts. Restart that host, then "
            "start a new OPSX Orchestrator session."
        )
        if phase == "verify":
            problems.append(f"Verify: restart required: {message}")
        else:
            print(f"Restart required: {message}")

for problem in problems:
    print(problem, file=sys.stderr)
sys.exit(1 if phase == "verify" and problems else 0)
PY
}

profile_resolution_error=false
if ! resolve_profile_target; then profile_resolution_error=true; fi
if [[ "$profile_resolution_error" == true && "$verify" != true ]]; then exit 1; fi

if [[ "$verify" == true ]]; then
  failed=0
  if [[ "$profile_resolution_error" == true ]]; then failed=1; fi
  for f in README.md plan-authoring.md sub-agent-models.md; do [[ -f "$support/$f" ]] || { echo "Verify: MISSING $support/$f" >&2; failed=1; }; done
  for rel in "${bundle_files[@]}"; do [[ -f "$bundle_dest/$rel" ]] || { echo "Verify: MISSING $bundle_dest/$rel" >&2; failed=1; }; done
  if [[ -f "$support/README.md" ]] && ! cmp -s "$SCRIPT_DIR/support/opsx-controller-state-README.md" "$support/README.md"; then
    echo "Verify: content differs $support/README.md" >&2; failed=1
  fi
  if [[ -f "$support/plan-authoring.md" ]] && ! cmp -s "$ROOT_DIR/core/plan-authoring.md" "$support/plan-authoring.md"; then
    echo "Verify: content differs $support/plan-authoring.md" >&2; failed=1
  fi
  # sub-agent-models.md is operator policy: seeded once, never overwritten,
  # so absence is a failure but local edits are never flagged as drift.
  for i in "${!skills_src[@]}"; do
    src="${skills_src[$i]}"; name="${skill_names[$i]}"
    if ! verify_skill_dir "$src" "$skill_root/$name"; then failed=1; fi
    for f in SKILL.md; do [[ -f "$skill_root/$name/$f" ]] || { echo "Verify: MISSING $skill_root/$name/$f" >&2; failed=1; }; done
  done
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
  if [[ -n "$activation_target" ]]; then
    verify_profile_activation "$activation_target" "$bundle_dest" || failed=1
  fi
  check_dsh_deployment_state verify "${activation_target:-}" || failed=1
  verify_retired_agents || failed=1
  opsx_verify_retired_inventory dsh "$mode" "${project:-}" || failed=1
  exit "$failed"
fi
if [[ "$dry" == true ]]; then
  echo "Bundle path: $bundle_dest"
  echo "Skill path: $skill_root"
  for p in "$support/README.md" "$support/plan-authoring.md" "$support/sub-agent-models.md"; do [[ -e "$p" ]] && echo "Retained present: $p" || echo "Retained absent: $p"; done
  for name in "${skill_names[@]}"; do
    [[ -e "$skill_root/$name/SKILL.md" ]] && echo "Skill present: $skill_root/$name" || echo "Skill absent: $skill_root/$name"
  done
  opsx_preview_inventory dsh "$mode" "${project:-}"
  preview_retired_agents
  if [[ -n "$activation_target" ]]; then
    echo "Would activate DSH profile: $activation_target (dsh plugin --profile $activation_target add link:$bundle_dest)"
  else
    echo "Would not activate a DSH profile: $activation_skipped_reason"
    echo "Activate later with: dsh plugin --profile <profile> add link:$bundle_dest"
  fi
  check_dsh_deployment_state preview "${activation_target:-}" || true
  exit 0
fi
if [[ -n "$activation_target" ]] && ! command -v dsh >/dev/null 2>&1; then
  echo "dsh: 'dsh' was not found on PATH; cannot activate selected profile $activation_target" >&2
  exit 1
fi
opsx_retired_inventory dsh "$mode" "$project"
mkdir -p "$bundle_dest/modes" "$skill_root"
remove_retired_agents
install_support_readme(){ local dest_dir="$1"; mkdir -p "$dest_dir"; install -m 0644 "$SCRIPT_DIR/support/opsx-controller-state-README.md" "$dest_dir/README.md"; }
# Rewriting byte-identical bundle files would raise the bundle mtime and make
# the running-host check demand a restart for an unchanged module. Only touch
# a destination when its content actually changes.
install_bundle_file() {
  local src="$1" dest="$2"
  if [[ ! -f "$dest" ]] || ! cmp -s "$src" "$dest"; then install -m 0644 "$src" "$dest"; fi
}
install_support_readme "$support"
install -m 0644 "$ROOT_DIR/core/plan-authoring.md" "$support/plan-authoring.md"
# sub-agent-models.md is operator policy (selection rules by role class):
# seed it once, then leave operator edits untouched across reinstalls.
if [[ -f "$support/sub-agent-models.md" ]]; then
  echo "Retained operator policy: $support/sub-agent-models.md"
else
  install -m 0644 "$SCRIPT_DIR/support/sub-agent-models.md" "$support/sub-agent-models.md"
  echo "Seeded sub-agent model policy: $support/sub-agent-models.md"
fi
for f in package.json index.js README.md; do install_bundle_file "$bundle_src/$f" "$bundle_dest/$f"; done
rendered_patch="$(mktemp)"
install_agent "$bundle_src/cordis.patch.yml" "$rendered_patch"
install_bundle_file "$rendered_patch" "$bundle_dest/cordis.patch.yml"
rm -f "$rendered_patch"
for rel in "${persona_files[@]}"; do install_bundle_file "$bundle_src/$rel" "$bundle_dest/$rel"; done
for i in "${!skills_src[@]}"; do
  src="${skills_src[$i]}"; name="${skill_names[$i]}"
  mkdir -p "$skill_root/$name"
  cp -R "$src"/. "$skill_root/$name"/
done
echo "Installed DSH support docs, OPSX mode bundle, and skills under $support and $skill_root"
if [[ -n "$activation_target" ]]; then
  if ! dsh plugin --profile "$activation_target" add "link:$bundle_dest"; then
    echo "dsh: activation failed for profile $activation_target; installed files remain under $support" >&2
    exit 1
  fi
  echo "Activated OPSX mode bundle in DSH profile $activation_target"
  check_dsh_deployment_state install "$activation_target" || true
  echo "Restart any running DSH host before relying on changed mode-guard code: DSH recomposes preset rows live, but a mounted preset plugin's module code is not reloaded until the host restarts. Then start a new OPSX Orchestrator session."
else
  echo "Activate the mode bundle with: dsh plugin --profile <profile> add link:$bundle_dest"
  check_dsh_deployment_state install "${activation_target:-}" || true
  echo "Restart any running DSH host that later loads changed mode-guard code; preset rows recompose live, but a mounted preset plugin's module code is not reloaded until the host restarts."
fi
