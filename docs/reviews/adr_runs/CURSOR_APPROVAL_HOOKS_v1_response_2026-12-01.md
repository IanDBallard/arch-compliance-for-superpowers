# Response to adversarial review — CURSOR_APPROVAL_HOOKS v1

**Declared revision class:** mechanism.

v2 changes Decision 6 subject matching for Cursor file tools: stop asserting unpublished Write path keys; walk string values in `tool_input` for `STORE_REL.name`. Narrow `preToolUse` matcher to `Shell|Write`. Expand supersession of packaged-peer empty-hooks / §6 / “no approval channel” sentences so document conflicts are intentional supersessions.

## Blocking reasons coverage

### C20 (implementability, UNPROVEN) — Cursor Write path keys unpublished

**Resolution:** Replace key-name assertions with a key-agnostic string-value walk for Write (and Claude-shaped edit names only if they appear). Shell/`beforeShellExecution` keep published `command` fields.

```bash
$ python3 - <<'PY'
from pathlib import Path
p = Path('docs/design/CURSOR_APPROVAL_HOOKS.md')
text = p.read_text(encoding='utf-8')
assert 'walk **all string values** recursively' in text
assert 'Do **not** assert a specific path key name' in text
assert '"matcher": "Shell|Write"' in text
assert 'file_path|path|notebook_path' not in text.split('## 3. Decisions')[1].split('## 4. Design')[0]
print('v2 Decision 6: string-value walk; Shell|Write matcher; no unpublished key assertion')
PY
```

```text
v2 Decision 6: string-value walk; Shell|Write matcher; no unpublished key assertion
```

```bash
$ rg -n "file_path|path|notebook_path|string values|Shell\|Write" docs/design/CURSOR_APPROVAL_HOOKS.md | head
```

```text
73:6. **Subject matching.** ... does **not** publish Write/`Edit` path field names
76:   - `preToolUse` ... `Write` ... walk **all string values** recursively ... Do **not** assert a specific path key name.
104:        "matcher": "Shell|Write"
```

## Sentence-type sweep

Reviewed Decision 6, §4.1 matcher, supersession paragraph, and residual §7 for aggregates (`N hits/rows/...`) and universal quantifiers (`every|all|only ... nothing else`). No new aggregate counts. Universals retained only where intentional and scoped (“Do **not** assert”, “Any other `tool_name`”, residual “do not cover unmatched tools”). No sentence-type residual left unaddressed for C20.
