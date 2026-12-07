#!/usr/bin/env python3
"""Resolve and validate model configuration for one adapter, without the runner.

This module is the installer-facing model-configuration entry point. It answers
exactly one question — "which model and reasoning variant does each of the four
required native roles have for adapter X, and is that configuration usable?" —
and it answers it from the retained ``lib.models`` package, which is the
configuration source. It reads no plan, loads no manifest, dispatches nothing,
spawns no subprocess, opens no network connection, and keeps no state between
runs.

Dependency contract: the Python standard library plus the retained ``lib.models``
package. It never imports ``orchestrator``, ``lib.orchestrator``, or
``lib.supervisor``, which is what makes "install an adapter's agents" independent
of the deterministic runtime.

Usage::

    models_config.py --adapter <name>

Exactly one adapter selector and no other option. The adapter is required
because this entry point has no plan to read and must not guess which adapter is
being installed.

Standard output carries shell-evaluable ``export`` statements on success, which
the caller evaluates. Diagnostics — identifier-syntax findings, advisory
variant-label findings, and a note when a configuration file was seeded — go to
standard error, one per line, naming the role. Identifier syntax is checked for
the four required roles only: an optional/secondary role stays readable and is
still exported when configured, but it is out of the validated surface.

Resolution is repository-scoped: the enclosing repository is found by walking up
for a ``.git`` marker with the standard library (never a ``git`` subprocess), and
only then is ``<repo>/.opsx-plan/models.toml`` consulted. Outside a repository
the user-global file is the only source, so an unrelated working directory that
happens to contain that path cannot override an operator's configuration.

Exit codes:

``0``
    The four required roles resolved and were validated; exports were printed.
``1``
    Fail-closed configuration state: a required role is unresolved, no
    configuration file exists and the environment is incomplete, or a present
    configuration file cannot be read or parsed (the diagnostic names the file).
``2``
    Usage or I/O error: missing ``--adapter``, an unknown option, a positional
    argument, no resolvable ``lib.models`` package, or an unseedable
    configuration path.

``1`` means "fix the configuration"; ``2`` means "I could not be run as asked".
The installer aborts on both, but the operator's next action differs.

Seeding is the one write this module ever performs, and it happens only when
neither configuration file exists and the ambient environment supplies all four
required ``OPSX_<ROLE>_MODEL`` values. It then creates the user-global
configuration file with exactly the four required roles (plus any supplied
``OPSX_<ROLE>_VARIANT``). An existing file is never rewritten, appended to,
backed up, or deleted: a configuration that exists is the authority, and a
reported finding never changes the exit code.
"""

from __future__ import annotations

import json
import os
import sys
from pathlib import Path

#: The exit status meaning "resolved and printed".
EXIT_OK = 0
#: The exit status meaning "fail-closed configuration state".
EXIT_CONFIG = 1
#: The exit status meaning "usage or I/O error".
EXIT_USAGE = 2

#: The four required native roles, in the order their exports are printed.
REQUIRED_ROLES = ("controller", "implementer", "reviewer", "archiver")

#: Usage line printed for every usage error.
USAGE = "usage: opsx-models --adapter <name>"

#: The diagnostic prefix for errors this entry point raises itself.
PREFIX = "opsx-models"


def _candidate_roots(here):
    """Return ``(label, directory)`` pairs that may contain the ``lib`` package.

    *here* is the directory holding this module. Every candidate is a directory
    that would itself hold ``lib/``; the first one that actually does wins. The
    order covers each documented layout:

    1. ``<module dir>/..`` — the checkout, where ``scripts/models_config.py``
       sits one level above ``lib/``;
    2. ``<module dir>/../lib/opsx-controller`` — a global installed copy that
       was deployed beside the runtime tree;
    3. ``<module dir>/../lib`` — the project installed layout;
    4. ``<module dir>`` — a module deployed directly into the runtime root,
       whose ``lib/`` is a sibling. This is the layout the global install
       produces, and omitting it would make an installed copy unresolvable.
    """
    return (
        ("<module dir>/..", here.parent),
        ("<module dir>/../lib/opsx-controller", here.parent / "lib" / "opsx-controller"),
        ("<module dir>/../lib", here.parent / "lib"),
        ("<module dir>", here),
    )


def _bootstrap_lib_path():
    """Put the directory that holds ``lib/`` on ``sys.path``.

    Returns ``(found, searched)`` where *searched* names every candidate that
    was tried, so an unresolvable environment can be reported precisely rather
    than as an import traceback.
    """
    here = Path(__file__).resolve().parent
    searched = []
    for label, root in _candidate_roots(here):
        searched.append("%s (%s)" % (root, label))
        if not (root / "lib" / "models" / "resolver.py").is_file():
            continue
        text = str(root)
        if text not in sys.path:
            sys.path.insert(0, text)
        return True, searched
    return False, searched


def _load_model_api():
    """Import the retained model-configuration package.

    Returns ``(resolver, types, error)``. ``error`` is a one-line description
    when the package cannot be imported at all, which is an environment problem
    (exit ``2``) rather than a configuration verdict.
    """
    try:
        from lib.models import resolver as model_resolver
        from lib.models import types as model_types
    except Exception as exc:  # pragma: no cover - a broken deployed package
        return None, None, "cannot import lib.models: %s" % exc
    return model_resolver, model_types, None


def _repository_root(start):
    """Return the enclosing Git repository root for *start*, or ``None``.

    The walk is a standard-library filesystem check upward from *start*, looking
    for a ``.git`` entry: a directory for an ordinary repository, a file for a
    worktree or a submodule. No ``git`` subprocess is spawned and no runtime
    module is imported, so the dependency contract in the module docstring
    still holds.

    A directory that is not inside a Git repository yields ``None``. That is
    deliberate (design D10, "resolution outside a git repository"): outside a
    repository there is no repository-local override to honor, so resolution
    consults the user-global configuration only. Without this, an arbitrary
    working directory that happens to contain ``.opsx-plan/models.toml`` would
    silently outrank the operator's own configuration and could fail an
    install.
    """
    current = Path(start)
    if not current.is_absolute():
        current = current.absolute()
    for candidate in (current, *current.parents):
        marker = candidate / ".git"
        if marker.is_dir() or marker.is_file():
            return candidate
    return None


def _required_only(resolved):
    """Return the four required roles from *resolved*, nothing else.

    ``lib.models.resolver.validate`` iterates the whole ``ALL_ROLES`` set, so
    handing it the unfiltered mapping would report identifier diagnostics for
    OPTIONAL roles too. The accepted surface validates the four required roles
    only (D5: optional roles are readable, exportable, and never validated), so
    the entry point passes a mapping that contains just those four. Optional
    roles still resolve and are still exported — they are simply out of the
    validated surface.
    """
    return {role: resolved[role] for role in REQUIRED_ROLES if role in resolved}


def _parse_adapter(arguments):
    """Return ``(adapter, error)`` for the documented argument form.

    Accepts exactly ``--adapter <name>`` or ``--adapter=<name>`` and nothing
    else. Anything else is a usage error, reported rather than guessed at.
    """
    adapter = None
    index = 0
    while index < len(arguments):
        argument = arguments[index]
        if argument == "--adapter":
            index += 1
            if index >= len(arguments):
                return None, "--adapter requires a value"
            if adapter is not None:
                return None, "--adapter was given more than once"
            adapter = arguments[index]
        elif argument.startswith("--adapter="):
            if adapter is not None:
                return None, "--adapter was given more than once"
            adapter = argument[len("--adapter=") :]
        elif argument.startswith("-"):
            return None, "unknown option '%s'" % argument
        else:
            return None, "unexpected positional argument '%s'" % argument
        index += 1
    if adapter is None:
        return None, "no adapter selector was given"
    adapter = adapter.strip()
    if not adapter:
        return None, "the adapter selector is empty"
    return adapter, None


def _quote(value):
    """Quote *value* for shell evaluation, always with single quotes."""
    return "'" + value.replace("'", "'\"'\"'") + "'"


def _model_env_name(role):
    return "OPSX_%s_MODEL" % role.upper()


def _variant_env_name(role):
    return "OPSX_%s_VARIANT" % role.upper()


def _seed(path, model_types):
    """Write the four required roles to *path*; return ``(ok, error)``.

    Only ever called when neither configuration file exists. The seeded file
    carries a ``[defaults]`` table — what the precedence ladder applies to every
    adapter — and only the values the environment supplied: this entry point
    never ships or invents a built-in model table.
    """
    if path.exists():
        return False, "%s already exists; refusing to rewrite it" % path
    lines = [
        "# Generated by `opsx-models` from the ambient environment on first use.",
        "# Only the four required native roles are seeded. Edit this file to change",
        "# an installed role; a configuration file always outranks OPSX_<ROLE>_MODEL.",
        "# See models.example.toml in the opsx-controller repository for the",
        "# per-adapter precedence ladder and the per-adapter identifier forms.",
        "",
        "[defaults]",
    ]
    for role in REQUIRED_ROLES:
        model = os.environ.get(_model_env_name(role), "").strip()
        lines.append("%s = %s" % (role, json.dumps(model)))
        variant = os.environ.get(_variant_env_name(role), "").strip()
        if variant:
            lines.append("%s_variant = %s" % (role, json.dumps(variant)))
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    except OSError as exc:
        return False, "cannot write model configuration file %s: %s" % (path, exc)
    return True, None


def _missing_env_roles():
    """The required roles whose ambient model variable is absent or empty."""
    missing = []
    for role in REQUIRED_ROLES:
        if not os.environ.get(_model_env_name(role), "").strip():
            missing.append(role)
    return missing


def _export_lines(resolved, model_types):
    """Render the shell ``export`` statements for a resolved adapter."""
    lines = []
    for role in REQUIRED_ROLES:
        entry = resolved.get(role)
        if entry is None or not entry.model:
            continue
        lines.append(
            "export %s=%s"
            % (model_types.ROLE_ENV[role], _quote(entry.model))
        )
    # A resolved unsupported/secondary role is exported so an existing
    # supervised installation keeps rendering byte-identically. It is never
    # seeded, never validated, and never required.
    for role in model_types.ALL_ROLES:
        if role in REQUIRED_ROLES:
            continue
        entry = resolved.get(role)
        if entry is not None and entry.model:
            lines.append(
                "export %s=%s"
                % (model_types.ROLE_ENV[role], _quote(entry.model))
            )
    # Variants are emitted for every role that resolves one, required or not:
    # an unemitted variant would silently fall back to the adapter's built-in
    # default and change an installed artifact.
    for role in model_types.ALL_ROLES:
        entry = resolved.get(role)
        if entry is not None and entry.variant:
            lines.append(
                "export %s=%s"
                % (model_types.ROLE_VARIANT_ENV[role], _quote(entry.variant))
            )
    return lines


def main(argv=None):
    """Run the entry point; return its exit status."""
    arguments = list(sys.argv[1:] if argv is None else argv)

    adapter, error = _parse_adapter(arguments)
    if error is not None:
        sys.stderr.write("%s: %s\n" % (PREFIX, error))
        sys.stderr.write("%s\n" % USAGE)
        return EXIT_USAGE

    found, searched = _bootstrap_lib_path()
    if not found:
        sys.stderr.write(
            "%s: could not resolve the lib.models package; searched:\n" % PREFIX
        )
        for path in searched:
            sys.stderr.write("  %s\n" % path)
        return EXIT_USAGE

    model_resolver, model_types, import_error = _load_model_api()
    if model_resolver is None:  # pragma: no cover - a broken deployed package
        sys.stderr.write("%s: %s\n" % (PREFIX, import_error))
        for path in searched:
            sys.stderr.write("  %s\n" % path)
        return EXIT_USAGE

    # A repository root is passed only when the current directory is genuinely
    # inside one; outside a Git repository the user-global file is the only
    # source (D10). ``None`` is what produces that behavior.
    repo = _repository_root(Path.cwd())
    paths = model_resolver.config_paths(repo)
    repo_local = paths[0] if repo is not None else None
    user_global = model_resolver.USER_CONFIG_PATH
    existing = [path for path in paths if path.exists()]
    diagnostics = []

    if not existing:
        missing = _missing_env_roles()
        if missing:
            sys.stderr.write(
                "missing OPSX_<ROLE>_MODEL for: %s; would have seeded %s\n"
                % (", ".join(missing), user_global)
            )
            sys.stderr.write(
                "  set %s and re-run\n"
                % ", ".join(_model_env_name(role) for role in missing)
            )
            return EXIT_CONFIG
        seeded, seed_error = _seed(user_global, model_types)
        if not seeded:
            sys.stderr.write("%s: %s\n" % (PREFIX, seed_error))
            return EXIT_USAGE
        diagnostics.append(
            "seeded %s with the four required roles" % user_global
        )

    try:
        resolved = model_resolver.resolve(adapter, repo=repo)
    except model_resolver.ModelConfigError as exc:
        # The resolver's own text is reused unchanged, so one condition has one
        # wording whether it is reported here or by the runtime.
        sys.stderr.write("%s\n" % exc)
        return EXIT_CONFIG

    unresolved = [role for role in REQUIRED_ROLES if not resolved[role].model]
    if unresolved:
        # Name the file that must define the role: the repository-local file
        # when one exists and was consulted, otherwise the user-global file.
        target = repo_local if repo_local is not None and repo_local.exists() else user_global
        for role in unresolved:
            sys.stderr.write("%s is unresolved; define it in %s\n" % (role, target))
        sys.stderr.write(
            "%s was not modified; edit it and re-run\n" % target
        )
        return EXIT_CONFIG

    # From here on every finding is advisory: it is reported, it names the role,
    # and it never changes the exit status, suppresses an export, or aborts an
    # install. Only the four required roles are validated (D5); optional roles
    # are readable and exportable but out of the validated surface.
    for warning in model_resolver.validate(adapter, _required_only(resolved)):
        diagnostics.append(warning)

    documented_variants = set(model_types.CANONICAL_VARIANTS)
    for role in REQUIRED_ROLES:
        entry = resolved[role]
        if entry.variant and entry.variant not in documented_variants:
            diagnostics.append(
                "%s: variant '%s' is not one of the documented variant labels"
                % (role, entry.variant)
            )

    for line in diagnostics:
        sys.stderr.write("%s\n" % line)
    for line in _export_lines(resolved, model_types):
        sys.stdout.write("%s\n" % line)
    return EXIT_OK


if __name__ == "__main__":
    sys.exit(main())
