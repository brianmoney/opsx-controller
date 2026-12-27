import assert from 'node:assert/strict';
import test from 'node:test';
import { pathToFileURL } from 'node:url';

const moduleUrl = pathToFileURL(
  new URL('../../adapters/dsh/opsx-modes/index.js', import.meta.url).pathname,
).href;
const guard = await import(moduleUrl);

function install(mode) {
  const guards = [];
  const ctx = {
    tools: {
      guard(fn) {
        guards.push(fn);
        return () => {};
      },
    },
  };
  guard.apply(ctx, { mode });
  assert.equal(guards.length, 1, `${mode} must register one monotonic guard`);
  return guards[0];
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

test('unknown modes fail closed', () => {
  const guardFn = install('opsx-unknown');
  assert.equal(allowed(guardFn, 'read'), false);
  assert.match(guardFn({ name: 'read' }), /unknown OPSX mode/);
});
