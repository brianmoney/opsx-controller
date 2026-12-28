import assert from 'node:assert/strict';
import test from 'node:test';
import { pathToFileURL } from 'node:url';

const moduleUrl = pathToFileURL(
  new URL('../../adapters/dsh/opsx-modes/index.js', import.meta.url).pathname,
).href;
const guard = await import(moduleUrl);

function scopedHarness(mode, { hostTools = [], presetTools = [] } = {}) {
  const guards = [];
  const state = {
    host: new Map(hostTools.map((name) => [name, { name }])),
    preset: new Map(presetTools.map((name) => [name, { name }])),
    restriction: null,
    restrictions: 0,
    listeners: new Set(),
    cleanup: [],
  };
  const ctx = {
    tools: {
      guard(fn) {
        guards.push(fn);
        return () => {};
      },
      definitions() {
        // DSH's scoped view inside a preset plugin is the global layer; the
        // registered host tools are the names restrict() must mask.
        return [...state.host.values()];
      },
      restrict(filter) {
        state.restrictions += 1;
        assert.equal(state.restriction, null, `${mode} must dispose the old restriction first`);
        assert.ok(filter && Array.isArray(filter.deny) && filter.deny.length > 0, `${mode} restrict deny`);
        for (const name of filter.deny) {
          assert.ok(state.host.has(name), `${mode} cannot deny unknown ${name}`);
          assert.notEqual(name, 'run_code', `${mode} cannot name run_code`);
        }
        state.restriction = new Set(filter.deny);
        // Emitting tools/change re-enters the listener, as DSH does.
        for (const listener of [...state.listeners]) listener();
        return () => {
          if (state.restriction === restriction) state.restriction = null;
        };
        function restriction() { return state.restriction; }
      },
    },
    on(event, listener) {
      assert.equal(event, 'tools/change');
      state.listeners.add(listener);
      return () => state.listeners.delete(listener);
    },
    effect(execute) {
      const cleanup = execute();
      state.cleanup.push(cleanup);
      return cleanup;
    },
  };
  // Use a stable closure so the disposer can compare its own restriction.
  let current = null;
  ctx.tools.restrict = (filter) => {
    state.restrictions += 1;
    assert.equal(current, null, `${mode} must dispose the old restriction first`);
    assert.ok(filter && Array.isArray(filter.deny) && filter.deny.length > 0, `${mode} restrict deny`);
    for (const name of filter.deny) {
      assert.ok(state.host.has(name), `${mode} cannot deny unknown ${name}`);
      assert.notEqual(name, 'run_code', `${mode} cannot name run_code`);
    }
    current = new Set(filter.deny);
    state.restriction = current;
    for (const listener of [...state.listeners]) listener();
    return () => {
      assert.equal(current, state.restriction, `${mode} disposer stale`);
      current = null;
      state.restriction = null;
    };
  };
  guard.apply(ctx, { mode });
  assert.equal(guards.length, 1, `${mode} must register one monotonic guard`);
  return {
    guardFn: guards[0],
    state,
    visible() {
      return new Set([
        ...[...state.preset.keys()],
        ...[...state.host.keys()].filter((name) => !state.restriction || !state.restriction.has(name)),
      ]);
    },
    addHost(name) {
      state.host.set(name, { name });
      for (const listener of [...state.listeners]) listener();
    },
  };
}

function install(mode) {
  return scopedHarness(mode).guardFn;
}

function allowed(guardFn, name, command) {
  return guardFn({ name, arguments: command === undefined ? {} : { command } }) === undefined;
}

test('all nine presets register a guard and deny unknown tools', () => {
  const ptcWriters = new Set([
    'opsx-change-writer',
    'opsx-implementer',
    'opsx-split-materializer',
    'opsx-repo-hygiene',
    'opsx-archiver',
  ]);
  for (const mode of Object.keys(guard.MODE_ALLOWLISTS)) {
    const guardFn = install(mode);
    assert.equal(allowed(guardFn, 'plugin_manager'), false, mode);
    assert.equal(allowed(guardFn, 'run_code'), ptcWriters.has(mode), mode);
  }
});

test('orchestrator exposures read/search, user question, and fixed delegation only', () => {
  const guardFn = install('opsx-orchestrator');
  for (const name of ['read', 'read_image', 'glob', 'grep', 'ask_user_question', 'skill', 'list_subagent_models']) {
    assert.equal(allowed(guardFn, name), true, name);
  }
  // Delegation requires an explicit authorized route; route-less calls are
  // denied (covered by the dedicated route test below).
  for (const name of [
    'delegate_change_writer',
    'delegate_implementer',
    'delegate_review',
    'delegate_archiver',
    'delegate_integration_auditor',
    'delegate_repo_hygiene',
    'delegate_split_materializer',
    'delegate_explore',
  ]) {
    assert.equal(
      guardFn({ name, arguments: { provider: 'p', model: 'm' } }),
      undefined,
      `${name} with explicit route`,
    );
    assert.notEqual(allowed(guardFn, name), true, `${name} without route`);
  }
  for (const name of ['write', 'edit', 'bash', 'pwsh', 'subagent', 'subagent_fork', 'run_code']) {
    assert.equal(allowed(guardFn, name), false, name);
  }
  assert.equal(allowed(guardFn, 'bash', 'git status'), false);
  assert.match(guardFn({ name: 'bash', arguments: { command: 'git status' } }), /opsx-orchestrator/);
  assert.match(guardFn({ name: 'write' }), /opsx-orchestrator.*write/);
});

test('workers cannot delegate and see only their scoped capabilities', () => {
  const writers = [
    'opsx-change-writer',
    'opsx-implementer',
    'opsx-split-materializer',
    'opsx-repo-hygiene',
    'opsx-archiver',
  ];
  for (const mode of writers) {
    const guardFn = install(mode);
    for (const name of ['read', 'read_image', 'glob', 'grep', 'write', 'edit', 'bash', 'pwsh', 'run_code']) {
      assert.equal(allowed(guardFn, name), true, `${mode}:${name}`);
    }
    assert.equal(guardFn({ name: 'run_code', arguments: { code: 'return 1', description: 'test program' } }), undefined, `${mode}:run_code program`);
    for (const name of [
      'subagent',
      'subagent_fork',
      'delegate_review',
      'delegate_explore',
      'ask_user_question',
      'skill',
      'list_subagent_models',
      'plugin_manager',
    ]) {
      assert.equal(allowed(guardFn, name), false, `${mode}:${name}`);
    }
    assert.match(guardFn({ name: 'subagent' }), new RegExp(mode));
  }
  for (const mode of ['opsx-review', 'opsx-integration-auditor', 'opsx-explore']) {
    const guardFn = install(mode);
    for (const name of ['read', 'read_image', 'glob', 'grep']) {
      assert.equal(allowed(guardFn, name), true, `${mode}:${name}`);
    }
    for (const name of ['bash', 'pwsh']) {
      assert.equal(allowed(guardFn, name, 'git status'), true, `${mode}:${name}`);
    }
    for (const name of ['write', 'edit', 'ask_user_question', 'subagent', 'delegate_review']) {
      assert.equal(allowed(guardFn, name), false, `${mode}:${name}`);
    }
  }
});

test('run_code sandbox escalation is denied in every mode', () => {
  for (const mode of Object.keys(guard.MODE_ALLOWLISTS)) {
    const guardFn = install(mode);
    for (const args of [
      { code: 'return 1', description: 'test program', sandbox_permissions: 'workspace-write' },
      { code: 'return 1', description: 'test program', justification: 'need writes' },
      { code: 'return 1', description: 'test program', sandbox_permissions: 'workspace-write', justification: 'need writes' },
    ]) {
      const denial = guardFn({ name: 'run_code', arguments: args });
      if (mode === 'opsx-orchestrator' || mode === 'opsx-review' || mode === 'opsx-integration-auditor' || mode === 'opsx-explore') {
        assert.match(denial, new RegExp(mode), mode);
      } else {
        assert.match(denial, /sandbox escalation/, `${mode} ${JSON.stringify(args)}`);
      }
    }
  }
  for (const name of ['run_code']) {
    const guardFn = install('opsx-implementer');
    assert.equal(guardFn({ name, arguments: { code: 'return 1', description: 'test program', justification: '   ' } }), undefined, 'blank justification');
  }
});

test('read-only shell mode allows only narrow inspection commands', () => {
  const guardFn = install('opsx-review');
  for (const command of [
    'git status',
    'git diff --stat',
    'git log --oneline -5',
    'git show HEAD:README.md',
    'git ls-files',
    'git ls-tree HEAD',
    'git rev-parse HEAD',
    'git cat-file -p HEAD',
    'git merge-base HEAD main',
    'git check-ignore -v file',
    'openspec list',
    'openspec show add-dsh-opsx-modes',
    'openspec validate add-dsh-opsx-modes --strict',
    'openspec change validate add-dsh-opsx-modes',
    'grep -n "foo|bar" file.txt',
    'rg --files',
    'ls -la',
    'find . -name "*.py"',
    'cat README.md',
    'head -5 README.md',
    'tail -5 README.md',
    'wc -l README.md',
    'stat README.md',
    'file README.md',
    'pwd',
  ]) {
    assert.equal(allowed(guardFn, 'bash', command), true, command);
  }
  for (const command of [
    'rm -rf foo',
    'mv a b',
    'cp a b',
    'touch file',
    'mkdir dir',
    'git commit -m x',
    'git push',
    'git checkout -b x',
    'git branch x',
    'git reset --hard',
    'git clean -fd',
    'git add file',
    'git rm file',
    'openspec archive add-dsh-opsx-modes',
    'openspec update',
    'openspec new change x',
    'cat a > b',
    'cat a >> b',
    'cat a | grep b',
    'cat a; rm b',
    'cat $(echo x)',
    'cat `echo x`',
    'bash -c ls',
    'sh -c ls',
    'env ls',
    'python3 -c "print(1)"',
    'find . -delete',
    'find . -exec cat {} ;',
    'find . -fprint out.txt',
    'git -c core.pager=cat status',
    'git diff --output=out.patch',
    'rg --pre=./evil foo',
    'echo hi',
  ]) {
    assert.equal(allowed(guardFn, 'bash', command), false, command);
    const denial = guardFn({ name: 'bash', arguments: { command } });
    assert.match(denial, /opsx-review/, command);
  }
});

test('preset scope hides host tools that are not in the mode allowlist', () => {
  const host = [
    'browser_click',
    'engram_search',
    'studio_make',
    'nb_run',
    'read',
    'bash',
    'run_code',
    'list_subagent_models',
  ];
  for (const mode of Object.keys(guard.MODE_ALLOWLISTS)) {
    const { state, visible } = scopedHarness(mode, {
      hostTools: host,
      presetTools: ['read', 'glob', 'grep', 'tool_preset_local'],
    });
    const visibleNames = visible();
    const allow = new Set(guard.MODE_ALLOWLISTS[mode]);
    // Inherited host registrations outside the mode allowlist are masked; an
    // allowlisted host capability (notably the Windows `pwsh` counterpart) is
    // not masked, while preset-local rows shadow same-named globals. The
    // reserved PTC transport is not a host registration and restrict() rejects
    // its name; the monotonic guard, not the mask, governs it.
    for (const name of host) {
      if (name === 'run_code') {
        assert.equal(state.restriction.has(name), false, `${mode} must not deny run_code`);
        continue;
      }
      assert.equal(
        state.restriction.has(name),
        !allow.has(name),
        `${mode} mask for ${name}`,
      );
      if (!allow.has(name)) {
        assert.equal(visibleNames.has(name), false, `${mode} must hide ${name}`);
      }
    }
    for (const name of ['browser_click', 'engram_search', 'studio_make', 'nb_run']) {
      assert.equal(visibleNames.has(name), false, `${mode} must hide ${name}`);
    }
    // Preset-local rows stay visible because the mask covers only inherited
    // global registrations, not the preset's own scoped registrations.
    for (const name of ['tool_preset_local']) {
      assert.equal(visibleNames.has(name), true, `${mode} preset-local ${name}`);
    }
    assert.equal(state.restrictions, 1, `${mode} initial restrict count`);
    assert.equal(state.restriction.size > 0, true, `${mode} non-empty deny`);
  }
});

test('host tools registered after startup are hidden on tools/change', () => {
  const { state, visible, addHost } = scopedHarness('opsx-implementer', {
    hostTools: ['browser_click', 'engram_search'],
    presetTools: ['read', 'write', 'bash'],
  });
  assert.equal(visible().has('studio_make'), false);
  addHost('studio_make');
  assert.equal(visible().has('studio_make'), false, 'new host tool must be hidden');
  assert.equal(state.restrictions, 2, 'changed host set refreshes one restriction');
  assert.equal(state.restriction.has('studio_make'), true);
  assert.equal(state.restriction.has('runtime_bash'), false);
  // Another tools/change with the same host set must not churn restrictions.
  for (const listener of [...state.listeners]) listener();
  assert.equal(state.restrictions, 2, 'identical host set must not re-restrict');
  assert.equal(state.restriction.size, 3);
});

test('cleanup lifts the restriction and detached listener', () => {
  const { state } = scopedHarness('opsx-review', {
    hostTools: ['browser_click', 'read'],
    presetTools: ['bash'],
  });
  assert.equal(state.restriction.size > 0, true);
  for (const cleanup of state.cleanup) cleanup();
  assert.equal(state.restriction, null);
  assert.equal(state.listeners.size, 0);
});

test('host hiding disabled without restrict keeps the fail-closed guard', () => {
  const guards = [];
  const ctx = {
    tools: {
      guard(fn) { guards.push(fn); return () => {}; },
    },
  };
  guard.apply(ctx, { mode: 'opsx-implementer' });
  assert.equal(guards.length, 1);
  assert.equal(guards[0]({ name: 'browser_click', arguments: {} }) !== undefined, true);
});

test('orchestrator delegation without an explicit route is denied', () => {
  const guardFn = install('opsx-orchestrator');
  const deniedArgs = [
    {},
    { provider: 'p' },
    { model: 'm' },
    { provider: '', model: 'm' },
    { provider: 'p', model: '  ' },
    { provider: 42, model: 'm' },
    { reasoning_effort: 'high' },
  ];
  for (const name of [
    'delegate_change_writer',
    'delegate_implementer',
    'delegate_review',
    'delegate_archiver',
    'delegate_integration_auditor',
    'delegate_repo_hygiene',
    'delegate_split_materializer',
    'delegate_explore',
  ]) {
    for (const args of deniedArgs) {
      const denial = guardFn({ name, arguments: args });
      assert.notEqual(denial, undefined, `${name} ${JSON.stringify(args)}`);
      assert.match(denial, /explicit/, `${name} ${JSON.stringify(args)}`);
      assert.match(denial, /list_subagent_models/, `${name} ${JSON.stringify(args)}`);
    }
    assert.equal(
      guardFn({ name, arguments: { provider: 'p', model: 'm' } }),
      undefined,
      `${name} with explicit route`,
    );
    assert.equal(
      guardFn({ name, arguments: { provider: 'p', model: 'm', reasoning_effort: 'high' } }),
      undefined,
      `${name} with explicit route and effort`,
    );
  }
  // The generic subagent tools are not mounted in the orchestrator at all;
  // the route check covers their names if a future mount adds them.
  for (const name of ['subagent', 'subagent_fork']) {
    assert.match(guardFn({ name, arguments: {} }), /not available in this mode/, name);
  }
  // The denial names the orchestrator mode, like every guard refusal.
  assert.match(guardFn({ name: 'delegate_explore', arguments: {} }), /opsx-orchestrator/);
});

test('route requirement does not leak into worker modes', () => {
  // Workers mount no delegation tools at all; the route check only ever
  // fires in the orchestrator, where delegation is allowed.
  for (const mode of ['opsx-implementer', 'opsx-review', 'opsx-explore']) {
    const guardFn = install(mode);
    assert.equal(guardFn({ name: 'delegate_implementer', arguments: {} }) !== undefined, true, mode);
    assert.equal(guardFn({ name: 'delegate_implementer', arguments: { provider: 'p', model: 'm' } }) !== undefined, true, mode);
  }
});

test('pwsh uses the same read-only classifier', () => {
  const guardFn = install('opsx-explore');
  assert.equal(allowed(guardFn, 'pwsh', 'git status'), true);
  assert.equal(allowed(guardFn, 'pwsh', 'openspec validate add-dsh-opsx-modes --strict'), true);
  for (const command of ['Remove-Item x', 'Set-Content a b', 'git commit -m x', 'Get-Content a > b', 'Get-ChildItem; Remove-Item x']) {
    assert.equal(allowed(guardFn, 'pwsh', command), false, command);
  }
});

test('read-only refusals name an actionable retry, not just the denied text', () => {
  const guardFn = install('opsx-explore');
  const branch = guardFn({ name: 'bash', arguments: { command: 'git branch --show-current' } });
  assert.match(branch, /git subcommand branch is not read-only/);
  assert.match(branch, /git rev-parse --abbrev-ref HEAD/);
  assert.match(branch, /git status --porcelain=v2 --branch/);
  assert.match(branch, /opsx-explore/);
  const compound = guardFn({ name: 'bash', arguments: { command: 'pwd; git status' } });
  assert.match(compound, /shell metacharacter/);
  assert.match(compound, /one simple command per call/);
  const revlist = guardFn({ name: 'bash', arguments: { command: 'git rev-list HEAD' } });
  assert.match(revlist, /git log/);
  const removed = guardFn({ name: 'bash', arguments: { command: 'sed -n 1p README.md' } });
  assert.match(removed, /one of the allowlisted read-only commands/);
});

test('unknown modes fail closed', () => {
  const guardFn = install('opsx-unknown');
  assert.equal(allowed(guardFn, 'read'), false);
  assert.match(guardFn({ name: 'read' }), /unknown OPSX mode/);
});
