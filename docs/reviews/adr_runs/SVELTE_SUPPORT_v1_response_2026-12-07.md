# Author Response — `docs/design/SVELTE_SUPPORT.md` (v1 → v2)

**Blocked run:** `docs/reviews/adr_runs/SVELTE_SUPPORT_v1_2026-12-07.md` (`9068b6f1d357437585680297fd9b40a3bb2aa416`)
**Date:** 2026-12-07

## Blocking reason resolutions

### `C11` (implementability, REFUTED)

- **Class:** Mechanism + precision.
- **Finding:** `check_auditors` (`plugins/arch-compliance/python/acf/review/rules.py:164-174`) skips inactive (`status: unenforced`) rows at line 170, so `test_profile_drift.py:31` alone does not validate `auditor` names or `params` on `soft.single-owner` and `soft.state-machines`.
- **Verification command and output:**

```bash
python -X utf8 -c "
from pathlib import Path
p = Path('plugins/arch-compliance/python/acf/review/rules.py')
for i, ln in enumerate(p.read_text(encoding='utf-8').splitlines(), 1):
    if 164 <= i <= 176:
        print(f'{i}: {ln}')
"
```

```text
164: def check_auditors(registry: MandateRegistry, repo: Path) -> list[ReviewRow]:
165:     """The reviewed rows: every active row with an ``auditor``, whatever its ``call_sites``."""
166:     tree = RepoTree(repo)
167:     rows: list[ReviewRow] = []
168:     for mandate in registry.mandates:
169:         auditor = mandate.auditor
170:         if not mandate.is_active or auditor is None:
171:             continue
172:         if auditor in RULES:
173:             rows.append(_rule_row(mandate, RULES[auditor]))
174:         elif auditor.endswith(".md"):
175:             prompt = tree.file(auditor)
176:             if prompt is None:
```

- **Resolution in v2:** Updated §6 Tests to explicitly extend `plugins/arch-compliance/tests/test_profile_drift.py` to validate every profile row whose `auditor` is set (including `status: unenforced` rows) against `acf.review.rules.RULES` and its settings model (`RULES[m.auditor].model_validate(m.params or {})`).

## Additional v1 findings absorbed in v2

- **D3 (`/acf-setup` Step 4, Step 5, Step 6b):** Run `npm ci` when TypeScript **or** Svelte is detected (`SKILL.md:85`); specify explicit merge rules for shared stock IDs (`soft.fail-loud` → `languages: both`, `ops.no-build-artifacts` → union `path_prefixes`, `react-app` + `svelte-app` deduplicate `fail-loud.empty-catch` and `no-shims.explicit-any`) (`SKILL.md:114-116`); suggest `packs: [ts-js, svelte]` for user confirmation in Step 6b (`SKILL.md:148-150`) rather than silently defaulting.
- **D4.3 (`posttooluse_gate.py` & `BUILTIN_EXCLUDES`):** Import `TIER1_SUFFIX_LANGUAGES` inside `_scan_paths()` (`posttooluse_gate.py:297-317`, after `_gate()`'s `.acf/enabled` check at `:104-113`), not `main()`; add `".svelte-kit/"` to `BUILTIN_EXCLUDES` in `plugins/arch-compliance/python/acf/review/prepass.py:14-26`; cite `cli_check_diff.py:160-215`.
- **§5 & §6:** Update `config/architecture/ARCHITECTURE.md:10` and `:34-36` for `.svelte` and `bad.svelte`; derive profile list dynamically in `test_cli_doctor.py:138` from `PROFILES.iterdir()`.

## Sentence-type sweep

- **T1 (Mechanism hook claims):** Re-checked every hook/function name and line range (`_gate()` at `posttooluse_gate.py:104-113`, `_scan_paths()` at `:297-317`, `check_auditors()` at `rules.py:164-174`, `BUILTIN_EXCLUDES` at `prepass.py:14-26`, `cli_check_diff.py:160-215`).
- **T2 (Default vs. declared claims):** Replaced "seed `packs: [ts-js, svelte]`" in Step 6b with "suggest `packs: [ts-js, svelte]` for user confirmation".
- **T3 (Universally quantified claims):** No unbacked `every`/`all`/`only` tree claims; profile validation scope is stated as a test requirement backed by `test_profile_drift.py`.
- **T4 (Revision archaeology):** Removed all prior-run/reviewer references from `SVELTE_SUPPORT.md`; only `Status: Draft v2, 2026-12-07.` carries the version number.
