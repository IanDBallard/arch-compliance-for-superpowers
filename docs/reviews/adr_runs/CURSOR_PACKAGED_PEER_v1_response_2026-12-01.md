# Response to adversarial review v1

**Spec:** `docs/design/CURSOR_PACKAGED_PEER.md`
**Reviewed commit:** `04e1c8dc2fcd6c34705818f300f5611f4580cbf7`
**Run record:** `docs/reviews/adr_runs/CURSOR_PACKAGED_PEER_v1_2026-12-01.md`
**Revision class:** mechanism

## C4 — premise, UNPROVEN

The spec no longer says a Cursor process is outside `CLAUDE_CODE_CHILD_SESSION == "1"`. Decision 3 now states the typed-prefix branch at `plugins/arch-compliance/python/acf/cli_allow.py:96-100`, states that this repository does not record whether a Cursor process sets the variable, and leaves §5 item 3 as the stop if an empty agent stdin does not exit 1.

Falsifier: a hit on the old assertion.

```
rg -n "Cursor process is outside" docs/design/CURSOR_PACKAGED_PEER.md
```

Output: no matches.

```
rg -n "does not record whether a Cursor process" docs/design/CURSOR_PACKAGED_PEER.md
```

Output:

```
docs/design/CURSOR_PACKAGED_PEER.md:66: ... This repository does not record whether a Cursor process sets that variable. ...
```

## C10 — premise, REFUTED

The body-limit citation and the backslash citation are split. `:60` is only `assert crlf_bytes < 24_000` inside `test_every_skill_has_valid_yaml_frontmatter_and_bounded_body`, and the spec says that test measures `SKILL.md`. The backslash ban is cited as `test_no_skill_file_contains_a_backslash` at `:84-87`.

Falsifier: the spec still attributing backslash rejection to line 60, or line 60 not being the byte assert.

```
rg -n "backslash|24,000|:60|:84" docs/design/CURSOR_PACKAGED_PEER.md
```

Output includes `docs/design/CURSOR_PACKAGED_PEER.md:126`, which names `:84-87` for the backslash test and `:60` for the body limit, and says the body limit measures `SKILL.md` only.

```
rg -n "crlf_bytes < 24_000|def test_no_skill_file_contains_a_backslash" plugins/arch-compliance/tests/test_adr_skill_invariants.py
```

Output:

```
plugins/arch-compliance/tests/test_adr_skill_invariants.py:60:        assert crlf_bytes < 24_000, ...
plugins/arch-compliance/tests/test_adr_skill_invariants.py:84:def test_no_skill_file_contains_a_backslash():
```

## C16 — premise, REFUTED

The shipped hooks object is `{ "hooks": {} }`. The `version` key and the words "schema version" are removed. The spec quotes the page's hook shape: a top-level `hooks` object keyed by event name, and the page's rule that a specified manifest field replaces folder discovery.

Falsifier: `version` inside the hooks object, or the words "schema version", anywhere in the spec.

```
rg -n "schema version|\"version\": 1" docs/design/CURSOR_PACKAGED_PEER.md
```

Output: no matches.

```
rg -n "hooks.: \{ .hooks.: \{ \} .\}" docs/design/CURSOR_PACKAGED_PEER.md
```

Output: the inline manifest, the fallback file, and the parity-test bullet all use `{ "hooks": {} }`.

## C19 — mandate, REFUTED (load-bearing line)

The Cursor bullet no longer skips `scripts/check_installed_skills.py` for a copied install. It byte-checks `<INSTALL_PATH>` and quotes `config/architecture/ARCHITECTURE.md:306-308`. The skip is only the self-comparison when the session's plugin files are the checkout's `plugins/arch-compliance`, quoting `:319-320`.

Falsifier: the sentence "already that directory skips".

```
rg -n "already that directory skips" docs/design/CURSOR_PACKAGED_PEER.md
```

Output: no matches.

```
rg -n "byte-checked against the clone|self-comparison" docs/design/CURSOR_PACKAGED_PEER.md config/architecture/ARCHITECTURE.md
```

Output includes the spec quoting both doctrine sentences, and the doctrine lines:

```
config/architecture/ARCHITECTURE.md:307: post-merge-housekeeping and architecture-review is byte-checked against the clone
config/architecture/ARCHITECTURE.md:319: registered clone itself, skip check_installed_skills.py (self-comparison)
```

## C19 — mandate, REFUTED (second blocking line, same claim)

Same resolution as the load-bearing line above. The duplicate blocking line is the mandate-family restatement of C19. The copied-install skip is gone, and the self-comparison quote is the only skip.

Falsifier: same command as the previous entry. Output: no matches for `already that directory skips`.

## Sentence-type sweep

Swept `docs/design/CURSOR_PACKAGED_PEER.md` after the edits, changed and carried text.

| Type | Hits | Disposition |
| --- | --- | --- |
| T1 Population without a recipe | The five PowerShell sites; the manifest metadata fields | The five sites are named with line ranges. The metadata fields are the parenthetical quoted from `ARCHITECTURE.md:368-369`. Not a bare population. |
| T2 Aggregate count | "five sites"; "three plugin.json manifests"; "four files" | Each count is the length of the list written next to it (the five line ranges, the three manifest paths plus `pyproject.toml`, the four version files). |
| T3 Universal quantifier | "reads every `*.md`"; "PowerShell only where bash syntax is required"; "the bullet names the path only when the probe records that directory" | The `*.md` quantifier is the rglob in `test_adr_skill_invariants.py:84-87`. "Only where" is the five listed replacements (`$(...)`, `sed`, `awk`, `[ -z ]`, `grep -q`, `&&`, `head=$(...)`). "Only when" is probe item 2. |
| T4 Prose-only tool behavior | Cursor folder discovery | The page's sentence is quoted in §0. The shape that lands is pinned by the parity test in §4, and probe item 1 stops the change if discovery still registers `hooks/hooks.json`. |
| T5 Named hook without a receipt | `cli_allow.py:96-100` typed confirmation | The function `main` runs from line 43 to line 106. Lines 96-100 are the `not in_claude_child` call to `_read_confirmation` before `write_approval` at line 101. |
| T6 Mandate attribution | Release discipline, self-comparison, single point of definition | Each is quoted in Decision 5 beside the edit. |
| T7 Completeness backed only by a known-site recipe | None kept | "Keeps every existing bash fence" was deleted. The spec now says it does not delete a bash fence, and names the five sites that gain a twin. |
