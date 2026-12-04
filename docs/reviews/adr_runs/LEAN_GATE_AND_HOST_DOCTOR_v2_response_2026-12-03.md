# Response record: docs/design/LEAN_GATE_AND_HOST_DOCTOR.md v2

**Spec:** `docs/design/LEAN_GATE_AND_HOST_DOCTOR.md`  
**Reviewed commit:** `2ebd6bde5523d88148750cbc5beeff37c4617f49`  
**Run record:** `docs/reviews/adr_runs/LEAN_GATE_AND_HOST_DOCTOR_v2_2026-12-03.md`  
**Declared revision class:** mechanism (`prior_runs` refuses unparseable files; the dispatch rule moves into Python and before step 2b-ii; doctor placement; profile call sites; shared llm-row and detector-locator helpers). Under AGENTS.md's two-run limit this revision takes the refuter-and-sweeper delta review on the changed sections, not a third full run.

## Design-simplification pass

Removed: the reading of hand-written `CLEARED_BY_VERIFICATION_PASS` files as decisions (a second parser for two files). Not added: a reduced review inside the gate, a registry refusal for llm rows at diff sites, a doctor run in the action. Added: `acf.adr.history.dispatch` (the dispatch rule, previously prose only), `unrun_llm_rows` (one owner shared by D5 and D6), `located_detector_files` (extracted from `approval.file_digests`, not new behaviour), two doctor call sites. Changed data: two profile rows' call sites.

## Blocking reasons

### 1. load-bearing claim C35 (shape_fit) REFUTED — the hand-written CLEARED_BY_VERIFICATION_PASS files have no `After run:` line, so reading them as decisions never satisfies the cleared rule; the `(int(N), <date>)` pin at test_adr_skill_invariants.py:173 was not listed.

D1 no longer reads those files. `prior_runs` parses only the two shapes the plugin writes (`write_run_detail`'s `Spec: ... @` and `Outcome: **X**` lines, and the decision file), and raises `AcfInputError` on any other file for the stem, naming the file and the remedy (a one-time decision file). The two hm layouts are fixtures in §6. The `:173` pin and the `__all__` pin are listed beside `:122-128`. Falsifier: the two hm outcome lines (neither is the bolded three-outcome form), and the spec's new text.

```console
$ grep -n '^Outcome' C:/Users/iball/AppData/Local/Temp/claude/s/497759499579/scratchpad/hm/docs/reviews/adr_runs/MARGIN_WRAP_FOOTNOTE_COLLISION_v3_2026-08-19.md C:/Users/iball/AppData/Local/Temp/claude/s/497759499579/scratchpad/hm/docs/reviews/adr_runs/SLUG_AUTHORITY_AND_PROTECTED_BOOK_ROOT_v4_2026-09-02.md | sed 's#.*/adr_runs/##'; sed -n '85p;87p' plugins/arch-compliance/python/acf/adr/run_detail.py; grep -o 'makes .prior_runs. raise .AcfInputError.' docs/design/LEAN_GATE_AND_HOST_DOCTOR.md; grep -o 'test_adr_skill_invariants.py:122-128. (housekeeping needles, including .(int(N),.) and .:173.' docs/design/LEAN_GATE_AND_HOST_DOCTOR.md
MARGIN_WRAP_FOOTNOTE_COLLISION_v3_2026-08-19.md:12:Outcome: **CLEARED_BY_VERIFICATION_PASS**
SLUG_AUTHORITY_AND_PROTECTED_BOOK_ROOT_v4_2026-09-02.md:3:Outcome: CLEARED_BY_VERIFICATION_PASS
        f"Spec: `{run.spec_path}` @ `{run.commit_sha}`",
        f"Outcome: **{run.outcome}**",
makes `prior_runs` raise `AcfInputError`
test_adr_skill_invariants.py:122-128` (housekeeping needles, including `(int(N),`) and `:173`
```

### 2. load-bearing claim C45 (mechanism_justification) REFUTED — no written reason for dropping the interim rule's refuter+sweeper re-review at the limit.

D1 now gives the reason: a two-reviewer dispatch leaves the other families' load-bearing claims without verdicts, which `classify_outcome` rule 1 blocks on, so it has no recordable outcome; the reduced review stays where it fits, as the companion skill's delta pre-flight, which the owner may request before deciding. Falsifier: rule 1's no-verdict text, the pre-flight's 'writes no ledger row', and the spec paragraph.

```console
$ sed -n '163,164p' plugins/arch-compliance/python/acf/adr/gate.py; grep -n 'writes no ledger row' plugins/arch-compliance/skills/responding-to-adversarial-review/SKILL.md; grep -c 'Why the gate prescribes no reduced review at the limit' docs/design/LEAN_GATE_AND_HOST_DOCTOR.md
                f"load-bearing claim {claim.id} ({claim.family}) received no verdict "
                "from any reviewer — an unadjudicated claim is not established"
87:writes no ledger row and its verdicts never travel to the real reviewers.
1
```

### 3. load-bearing claim C51 (mechanism_justification) UNPROVEN — acf-doctor's one scheduled site, the end of /acf-setup, misses each cy instance, and the placement is unjustified.

D6 now runs the doctor at the three routes the drift arrives by: the end of /acf-setup, after any /acf-mandate row change, and as a post-merge-housekeeping step after a merge. It states why not in the check-diff action (the action runs at its own pinned version and per diff) and why not as a registry refusal (an llm row at ci is correct where a workflow runs acf-check-llm). Falsifier: the cy pin landed in an ordinary commit, not a setup run; the spec text.

```console
$ git -C C:/Users/iball/Projects/Cayenne log --format='%h %ad %s' --date=short -S'v0.3.4' -- .github/workflows/arch-compliance.yml | head -1; grep -o 'It runs where the drift it reports is introduced' docs/design/LEAN_GATE_AND_HOST_DOCTOR.md; grep -o 'Why not in the check-diff action' docs/design/LEAN_GATE_AND_HOST_DOCTOR.md; grep -o 'Why not as refusals in the registry' docs/design/LEAN_GATE_AND_HOST_DOCTOR.md
a983c365 2026-11-24 feat(arch): acf-check-diff in CI and pre-push (R6) (#601)
It runs where the drift it reports is introduced
Why not in the check-diff action
Why not as refusals in the registry
```

### 4. load-bearing claim C53 (implementability) REFUTED — prior_runs cannot produce the run commit for the hm CLEARED_BY_VERIFICATION_PASS files.

Answered as entry 1: those files are no longer read as decisions; `prior_runs` raises on them. Falsifier: grep the spec for the dropped reading.

```console
$ grep -c 'read as a .verification_pass. decision' docs/design/LEAN_GATE_AND_HOST_DOCTOR.md || true
0
```

### 5. implementability claim C53 is REFUTED — the same finding, printed under rule 3b.

Same resolution as entries 1 and 4. Falsifier: the census of hand-written verification-pass files the spec now names, and the dropped reading.

```console
$ cd C:/Users/iball/AppData/Local/Temp/claude/s/497759499579/scratchpad/hm && grep -lE '^\**Outcome:\**.*CLEARED_BY_VERIFICATION_PASS' docs/reviews/adr_runs/*.md; cd - >/dev/null; grep -c 'read as a .verification_pass. decision' docs/design/LEAN_GATE_AND_HOST_DOCTOR.md || true
docs/reviews/adr_runs/MARGIN_WRAP_FOOTNOTE_COLLISION_v3_2026-08-19.md
docs/reviews/adr_runs/SLUG_AUTHORITY_AND_PROTECTED_BOOK_ROOT_v4_2026-09-02.md
0
```

### 6. [hardening] D6's ERROR check fires at the end of every /acf-setup on a profile-based host, because both shipped profiles declare their llm row at [ci, audit].

D6 now changes the producers: both profiles' llm rows move to `call_sites: [audit]` with this repository's `soft.fail-loud`; `acf-check-llm` ignores `call_sites`, so judged rows are unchanged; §6 adds a fixture host set up from each profile that must exit 0. Falsifier: the recipe over profiles and this repository's registry (the fourth hit is the unenforced row the spec names).

```console
$ git grep -n -B6 'call_sites: \[ci' -- plugins/arch-compliance/profiles config/architecture/mandates.yml | grep 'detection: llm'; grep -n 'llm_mandates = ' plugins/arch-compliance/python/acf/judge.py
config/architecture/mandates.yml-44-  detection: llm
config/architecture/mandates.yml-135-  detection: llm
plugins/arch-compliance/profiles/python-service/mandates.yml-94-  detection: llm
plugins/arch-compliance/profiles/react-app/mandates.yml-39-  detection: llm
214:    llm_mandates = [m for m in mandates if m.detection == "llm"]
```

## Other run-2 findings folded in

- Step 2b-ii's ordering and its cleared-variant branch: the dispatch rule runs before 2b-ii; `CLEARED_BY_VERIFICATION_PASS` leaves 2b-ii's list.
- The dispatch rule had no package owner: `acf.adr.history.dispatch`.
- `acf.adr.__all__` pin (`test_adr_import_graph.py:51`) and the `:173` needle listed in §6.
- Decision-file `N` and ordering: decisions match by `After run:` commit, never by order.
- The pin compare uses `v<version>`, the form /acf-setup prints.
- D5/D6 share `unrun_llm_rows`; the doctor reuses the detector locator extracted from `approval.file_digests`.
- README.md:121 and the gate's failure-mode table (reference.md) are listed as changing.
- Governing mandates now name `## Live consumers`, `## No completeness claims` and `## Soft fail-loud smells`; D2's ledger-reader list is now a recipe with its hits.
- Not taken: folding the restated-citation check into the parser as a contract violation (the hint stays a single line; `classify_outcome` still blocks a second restatement).

## Sentence-type sweep

Swept the whole v3 spec, changed and carried text.

| # | Hits and disposition |
| --- | --- |
| T1 population claims | load_host_config callers: recipe inline. Ledger readers: now a `git grep` recipe with each hit dispositioned (D2). Run-history selectors: gate steps 2b-ii, 3, 11 and post-merge-housekeeping, with their pinned tests. Profile llm rows: recipe with its four hits, including the unenforced row left as is. |
| T2 aggregates | §1 figures are §7 recipe outputs. "Two such files exist today" (hm hand-written verification passes): both named with their lines; recipe 7.2 is the census. |
| T3 universal quantifiers | "never decides anything" (decision `N`): follows from matching by `After run:` commit, stated in the same sentence. "the only caller of `registry.active` with `detection=\"llm\"`": a §6 test with its grep. |
| T4 prose-only tool behaviour | acf-check-llm ignoring call_sites: judge.py:214 cited; §6 profile fixture pins the doctor outcome. |
| T5 named hooks without receipts | `run_detail.py:85`/`:87` lines, `Mandate.runs_at` registry.py:68-69, `approval.file_digests` approval.py:127-143, rule-1 no-verdict text gate.py:157-165, `AcfInputError` exceptions.py:5: opened. New names (`dispatch`, `unrun_llm_rows`, `located_detector_files`) are proposed. |
| T6 mandate attributions | `## Live consumers`, `## No completeness claims`, `## Soft fail-loud smells` added to the header; earlier quoted clauses unchanged. |
| T7 completeness by recipe only | The hm hand-written file census came from four blind reviewers' independent reads of the hm snapshot plus recipe 7.2; the ledger-reader recipe's hits were each opened. |
