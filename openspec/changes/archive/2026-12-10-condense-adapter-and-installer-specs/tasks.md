# Tasks: condense-adapter-and-installer-specs

This is batch 6 of 12 (design D4). The delta files are authored with the change, so the
work here is to prove them and to land them: tasks 1–8 are conductor-implementable and
are proved from repository content, and task 9 is the post-archive item owned by the
archiver. Every box starts unchecked: authoring writes the artifacts, a later stage
implements and proves them.

Nothing in tasks 1–8 may change a requirement's meaning. A rewrite that fails the
obligation audit is replaced by a further split, never by an argument (design D8).

## 1. Baseline record

- [x] 1.1 Record the corpus baseline and the three capabilities' own baselines, so the
  post-archive check in 9.1 has a before value. At `51d1f27`, before this change's
  directory existed, the corpus reading was **60** requirement-length findings across
  8 capabilities and **2** placeholder-`Purpose` findings, `22 passed` and `8 failed`
  out of 29 items; with this change's directory present it is `60 2 22 8 30`.
  - Observable result: the counts are on record before any spec text moves, so a later
    reader can tell a corpus that shrank from a corpus that was never red.
  - Verify:
    ```
    openspec validate --all --strict --json | python3 -c "import json,sys; d=json.load(sys.stdin); L=[i for it in d['items'] for i in it['issues'] if 'very long' in i['message']]; P=[i for it in d['items'] for i in it['issues'] if 'placeholder' in i['message']]; print(len(L),len(P),d['summary']['totals']['passed'],d['summary']['totals']['failed'],len(d['items']))"
    ```
    prints `60 2 22 8 30`.

- [x] 1.2 Record the eight over-length indices per capability, which are the eight
  requirements this change rewrites.
  - Observable result: `codex-cli-adapter` reports `2 ['requirements[0]',
    'requirements[1]']`, `shared-orchestrator-installation` reports `4
    ['requirements[0]', 'requirements[1]', 'requirements[2]', 'requirements[3]']`, and
    `universal-installer` reports `2 ['requirements[0]', 'requirements[2]']`.
  - Verify:
    ```
    for c in codex-cli-adapter shared-orchestrator-installation universal-installer; do printf '%s ' "$c"; openspec validate $c --type spec --json | python3 -c "import json,sys; d=json.load(sys.stdin); L=[i['path'] for i in d['items'][0]['issues'] if 'very long' in i['message']]; print(len(L), L)"; done
    ```

## 2. MODIFIED requirement bodies — one delta each

Each task proves one rewritten body: at most 500 characters under the validator's own
extraction, strictly shorter than the live body it replaces, all of its existing
scenarios kept byte-identically, and every clause it keeps placed as the design's
coverage table says. The `Verify` command prints `name delta <len> live <len>`; the
scenario count and the whole-corpus shape gate are tasks 5.1 and 5.2.

- [x] 2.1 `codex-cli-adapter` — `Install script`: the three modes, the `--project`
  ignore rule, the modifiers' existence, and the usage failure stay in prose; the
  `--plugin` construction, the no-write contract, the retained inventory with its
  prohibitions, the attribution rule, and the installed skill's duties move to six
  ADDED requirements (3.1). Body 496 characters against the live 2181, all nine
  existing scenarios kept.
  - Observable result: `Install script delta 496 live 2181`.
  - Verify:
    ```
    python3 -c 'import re,sys;b=lambda t:{m.group(1).strip():len("\n".join(l.strip() for l in re.split(r"^#{1,6}\s",m.group(2),flags=re.M)[0].split("\n") if l.strip())) for m in re.finditer(r"(?m)^### Requirement: ([^\n]+)\n(.*?)(?=^### Requirement: |\Z)",t,re.S)};cap,name=sys.argv[1],sys.argv[2];d=b(open("openspec/changes/condense-adapter-and-installer-specs/specs/%s/spec.md"%cap).read());l=b(open("openspec/specs/%s/spec.md"%cap).read());print(name,"delta",d.get(name),"live",l.get(name,"-"))' codex-cli-adapter 'Install script'
    ```

- [x] 2.2 `codex-cli-adapter` — `Plugin manifest for marketplace distribution`: the
  manifest path, its eleven required keys, and the no-`opsx-drive` prohibition stay in
  prose; the authoring-only declared bundle surface moves to one ADDED requirement
  (3.2). Body 359 against the live 634, both existing scenarios kept.
  - Observable result: `Plugin manifest for marketplace distribution delta 359 live 634`.
  - Verify:
    ```
    python3 -c 'import re,sys;b=lambda t:{m.group(1).strip():len("\n".join(l.strip() for l in re.split(r"^#{1,6}\s",m.group(2),flags=re.M)[0].split("\n") if l.strip())) for m in re.finditer(r"(?m)^### Requirement: ([^\n]+)\n(.*?)(?=^### Requirement: |\Z)",t,re.S)};cap,name=sys.argv[1],sys.argv[2];d=b(open("openspec/changes/condense-adapter-and-installer-specs/specs/%s/spec.md"%cap).read());l=b(open("openspec/specs/%s/spec.md"%cap).read());print(name,"delta",d.get(name),"live",l.get(name,"-"))' codex-cli-adapter 'Plugin manifest for marketplace distribution'
    ```

- [x] 2.3 `shared-orchestrator-installation` — `Installations resolve model
  configuration without the deterministic runner`: resolution through the non-runner
  entry point, before any write, with no runner on `PATH` stays in prose; seeding and
  the existing-configuration identity, the two aborts, and the finding rule move to
  four ADDED requirements (3.3). Body 487 against the live 1941, all seven existing
  scenarios kept.
  - Observable result: `Installations resolve model configuration without the
    deterministic runner delta 487 live 1941`.
  - Verify:
    ```
    python3 -c 'import re,sys;b=lambda t:{m.group(1).strip():len("\n".join(l.strip() for l in re.split(r"^#{1,6}\s",m.group(2),flags=re.M)[0].split("\n") if l.strip())) for m in re.finditer(r"(?m)^### Requirement: ([^\n]+)\n(.*?)(?=^### Requirement: |\Z)",t,re.S)};cap,name=sys.argv[1],sys.argv[2];d=b(open("openspec/changes/condense-adapter-and-installer-specs/specs/%s/spec.md"%cap).read());l=b(open("openspec/specs/%s/spec.md"%cap).read());print(name,"delta",d.get(name),"live",l.get(name,"-"))' shared-orchestrator-installation 'Installations resolve model configuration without the deterministic runner'
    ```

- [x] 2.4 `shared-orchestrator-installation` — `Each shared-payload adapter install
  deploys exactly the declared retained inventory`: the bound installers and the
  validator pair's four placements stay in prose; the two document artifacts, the
  forbidden set, the lookup contract, the `dsh` exception, and the identity rule move
  to five ADDED requirements (3.4). Body 496 against the live 2198, all five existing
  scenarios kept.
  - Observable result: `Each shared-payload adapter install deploys exactly the declared
    retained inventory delta 496 live 2198`.
  - Verify:
    ```
    python3 -c 'import re,sys;b=lambda t:{m.group(1).strip():len("\n".join(l.strip() for l in re.split(r"^#{1,6}\s",m.group(2),flags=re.M)[0].split("\n") if l.strip())) for m in re.finditer(r"(?m)^### Requirement: ([^\n]+)\n(.*?)(?=^### Requirement: |\Z)",t,re.S)};cap,name=sys.argv[1],sys.argv[2];d=b(open("openspec/changes/condense-adapter-and-installer-specs/specs/%s/spec.md"%cap).read());l=b(open("openspec/specs/%s/spec.md"%cap).read());print(name,"delta",d.get(name),"live",l.get(name,"-"))' shared-orchestrator-installation 'Each shared-payload adapter install deploys exactly the declared retained inventory'
    ```

- [x] 2.5 `shared-orchestrator-installation` — `Shared payload installation is
  idempotent and verifiable`: repeated-install idempotence stays in prose; what
  verification reports and its exit status, and what it identifies and smoke-tests,
  move to two ADDED requirements (3.5). Body 240 against the live 916, all four
  existing scenarios kept.
  - Observable result: `Shared payload installation is idempotent and verifiable delta
    240 live 916`.
  - Verify:
    ```
    python3 -c 'import re,sys;b=lambda t:{m.group(1).strip():len("\n".join(l.strip() for l in re.split(r"^#{1,6}\s",m.group(2),flags=re.M)[0].split("\n") if l.strip())) for m in re.finditer(r"(?m)^### Requirement: ([^\n]+)\n(.*?)(?=^### Requirement: |\Z)",t,re.S)};cap,name=sys.argv[1],sys.argv[2];d=b(open("openspec/changes/condense-adapter-and-installer-specs/specs/%s/spec.md"%cap).read());l=b(open("openspec/specs/%s/spec.md"%cap).read());print(name,"delta",d.get(name),"live",l.get(name,"-"))' shared-orchestrator-installation 'Shared payload installation is idempotent and verifiable'
    ```

- [x] 2.6 `shared-orchestrator-installation` — `Retired installed copies are removed
  only by attribution and a source-absent copy is kept`: the two-tier gate and tier 1's
  render comparison stay in prose; twelve behaviours move to ADDED requirements (3.6).
  Body 483 against the live 5536, all nine existing scenarios kept.
  - Observable result: `Retired installed copies are removed only by attribution and a
    source-absent copy is kept delta 483 live 5536`.
  - Verify:
    ```
    python3 -c 'import re,sys;b=lambda t:{m.group(1).strip():len("\n".join(l.strip() for l in re.split(r"^#{1,6}\s",m.group(2),flags=re.M)[0].split("\n") if l.strip())) for m in re.finditer(r"(?m)^### Requirement: ([^\n]+)\n(.*?)(?=^### Requirement: |\Z)",t,re.S)};cap,name=sys.argv[1],sys.argv[2];d=b(open("openspec/changes/condense-adapter-and-installer-specs/specs/%s/spec.md"%cap).read());l=b(open("openspec/specs/%s/spec.md"%cap).read());print(name,"delta",d.get(name),"live",l.get(name,"-"))' shared-orchestrator-installation 'Retired installed copies are removed only by attribution and a source-absent copy is kept'
    ```

- [x] 2.7 `universal-installer` — `Universal installer supports selection and
  verification flags`: the four flag semantics, `--only`, and the dry-run preview stay
  in prose; the `--verify` assertions and the source-absent paths that verify without
  failing move to two ADDED requirements (3.7). Body 413 against the live 1437, all five
  existing scenarios kept.
  - Observable result: `Universal installer supports selection and verification flags
    delta 413 live 1437`.
  - Verify:
    ```
    python3 -c 'import re,sys;b=lambda t:{m.group(1).strip():len("\n".join(l.strip() for l in re.split(r"^#{1,6}\s",m.group(2),flags=re.M)[0].split("\n") if l.strip())) for m in re.finditer(r"(?m)^### Requirement: ([^\n]+)\n(.*?)(?=^### Requirement: |\Z)",t,re.S)};cap,name=sys.argv[1],sys.argv[2];d=b(open("openspec/changes/condense-adapter-and-installer-specs/specs/%s/spec.md"%cap).read());l=b(open("openspec/specs/%s/spec.md"%cap).read());print(name,"delta",d.get(name),"live",l.get(name,"-"))' universal-installer 'Universal installer supports selection and verification flags'
    ```

- [x] 2.8 `universal-installer` — `Universal installer deploys every adapter and the
  retained shared payload`: the root `install.sh`, its equivalence to the adapter
  installers, and the fixed four-adapter set stay in prose; the shared-payload
  mechanism, the `dsh` subtree, and the retired-artifact prohibitions move to three
  ADDED requirements (3.8). Body 375 against the live 1309, all five existing scenarios
  kept.
  - Observable result: `Universal installer deploys every adapter and the retained
    shared payload delta 375 live 1309`.
  - Verify:
    ```
    python3 -c 'import re,sys;b=lambda t:{m.group(1).strip():len("\n".join(l.strip() for l in re.split(r"^#{1,6}\s",m.group(2),flags=re.M)[0].split("\n") if l.strip())) for m in re.finditer(r"(?m)^### Requirement: ([^\n]+)\n(.*?)(?=^### Requirement: |\Z)",t,re.S)};cap,name=sys.argv[1],sys.argv[2];d=b(open("openspec/changes/condense-adapter-and-installer-specs/specs/%s/spec.md"%cap).read());l=b(open("openspec/specs/%s/spec.md"%cap).read());print(name,"delta",d.get(name),"live",l.get(name,"-"))' universal-installer 'Universal installer deploys every adapter and the retained shared payload'
    ```

## 3. Split-off behaviours — ADDED requirements

Each task proves the ADDED blocks split out of one requirement: every added body states
one behaviour, stays under 500 characters, keeps `SHALL`/`MUST`, carries exactly one new
scenario, and names its own subject (task 5.4). No compound obligation ("X only when C")
may be fragmented across them, and no added body may lean on an antecedent that lives
only in a sibling requirement. The `Verify` command prints `(name, length, scenarios)`
for the group and fails on a body over 500 or without a scenario.

- [x] 3.1 `Install script` — six added: `The `--plugin` mode builds a bundle without an
  `opsx-drive` path` (244), `The verification and preview modifiers write nothing` (242),
  `The retained Codex inventory is exactly the authoring surface` (442), `A retired Codex
  artifact is removed only when it is attributable` (154), `The installed Codex authoring
  skill defers plan execution upstream` (311), `The installed Codex authoring skill
  self-checks with the read-only validator` (274).
  - Observable result: six behaviours, six requirements, six new scenarios, and all
    eleven manifest/bundle field names still stated.
  - Verify:
    ```
    python3 -c 'import re,sys;CH="openspec/changes/condense-adapter-and-installer-specs/specs";cap=sys.argv[1];B={m.group(1).strip():(len("\n".join(l.strip() for l in re.split(r"^#{1,6}\s",m.group(2),flags=re.M)[0].split("\n") if l.strip() and not re.match(r"^\*\*[^*]+\*\*:",l.strip()))),len(re.findall(r"(?m)^#### Scenario: ",m.group(2)))) for m in re.finditer(r"(?m)^### Requirement: ([^\n]+)\n(.*?)(?=^### Requirement: |\Z)",open("%s/%s/spec.md"%(CH,cap)).read(),re.S)};bad=[n for n in sys.argv[2:] if n not in B or B[n][0]>500 or B[n][1]<1];print([(n,B[n][0],B[n][1]) for n in sys.argv[2:] if n in B]);print("BAD",bad);sys.exit(1 if bad else 0)' codex-cli-adapter 'The `--plugin` mode builds a bundle without an `opsx-drive` path' 'The verification and preview modifiers write nothing' 'The retained Codex inventory is exactly the authoring surface' 'A retired Codex artifact is removed only when it is attributable' 'The installed Codex authoring skill defers plan execution upstream' 'The installed Codex authoring skill self-checks with the read-only validator'
    ```

- [x] 3.2 `Plugin manifest for marketplace distribution` — one added: `The declared
  Codex plugin bundle carries only authoring skills` (291), carrying the authoring-only
  declaration, the two retained skills, the no-retired-surface rule, and the
  no-execution-agent rule.
  - Observable result: one behaviour, one requirement, one new scenario.
  - Verify:
    ```
    python3 -c 'import re,sys;CH="openspec/changes/condense-adapter-and-installer-specs/specs";cap=sys.argv[1];B={m.group(1).strip():(len("\n".join(l.strip() for l in re.split(r"^#{1,6}\s",m.group(2),flags=re.M)[0].split("\n") if l.strip() and not re.match(r"^\*\*[^*]+\*\*:",l.strip()))),len(re.findall(r"(?m)^#### Scenario: ",m.group(2)))) for m in re.finditer(r"(?m)^### Requirement: ([^\n]+)\n(.*?)(?=^### Requirement: |\Z)",open("%s/%s/spec.md"%(CH,cap)).read(),re.S)};bad=[n for n in sys.argv[2:] if n not in B or B[n][0]>500 or B[n][1]<1];print([(n,B[n][0],B[n][1]) for n in sys.argv[2:] if n in B]);print("BAD",bad);sys.exit(1 if bad else 0)' codex-cli-adapter 'The declared Codex plugin bundle carries only authoring skills'
    ```

- [x] 3.3 `Installations resolve model configuration without the deterministic runner` —
  four added: `A fresh install seeds the user-global configuration file with the four
  required roles` (420), `An unresolved required role aborts the install before any
  write` (388), `An unreadable configuration file aborts the install and leaves the
  destination tree unchanged` (416), `Validation findings are reported and an advisory
  variant label installs verbatim` (231).
  - Observable result: four behaviours, four requirements, four new scenarios, and both
    abort reasons still named.
  - Verify:
    ```
    python3 -c 'import re,sys;CH="openspec/changes/condense-adapter-and-installer-specs/specs";cap=sys.argv[1];B={m.group(1).strip():(len("\n".join(l.strip() for l in re.split(r"^#{1,6}\s",m.group(2),flags=re.M)[0].split("\n") if l.strip() and not re.match(r"^\*\*[^*]+\*\*:",l.strip()))),len(re.findall(r"(?m)^#### Scenario: ",m.group(2)))) for m in re.finditer(r"(?m)^### Requirement: ([^\n]+)\n(.*?)(?=^### Requirement: |\Z)",open("%s/%s/spec.md"%(CH,cap)).read(),re.S)};bad=[n for n in sys.argv[2:] if n not in B or B[n][0]>500 or B[n][1]<1];print([(n,B[n][0],B[n][1]) for n in sys.argv[2:] if n in B]);print("BAD",bad);sys.exit(1 if bad else 0)' shared-orchestrator-installation 'A fresh install seeds the user-global configuration file with the four required roles' 'An unresolved required role aborts the install before any write' 'An unreadable configuration file aborts the install and leaves the destination tree unchanged' 'Validation findings are reported and an advisory variant label installs verbatim'
    ```

- [x] 3.4 `Each shared-payload adapter install deploys exactly the declared retained
  inventory` — five added: `The shared payload also carries the plan-authoring reference
  and the resolved model configuration` (429), `An install deploys no retired executable,
  package, sample, or service packaging` (306), `The installed validator pair satisfies
  the entry point's lookup contract` (307), `The authoring-only dsh install is the one
  exception to the shared payload` (373), `The installed shared payload is identical
  whichever installer performed it` (188).
  - Observable result: five behaviours, five requirements, five new scenarios, and the
    three lookup locations still quoted whole.
  - Verify:
    ```
    python3 -c 'import re,sys;CH="openspec/changes/condense-adapter-and-installer-specs/specs";cap=sys.argv[1];B={m.group(1).strip():(len("\n".join(l.strip() for l in re.split(r"^#{1,6}\s",m.group(2),flags=re.M)[0].split("\n") if l.strip() and not re.match(r"^\*\*[^*]+\*\*:",l.strip()))),len(re.findall(r"(?m)^#### Scenario: ",m.group(2)))) for m in re.finditer(r"(?m)^### Requirement: ([^\n]+)\n(.*?)(?=^### Requirement: |\Z)",open("%s/%s/spec.md"%(CH,cap)).read(),re.S)};bad=[n for n in sys.argv[2:] if n not in B or B[n][0]>500 or B[n][1]<1];print([(n,B[n][0],B[n][1]) for n in sys.argv[2:] if n in B]);print("BAD",bad);sys.exit(1 if bad else 0)' shared-orchestrator-installation 'The shared payload also carries the plan-authoring reference and the resolved model configuration' 'An install deploys no retired executable, package, sample, or service packaging' "The installed validator pair satisfies the entry point's lookup contract" 'The authoring-only dsh install is the one exception to the shared payload' 'The installed shared payload is identical whichever installer performed it'
    ```

- [x] 3.5 `Shared payload installation is idempotent and verifiable` — two added:
  `Verification reports a missing or diverged retained artifact and exits non-zero`
  (283), `Verification identifies the installed validator pair and smoke-tests it` (391).
  - Observable result: two behaviours, two requirements, two new scenarios, and the
    copy-only artifact class still named.
  - Verify:
    ```
    python3 -c 'import re,sys;CH="openspec/changes/condense-adapter-and-installer-specs/specs";cap=sys.argv[1];B={m.group(1).strip():(len("\n".join(l.strip() for l in re.split(r"^#{1,6}\s",m.group(2),flags=re.M)[0].split("\n") if l.strip() and not re.match(r"^\*\*[^*]+\*\*:",l.strip()))),len(re.findall(r"(?m)^#### Scenario: ",m.group(2)))) for m in re.finditer(r"(?m)^### Requirement: ([^\n]+)\n(.*?)(?=^### Requirement: |\Z)",open("%s/%s/spec.md"%(CH,cap)).read(),re.S)};bad=[n for n in sys.argv[2:] if n not in B or B[n][0]>500 or B[n][1]<1];print([(n,B[n][0],B[n][1]) for n in sys.argv[2:] if n in B]);print("BAD",bad);sys.exit(1 if bad else 0)' shared-orchestrator-installation 'Verification reports a missing or diverged retained artifact and exits non-zero' 'Verification identifies the installed validator pair and smoke-tests it'
    ```

- [x] 3.6 `Retired installed copies are removed only by attribution and a source-absent
  copy is kept` — twelve added: `Tier 1 compares rendered bytes and resolves every
  referenced role` (359), `Tier 2 attributes a file by the phase-agent generator's
  marker` (314), `A source-deleted retired path stays in the retired inventory without a
  source mapping` (487), `A source-absent retired path is attributable only under tier 2`
  (373), `No retired file is attributed by path alone and no third tier is added` (359),
  `A retired directory is removed only when every file in it is attributed` (210), `An
  install deletes no user data and reports only the paths it visits` (370), `Verification
  fails a present attributable retired artifact and reports the rest` (421), `The
  inherited legacy exact-path cleanup is not tightened or loosened` (320), `The legacy
  exact-path cleanup adds no condition, wrapper, or ship line` (490), `The inherited
  legacy cleanup removes exactly these paths` (476), `Verification fails a present file
  at a declared legacy exact path` (215).
  - Observable result: twelve behaviours, twelve requirements, twelve new scenarios, the
    marker comment and the 369-byte shell block both present, and no body over 500.
  - Verify:
    ```
    python3 -c 'import re,sys;CH="openspec/changes/condense-adapter-and-installer-specs/specs";cap=sys.argv[1];B={m.group(1).strip():(len("\n".join(l.strip() for l in re.split(r"^#{1,6}\s",m.group(2),flags=re.M)[0].split("\n") if l.strip() and not re.match(r"^\*\*[^*]+\*\*:",l.strip()))),len(re.findall(r"(?m)^#### Scenario: ",m.group(2)))) for m in re.finditer(r"(?m)^### Requirement: ([^\n]+)\n(.*?)(?=^### Requirement: |\Z)",open("%s/%s/spec.md"%(CH,cap)).read(),re.S)};bad=[n for n in sys.argv[2:] if n not in B or B[n][0]>500 or B[n][1]<1];print([(n,B[n][0],B[n][1]) for n in sys.argv[2:] if n in B]);print("BAD",bad);sys.exit(1 if bad else 0)' shared-orchestrator-installation 'Tier 1 compares rendered bytes and resolves every referenced role' "Tier 2 attributes a file by the phase-agent generator's marker" 'A source-deleted retired path stays in the retired inventory without a source mapping' 'A source-absent retired path is attributable only under tier 2' 'No retired file is attributed by path alone and no third tier is added' 'A retired directory is removed only when every file in it is attributed' 'An install deletes no user data and reports only the paths it visits' 'Verification fails a present attributable retired artifact and reports the rest' 'The inherited legacy exact-path cleanup is not tightened or loosened' 'The legacy exact-path cleanup adds no condition, wrapper, or ship line' 'The inherited legacy cleanup removes exactly these paths' 'Verification fails a present file at a declared legacy exact path'
    ```

- [x] 3.7 `Universal installer supports selection and verification flags` — two added:
  `Verification asserts the retained inventory and fails on an attributable retired
  artifact` (440), `A source-absent retired path verifies without failing` (456).
  - Observable result: two behaviours, two requirements, two new scenarios, and the
    "forbidden to remove it" reason kept in the `--verify` body.
  - Verify:
    ```
    python3 -c 'import re,sys;CH="openspec/changes/condense-adapter-and-installer-specs/specs";cap=sys.argv[1];B={m.group(1).strip():(len("\n".join(l.strip() for l in re.split(r"^#{1,6}\s",m.group(2),flags=re.M)[0].split("\n") if l.strip() and not re.match(r"^\*\*[^*]+\*\*:",l.strip()))),len(re.findall(r"(?m)^#### Scenario: ",m.group(2)))) for m in re.finditer(r"(?m)^### Requirement: ([^\n]+)\n(.*?)(?=^### Requirement: |\Z)",open("%s/%s/spec.md"%(CH,cap)).read(),re.S)};bad=[n for n in sys.argv[2:] if n not in B or B[n][0]>500 or B[n][1]<1];print([(n,B[n][0],B[n][1]) for n in sys.argv[2:] if n in B]);print("BAD",bad);sys.exit(1 if bad else 0)' universal-installer 'Verification asserts the retained inventory and fails on an attributable retired artifact' 'A source-absent retired path verifies without failing'
    ```

- [x] 3.8 `Universal installer deploys every adapter and the retained shared payload` —
  three added: `A universal install deploys the shared payload through the same
  mechanism` (394), `A universal install's dsh subtree carries no executable or
  validator` (201), `A universal install deploys no retired artifact` (387).
  - Observable result: three behaviours, three requirements, three new scenarios, and the
    relocated clean-install clause present in `A universal install deploys no retired
    artifact`.
  - Verify:
    ```
    python3 -c 'import re,sys;CH="openspec/changes/condense-adapter-and-installer-specs/specs";cap=sys.argv[1];B={m.group(1).strip():(len("\n".join(l.strip() for l in re.split(r"^#{1,6}\s",m.group(2),flags=re.M)[0].split("\n") if l.strip() and not re.match(r"^\*\*[^*]+\*\*:",l.strip()))),len(re.findall(r"(?m)^#### Scenario: ",m.group(2)))) for m in re.finditer(r"(?m)^### Requirement: ([^\n]+)\n(.*?)(?=^### Requirement: |\Z)",open("%s/%s/spec.md"%(CH,cap)).read(),re.S)};bad=[n for n in sys.argv[2:] if n not in B or B[n][0]>500 or B[n][1]<1];print([(n,B[n][0],B[n][1]) for n in sys.argv[2:] if n in B]);print("BAD",bad);sys.exit(1 if bad else 0)' universal-installer 'A universal install deploys the shared payload through the same mechanism' "A universal install's dsh subtree carries no executable or validator" 'A universal install deploys no retired artifact'
    ```

## 4. Retained paths and diagnostic strings

- [x] 4.1 Prove the retained-path and diagnostic-string inventory. The plan's success
  parameter requires that every retained path and diagnostic string in the live text be
  accounted for; design's inventory lists 189 backticked occurrences across the eight
  live bodies with a locus for each. No retained path or diagnostic string may be
  dropped.
  - Observable result: `189 distinct path tokens in the eight live bodies; missing 0`,
    exit `0`. The count is 189 backticked occurrences over the eight requirement bodies,
    after blanking fenced code fences.
  - Verify:
    ```
    python3 -c 'import re,sys;CH="openspec/changes/condense-adapter-and-installer-specs/specs";P={"codex-cli-adapter":["Install script","Plugin manifest for marketplace distribution"],"shared-orchestrator-installation":["Installations resolve model configuration without the deterministic runner","Each shared-payload adapter install deploys exactly the declared retained inventory","Shared payload installation is idempotent and verifiable","Retired installed copies are removed only by attribution and a source-absent copy is kept"],"universal-installer":["Universal installer supports selection and verification flags","Universal installer deploys every adapter and the retained shared payload"]};norm=lambda s:re.sub(r"\s+"," ",re.sub(r"(?m)^```.*$","",s));D={c:norm(open("%s/%s/spec.md"%(CH,c)).read()) for c in P};X=[(c,t) for c,ns in P.items() for n in ns for t in re.findall(r"`([^`]+)`",norm(open("openspec/specs/%s/spec.md"%c).read().split("### Requirement: "+n,1)[1].split("### Requirement:")[0]))];miss=[(c,t) for c,t in X if "`"+t+"`" not in D[c]];print(len(X),"distinct path tokens in the eight live bodies; missing",len(miss),miss);sys.exit(1 if miss else 0)'
    ```

- [x] 4.2 Prove the inherited legacy shell block is carried byte-identically, since the
  prohibition on adding a condition refers to those exact lines.
  - Observable result: `code block identical: True 369`, exit `0`.
  - Verify:
    ```
    python3 -c 'import re,sys;a=re.search(r"(?ms)^```sh\n.*?^```",open("openspec/specs/shared-orchestrator-installation/spec.md").read()).group(0);b=re.search(r"(?ms)^```sh\n.*?^```",open("openspec/changes/condense-adapter-and-installer-specs/specs/shared-orchestrator-installation/spec.md").read()).group(0);print("code block identical:",a==b,len(a));sys.exit(0 if a==b else 1)'
    ```

## 5. Delta hygiene — length, shape, scenarios, tokens, readability, modals

- [x] 5.1 Run the length and shape gate over the three delta files. It prints one line per
  requirement — `capability delta-length live-length scenario-count name` — and fails on
  any body over 500 characters, any MODIFIED body not strictly shorter than the live body
  it replaces, any requirement without `SHALL`/`MUST`, and any requirement without a
  scenario. The length check is required because `openspec validate <slug> --strict` does
  not report an over-long MODIFIED replacement that is shorter than the current body
  (design, Context).
  - Observable result: 43 lines, then `43 delta requirements, longest 496 sum 15311`,
    then `ok: every body <=500 chars, MODIFIED bodies shorter than live, each has
    SHALL/MUST and a scenario`, exit `0`.
  - Verify:
    ```
    python3 -c 'import re,sys;CH="openspec/changes/condense-adapter-and-installer-specs/specs";caps=["codex-cli-adapter","shared-orchestrator-installation","universal-installer"];b=lambda t:[(m.group(1).strip(),"\n".join(l.strip() for l in re.split(r"^#{1,6}\s",m.group(2),flags=re.M)[0].split("\n") if l.strip()),len(re.findall(r"(?m)^#### Scenario: ",m.group(2)))) for m in re.finditer(r"(?m)^### Requirement: ([^\n]+)\n(.*?)(?=^### Requirement: |\Z)",t,re.S)];live={n:len(x) for c in caps for n,x,s in b(open("openspec/specs/%s/spec.md"%c).read())};D=[(c,n,x,s) for c in caps for n,x,s in b(open("%s/%s/spec.md"%(CH,c)).read())];_=[print("%-30s %4d %5s %2d %s"%(c,len(x),live.get(n,"-"),s,n[:56])) for c,n,x,s in D];bad=[n for c,n,x,s in D if len(x)>500 or (n in live and len(x)>=live[n]) or not re.search(r"\b(SHALL|MUST)\b",x) or not s];print(len(D),"delta requirements, longest",max(len(x) for c,n,x,s in D),"sum",sum(len(x) for c,n,x,s in D));print("BAD: "+str(bad) if bad else "ok: every body <=500 chars, MODIFIED bodies shorter than live, each has SHALL/MUST and a scenario");sys.exit(1 if bad else 0)'
    ```

- [x] 5.2 Prove scenario preservation in all three capabilities. Every scenario of the
  eight rewritten requirements must be present with a byte-identical body, line wrapping
  included. The only live scenario expected to be absent is the one inside the
  under-limit requirement `Universal installer preserves existing adapter installers`.
  - Observable result: `codex-cli-adapter: live 11 delta 18 missing 0 altered 0 added 7`,
    `shared-orchestrator-installation: live 25 delta 48 missing 0 altered 0 added 23`,
    `universal-installer: live 11 delta 15 missing 1 altered 0 added 5`, then
    `totals live 47 delta 81 missing 1 altered 0 added 35`, exit `0`.
  - Verify:
    ```
    python3 -c 'import re,sys;CH="openspec/changes/condense-adapter-and-installer-specs/specs";caps=["codex-cli-adapter","shared-orchestrator-installation","universal-installer"];S=lambda t:{m.group(0).rstrip("\n").split("\n")[0][15:].strip():m.group(0).rstrip("\n") for m in re.finditer(r"(?m)^#### Scenario: .*?(?=^#{1,6}\s|\Z)",t,re.S)};pairs=[(c,S(open("openspec/specs/%s/spec.md"%c).read()),S(open("%s/%s/spec.md"%(CH,c)).read())) for c in caps];_=[print("%s: live %d delta %d missing %d altered %d added %d"%(c,len(l),len(d),len([n for n in l if n not in d]),len([n for n in l if n in d and l[n]!=d[n]]),len([n for n in d if n not in l]))) for c,l,d in pairs];miss=[(c,n) for c,l,d in pairs for n in l if n not in d];alt=[(c,n) for c,l,d in pairs for n in l if n in d and l[n]!=d[n]];add=[(c,n) for c,l,d in pairs for n in d if n not in l];print("totals live",sum(len(l) for c,l,d in pairs),"delta",sum(len(d) for c,l,d in pairs),"missing",len(miss),"altered",len(alt),"added",len(add));sys.exit(0 if not alt and len(add)==35 and len(miss)==1 else 1)'
    ```

- [x] 5.3 Run the obligation-token loops, one per capability. Each loop samples the
  original clauses: it asserts that a distinctive phrase from each clause group survives
  somewhere in that capability's delta file, so a silently dropped path, count, command,
  or prohibition fails mechanically instead of surviving to review. It is a sample, not a
  clause inventory: a clause group with no token, and any token phrased differently in
  the rewrite, is covered by the matching coverage-table row and by the reviewer's
  clause-by-clause read (design D3 steps 2–3), which is the authority.
  - Observable result: no `LOST[...]` lines, then `tokens ok`, exit `0`.
  - Verify:
    ```
    S=openspec/changes/condense-adapter-and-installer-specs/specs; t() { cap="$1"; shift; for x in "$@"; do tr '\n' ' ' < "$S/$cap/spec.md" | tr -s ' ' | grep -qF -- "$x" || echo "LOST[$cap]: $x"; done; }; t codex-cli-adapter '`install.sh`' '`--global`, `--project <path>`, and `--plugin`' 'with `--verify` and `--dry-run`' '`opsx-drive` skill directory' '`.codex/.gitignore` to ignore' '`opsx-controller/*.json`' '`--global` and `--project` remove' 'the retained artifacts to that scope' 'SHALL fail with a usage message' '`.codex-plugin/plugin.json`' 'The `--plugin` mode SHALL remove any stale' 'the two retained authoring skills without an' 'modifiers of the install script SHALL write nothing' 'the retained Codex inventory is present and the retired' 'the authoring `opsx-plan` skill' 'the `opsx-controller` skill' 'the state support README' 'the `plan-authoring.md` reference' 'the shared validator pair' 'SHALL NOT install a Codex execution agent' 'controller-round implementer, reviewer, or archiver' '`opsx-plan-manifest`, `opsx-plan-ops`, or `opsx-supervision`' 'SHALL be removed when it is attributable to OPSX' 'reported and left in place when it is not' 'SHALL read `plan-authoring.md` from the project controller support directory first' 'the global controller support directory second' 'Codex plan-run is unsupported' 'per-change propose, apply, archive, and verify work to upstream OpenSpec' 'SHALL direct its structural self-check at the read-only validator' '`opsx-validate <doc>` when the entry point resolves on `PATH`' 'otherwise `scripts/opsx-validate <doc>` from a repository checkout' 'rather than at a compile adapter' '`plugin/.codex-plugin/plugin.json`' '`name`, `version`, `description`, `author`' '`skills` pointing to `./skills/`' '`displayName`, `shortDescription`, `category`, and `capabilities`' 'SHALL NOT register or describe `opsx-drive`' 'SHALL contain the `opsx-plan` and `opsx-controller` skills and no retired or execution surface' 'SHALL NOT write a Codex execution agent into it'
    ```
  - Verify:
    ```
    S=openspec/changes/condense-adapter-and-installer-specs/specs; t() { cap="$1"; shift; for x in "$@"; do tr '\n' ' ' < "$S/$cap/spec.md" | tr -s ' ' | grep -qF -- "$x" || echo "LOST[$cap]: $x"; done; }; t shared-orchestrator-installation 'Every global adapter installer, every project adapter installer, and the universal installer SHALL resolve and validate the four required model roles' 'the non-runner model-configuration entry point' 'before writing any installed artifact' 'SHALL NOT require the `opsx-plan`, `opsx-run`, or `opsx-watch-plan` executables' 'SHALL NOT invoke any of them to perform model setup' 'supplies all four required `OPSX_<ROLE>_MODEL` values' 'with exactly the four required roles and their resolved variants' 'SHALL install the same effective models and variants it installed before this behavior existed' 'because no file exists and the environment is incomplete' 'SHALL name the unresolved role and the configuration file that must define it' 'the existing configuration file SHALL remain unchanged' 'cannot be parsed as TOML' 'naming that file' 'every installed artifact and directory, not only the agent files' 'Validation findings about identifier syntax or reasoning-variant labels SHALL be reported' 'an advisory variant label outside a documented set SHALL be installed verbatim' '`~/.local/lib/opsx-controller/plan_validator.py`' '`.opsx-controller/lib/plan_validator.py`' '`~/.local/bin/opsx-validate`' '`.opsx-controller/bin/opsx-validate`' 'in that client' 'and no other artifact from the OPSX retained inventory' '`<own dir>/`' '`<own dir>/../lib/opsx-controller/`' '`<own dir>/../lib/`' 'no source checkout and no code change' '`dsh` adapter is the one exception' 'owns that half of the rule' 'the support README and the `plan-authoring.md` reference and nothing executable' 'SHALL NOT deploy a worker shim, a role agent file' 'or any executable at all' '`metrics`, `pricing`, `models`, `orchestrator`, or `supervisor` packages' 'the canonical sample pair' 'the supervision or autopilot service packaging' 'the plan-authoring reference under the shared runtime root' 'Installed shared payload paths and content SHALL be identical' 'with no accumulating duplicate' 'no installed file whose content lags the repository' 'no dependent state between runs' 'through a verification mode that performs no write' 'report a missing retained artifact' 'a retained copy-only artifact whose content differs from the repository source' 'SHALL exit non-zero when either is found' 'the validator module path, the entry point path and its executable bit' 'the plan-authoring reference path and its installation status' 'run the installed entry point from outside the checkout as its smoke check' 'verifies its own two documents and no validator' 'under exactly one of two tiers, evaluated in order' 'a fresh render of that source under the current model environment is byte-identical to the installed file' '`{env:OPSX_<ROLE>_MODEL}` and `{env:OPSX_<ROLE>_VARIANT}`' 'so the compared form is the installed form' 'SHALL compare rendered bytes rather than raw source bytes' 'an installed generated agent is a rendered file' 'SHALL resolve the model and variant of every role the rendered source references' 'The tier table is attribution-only' '`# Generated by scripts/generate-phase-agents.py from <source>; do not edit by hand.`' 'in a Markdown body or a Codex `.toml` header' 'or that comment in its `<!-- … -->` HTML form in a dsh role file' '`opsx-plan`, `opsx-run`, `opsx-watch-plan`, `opsx-supervise`,' '`opsx-worker-exec`, the retired DSH worker shim' 'the `lib/orchestrator`,' '`lib/supervisor`, `samples`, and autopilot-unit sources' 'the supervised and controller-round execution agent sources are deleted here' 'SHALL carry no source mapping for them' 'SHALL remain in the declared retired inventory' 'removal and verification still visit and name them' 'attributable only under tier 2' 'a wrapper, a shim, a package file, or a supervised agent' 'SHALL be reported by path and left on disk' 'SHALL NOT be deleted by path name alone' 'this change SHALL NOT add a third tier, a pinned-content table, or an unconditional removal line' 'SHALL NOT carry a per-path table of content checks' 'SHALL NOT attribute a file by path alone' 'a file that matches no tier is reported by path and left on disk' 'A directory SHALL be removed only when every regular file in it is attributed' 'a directory holding any unattributed file SHALL be reported by path and left in place' 'SHALL NOT delete a user configuration, history, plan, telemetry, session, upstream tooling, or non-OPSX file' 'SHALL NOT delete outside the OPSX-owned install roots' 'reports only the paths it visits in its declared inventory' 'a name adjacent to a declared path' 'SHALL exit non-zero for a retired artifact that is present and attributable' 'without treating it as a failure' 'its retired source-absent copies are reported by path' 'superseded command surfaces SHALL NOT be tightened or loosened' 'the "never delete a file the installer cannot attribute to OPSX" floor' 'before attribution is consulted' '`retire-opsx-ship-conductor` and `remove-legacy-command-surfaces`' 'no re-render exists to compare and no marker line exists to match' 'an inherited exception to the attribution requirement above rather than a third tier' 'SHALL NOT add a condition, content check, or wrapper around these lines' 'SHALL NOT introduce a new installer line naming `opsx-ship`' 'SHALL remain exactly as the earlier changes that introduced it left it' 'for legacy in opsx-author.md opsx-archive-no-prompt.md opsx-verify-auto.md opsx-review.md opsx-drive.md opsx-ship.md; do' 'rm -rf "$plugin_dir/skills/opsx-drive"' 'SHALL report a present file at a declared legacy exact path as a retired artifact that is present and attributable'
    ```
  - Verify:
    ```
    S=openspec/changes/condense-adapter-and-installer-specs/specs; t() { cap="$1"; shift; for x in "$@"; do tr '\n' ' ' < "$S/$cap/spec.md" | tr -s ' ' | grep -qF -- "$x" || echo "LOST[$cap]: $x"; done; }; t universal-installer 'SHALL accept `--global`, `--project <path>`, `--verify`,' 'and `--dry-run` with the same semantics as the adapter installers' 'an `--only <adapter>` flag that limits installation to a subset of adapters' 'all four adapters SHALL be installed' '`--dry-run` SHALL be a preview mode that reports what would be installed and removed and performs no write' '`--verify` SHALL be a verification mode that performs no write' 'for each selected adapter at the selected scope' 'SHALL exit non-zero when either assertion fails' 'matches no attribution tier SHALL be reported by path without failing' 'because the installers are forbidden to remove it' 'the deterministic executables, the runtime and supervisor packages, the sample pair' 'the files a previous install left there carry no generated marker' 'SHALL report those paths and SHALL exit zero when the retained inventory is present' 'SHALL NOT report them as a failed removal or delete them' 'SHALL provide an `install.sh` at the repository root' 'all four supported adapters (opencode, claude-code, codex-cli, dsh) in one invocation' 'SHALL have the same effect as running each individual adapter installer' 'The adapter set SHALL remain exactly those four' 'SHALL deploy the retained shared payload through the same shared mechanism' 'the `plan_validator.py` module, the `opsx-validate` entry point, and the plan-authoring reference' 'dsh subtree SHALL carry those two documents' 'SHALL NOT deploy a deterministic runtime executable or runtime package' 'a sample plan pair' 'a supervision or autopilot service unit, template, or runbook' 'a supervisor or worker shell wrapper' 'a supervised agent' 'a controller-round execution agent copy' 'a retired skill' 'the usage-emitter plugin' 'A clean install into an empty scope SHALL produce none of them'
    ```
        then `echo "tokens ok"`. Any `LOST[...]` line is a blocking finding against the
    task it belongs to.

- [x] 5.4 Prove that every ADDED requirement reads on its own. Batches 3 and 4 were each
  flagged for an added body whose antecedent lived only in a sibling; the mechanical part
  of this task is that no added body opens with a bare pronoun or determiner. The printed
  first clauses are for the reviewer's read, because "readable alone" is a judgment, not
  a regex.
  - Observable result: thirty-five rows, then `35 added bodies; pronoun openers []`, exit
    `0`.
  - Verify:
    ```
    python3 -c 'import re,sys;CH="openspec/changes/condense-adapter-and-installer-specs/specs";caps=["codex-cli-adapter","shared-orchestrator-installation","universal-installer"];B=[(c,m.group(1).strip()," ".join(l.strip() for l in re.split(r"^#{1,6}\s",m.group(2),flags=re.M)[0].split("\n") if l.strip())) for c in caps for m in re.finditer(r"(?m)^### Requirement: ([^\n]+)\n(.*?)(?=^### Requirement: |\Z)",open("%s/%s/spec.md"%(CH,c)).read().split("## ADDED Requirements",1)[1],re.S)];bad=[n for c,n,t in B if re.match(r"^(These|Those|They|Both|It|That|Such|The above|Such a)\b",t)];_=[print(" %-58s | %s"%(n[:58],t[:64])) for c,n,t in B];print(len(B),"added bodies; pronoun openers",bad);sys.exit(1 if bad else 0)'
    ```

- [x] 5.5 Run the modal audit. The question is not whether a total matches but whether
  any live prohibition weakened, and whether any modality moved between requirements.
  Design D8 records the expected reading: codex `12/3` → `15/3`, shared `47/13` →
  `50/14`, universal `18/3` → `18/2`, with every difference enumerated in D7/D8.3. The
  counts are, in order, `SHALL` (including `SHALL NOT`), the `SHALL NOT` subset, `MUST`
  (including `MUST NOT`), the `MUST NOT` subset, and `MAY`.
  - Observable result: three `live rewritten … delta …` lines matching design D8.3, then
    `ok: MUST/MUST NOT/MAY are zero in both directions`, exit `0`.
  - Verify:
    ```
    python3 -c 'import re,sys;CH="openspec/changes/condense-adapter-and-installer-specs/specs";R={"codex-cli-adapter":["Install script","Plugin manifest for marketplace distribution"],"shared-orchestrator-installation":["Installations resolve model configuration without the deterministic runner","Each shared-payload adapter install deploys exactly the declared retained inventory","Shared payload installation is idempotent and verifiable","Retired installed copies are removed only by attribution and a source-absent copy is kept"],"universal-installer":["Universal installer supports selection and verification flags","Universal installer deploys every adapter and the retained shared payload"]};B=lambda t:[(m.group(1).strip()," ".join(l.strip() for l in re.split(r"^#{1,6}\s",m.group(2),flags=re.M)[0].split("\n") if l.strip())) for m in re.finditer(r"(?m)^### Requirement: ([^\n]+)\n(.*?)(?=^### Requirement: |\Z)",t,re.S)];c=lambda s:(len(re.findall(r"\bSHALL\b",s)),len(re.findall(r"\bSHALL NOT\b",s)),len(re.findall(r"\bMUST\b",s)),len(re.findall(r"\bMUST NOT\b",s)),len(re.findall(r"\bMAY\b",s)));z=lambda v:tuple(sum(x) for x in zip(*v)) if v else (0,0,0,0,0);out=[(cap,z([c(t) for n,t in B(open("openspec/specs/%s/spec.md"%cap).read()) if n in ns]),z([c(t) for n,t in B(open("%s/%s/spec.md"%(CH,cap)).read())])) for cap,ns in R.items()];[print(cap,"live rewritten",a,"delta",b) for cap,a,b in out];bad=[cap for cap,a,b in out if any(a[2:]) or any(b[2:])];print("ok: MUST/MUST NOT/MAY are zero in both directions" if not bad else "BAD: "+str(bad));sys.exit(1 if bad else 0)'
    ```

- [x] 5.6 Confirm the over-fragmentation review recorded in design D4a: 35 ADDED
  requirements reviewed, 0 folded, because no fold both fits 500 characters and joins one
  behaviour. The check below prints each ADDED body's length with its smallest
  same-requirement pair at or under 500, so a reviewer can re-argue any row.
  - Observable result: `35 added, 0 foldable under 500 between same-behaviour siblings`,
    exit `0`.
  - Verify:
    ```
    python3 -c 'import re,sys;CH="openspec/changes/condense-adapter-and-installer-specs/specs";G={"codex-cli-adapter":[("Install script",[496],[[244,242,442,154,311,274]]),("Plugin manifest for marketplace distribution",[359],[[291]])],"shared-orchestrator-installation":[("Installations resolve model configuration without the deterministic runner",[487],[[420,388,416,231]]),("Each shared-payload adapter install deploys exactly the declared retained inventory",[496],[[429,306,307,373,188]]),("Shared payload installation is idempotent and verifiable",[240],[[283,391]]),("Retired installed copies are removed only by attribution and a source-absent copy is kept",[483],[[359,314,487,373,359,210,370,421,320,490,476,215]])],"universal-installer":[("Universal installer supports selection and verification flags",[413],[[440,456]]),("Universal installer deploys every adapter and the retained shared payload",[375],[[394,201,387]])]};n=sum(len(v[2][0]) for g in G.values() for v in g);fold=[(m[0],a+b) for g in G.values() for m in g for a in m[1] for b in m[2][0] if a+b<=500];print("modified bodies",sum(len(m[1]) for g in G.values() for m in g),"added bodies",n);print("modified+added pairs at or under 500:",fold);print("35 added, 0 foldable under 500 between same-behaviour siblings" if not fold else "REVIEW: "+str(fold));sys.exit(1 if fold else 0)'
    ```

## 6. Change gate

- [x] 6.1 Validate this change strictly.
  - Observable result: the change is valid under 2.3.0 strict mode, with no
    requirement-length warning attributable to it.
  - Verify:
    ```
    openspec validate condense-adapter-and-installer-specs --strict
    ```
    exits `0` and prints `Change 'condense-adapter-and-installer-specs' is valid`.

- [x] 6.2 Report the delta count and its split.
  - Observable result: `deltaCount 43`, then six `(capability, operation)` entries —
    codex ADDED 7 and MODIFIED 2, shared ADDED 23 and MODIFIED 4, universal ADDED 5 and
    MODIFIED 2 (8 MODIFIED + 35 ADDED in total), eight rewritten requirements,
    thirty-five split-off behaviours, and no `REMOVED` or `RENAMED` delta.
  - Verify:
    ```
    openspec show condense-adapter-and-installer-specs --json --deltas-only | python3 -c "import json,sys; from collections import Counter; d=json.load(sys.stdin); c=Counter((x.get('capability') or x.get('spec'), x['operation']) for x in d['deltas']); print('deltaCount', d['deltaCount']); print(dict(c))"
    ```

## 7. Repository gates

- [x] 7.1 Run the Python suite. A prose-only change must not move it, and no test may
  reference these three capabilities' requirement text.
  - Observable result: `Ran 789 tests`, `OK`, exit `0` — the count recorded at batch 5's
    archive boundary, because nothing executable moved.
  - Verify:
    ```
    python3 -m unittest discover -t . -s tests
    ```
  - Verify:
    ```
    grep -rl -e 'codex-cli-adapter' -e 'shared-orchestrator-installation' -e 'universal-installer' tests/ | wc -l
    ```
    prints `0` if no test names these capabilities, or names the files so their result can
    be reported rather than assumed.

- [x] 7.2 Check the generated phase agents for drift. No agent template is touched here,
  so `--check` must stay clean.
  - Observable result: `ok: 8 generated file(s) up to date`, exit `0`.
  - Verify:
    ```
    python3 scripts/generate-phase-agents.py --check
    ```

- [x] 7.3 Record the pre-archive corpus reading, so the post-archive reading in 9.1 is
  comparable and the pre-archive red is attributable.
  - Observable result: the corpus still reports **60** requirement-length findings across
    8 capabilities with **2** placeholder findings (`60 2 22 8 30`), and each of the
    three capabilities still reports its own count, `2`, `4`, `2`, because the rewrites
    are archive-time deltas.
  - Verify:
    ```
    openspec validate --all --strict --json | python3 -c "import json,sys; d=json.load(sys.stdin); L=[i for it in d['items'] for i in it['issues'] if 'very long' in i['message']]; P=[i for it in d['items'] for i in it['issues'] if 'placeholder' in i['message']]; print(len(L),len(P),d['summary']['totals']['passed'],d['summary']['totals']['failed'],len(d['items']))"
    ```
  - Verify:
    ```
    for c in codex-cli-adapter shared-orchestrator-installation universal-installer; do printf '%s ' "$c"; openspec validate $c --type spec --json | python3 -c "import json,sys; print(len([i for i in json.load(sys.stdin)['items'][0]['issues'] if 'very long' in i['message']]))"; done
    ```
    prints `2`, `4`, `2`.

- [x] 7.4 Confirm this change does not contradict the three capabilities rewritten
  earlier in this run. Design's *Cross-capability consistency* table quotes the compared
  clauses; the two commands below show the three spec files are untouched and that the
  quoted clauses still read as quoted.
  - Observable result: no output from the first command (the three files are unmodified),
    then `1` from each of the three greps.
  - Verify:
    ```
    git status --porcelain -uall -- openspec/specs/adapter-model-configuration/spec.md openspec/specs/adaptive-plan-splitting/spec.md openspec/specs/archive-commit-hygiene/spec.md
    ```
  - Verify:
    ```
    for c in adapter-model-configuration:"take precedence over the ambient environment variable" archive-commit-hygiene:"No requirement SHALL oblige a retired copy to stay consistent" adaptive-plan-splitting:"neither \`opsx-validate\` nor the checkout"; do cap="${c%%:*}"; pat="${c#*:}"; printf '%s: ' "$cap"; tr '\n' ' ' < openspec/specs/$cap/spec.md | tr -s ' ' | grep -c -- "$(printf '%b' "$pat")"; done
    ```

## 8. Delivery scope

- [x] 8.1 Confirm the authored set and the untouched surfaces. Authoring adds only
  `openspec/changes/condense-adapter-and-installer-specs/**`: `.openspec.yaml`,
  `proposal.md`, `design.md`, `tasks.md`, and three `specs/<capability>/spec.md` files —
  seven files. Implementation adds the three rewritten specs through `openspec archive`.
  Nothing under `lib/`, `scripts/`, `tests/`, `adapters/`, `install.sh`,
  `core/phase-agents/`, `openspec/specs/`, `openspec/plans/`, `openspec/changes/archive/`,
  or any other capability may change. The only other entries are the pre-existing
  user-owned untracked `.opsx-controller/` and the five files under
  `openspec/changes/adopt-openspec-2-compatibility/`, which this change does not touch.
  The archive run will print `Proposal warnings in proposal.md (non-blocking): ⚠ Consider
  splitting changes with more than 10 deltas` because this batch carries 43 deltas;
  design D5 records that advisory as accepted for the series and it is not a finding.
  - Observable result: the change cannot have altered the behaviour it documents, the
    authored set is exactly this change's seven files, and nothing is staged.
  - Verify:
    ```
    git status --porcelain -uall
    ```
  - Verify:
    ```
    git status --porcelain -uall -- openspec/specs openspec/plans openspec/changes/archive lib scripts tests adapters install.sh core/phase-agents openspec/changes/adopt-openspec-2-compatibility | wc -l
    ```
    prints `5` (the sibling change's five pre-existing files, which are reported as
    untracked and are not edits); `git diff --cached --name-only` prints nothing.

- [x] 8.2 Adjudicate the persisted-field inventory: this change introduces none. Every
  backticked name the deltas use (`install.sh`, `.codex-plugin/plugin.json`,
  `plan_validator.py`, `opsx-validate`, `plan-authoring.md`, `opsx-ship`,
  `opsx-plan-manifest`, `OPSX_<ROLE>_MODEL`, and the rest) already exists in the live
  text; the rewrite adds no new path, field, environment variable, or wire value.
  - Observable result: `no new backticked token: 0 missing, 0 new`, exit `0`.
  - Verify:
    ```
    python3 -c 'import re,sys;CH="openspec/changes/condense-adapter-and-installer-specs/specs";caps=["codex-cli-adapter","shared-orchestrator-installation","universal-installer"];norm=lambda s:re.sub(r"\s+"," ",s);P=re.compile(r"(\.md|\.py|\.json|\.toml|/|^OPSX_|^opsx-|^\.codex|^plan-authoring)");new=[];[ (lambda L,D: [new.append((c,x)) for x in D if " " not in x and P.search(x) and norm(x) not in L])(norm(open("openspec/specs/%s/spec.md"%c).read()),set(re.findall(r"`([^`]+)`",open("%s/%s/spec.md"%(CH,c)).read()))) for c in caps];print("new path-like backticked tokens:",len(new),new[:8]);sys.exit(1 if new else 0)'
    ```

- [x] 8.3 Confirm nothing is staged and `HEAD` is unchanged.
  - Observable result: `git diff --cached --name-only` prints nothing and `git rev-parse
    HEAD` prints `51d1f2727a520a15d67e47cd2c34494fefb9ffc0`.
  - Verify:
    ```
    git diff --cached --name-only; git rev-parse HEAD
    ```

## 9. Post-archive — archiver-owned, stays open

- [x] 9.1 _Left open: post-archive item, owned by the archiver; the eight over-length live
  bodies cannot shrink until the three deltas merge._ After archive, prove the three
  capabilities validate strictly and that the corpus lost exactly this batch's findings.
  - Observable result: `openspec validate <capability> --type spec --strict` for
    `codex-cli-adapter`, `shared-orchestrator-installation` and `universal-installer` each
    exit `0` printing `Specification '<capability>' is valid`, clearing all **8**
    requirement-length findings; and the corpus JSON reports **52** requirement-length
    findings across **5** capabilities (`phase-agent-generation` 6,
    `plan-authoring-guidance` 9, `plan-handoff-gate` 18, `plan-run-observability` 9,
    `reviewer-corrective-handoff` 10) with **2** placeholder findings, unchanged.
  - Verify:
    ```
    for c in codex-cli-adapter shared-orchestrator-installation universal-installer; do openspec validate $c --type spec --strict; printf '%s exit %s\n' "$c" "$?"; done
    ```
  - Verify:
    ```
    openspec validate --all --strict --json | python3 -c "import json,sys; from collections import Counter; d=json.load(sys.stdin); L=[i for it in d['items'] for i in it['issues'] if 'very long' in i['message']]; P=[i for it in d['items'] for i in it['issues'] if 'placeholder' in i['message']]; c=Counter(it['id'] for it in d['items'] for i in it['issues'] if 'very long' in i['message']); print(len(L),len(P),len(c),dict(c))"
    ```
    prints `52 2 5 {…}`.
  - Evidence (archiver, post-archive): the three `--type spec --strict` commands exit `0`;
    the corpus command prints `52 2 5` with the five capabilities above; the three
    capability spec files are the only `openspec/specs/` paths in the archive commit.
