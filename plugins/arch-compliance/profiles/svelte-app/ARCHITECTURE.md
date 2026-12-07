# Architecture Mandates (Svelte 5 / TypeScript)

## Fail loud

Errors must surface. Do not swallow failures in empty `catch` blocks or catch bodies
that only comment. Prefer explicit handling, rethrow, or reporting.

## No shims

Avoid type escape hatches. Explicit `any` annotations and `as any` assertions hide
contract breaks; prefer typed boundaries and narrow casts when unavoidable.

## Build artifacts

Do not stage or commit generated trees such as `dist/`, `build/`, or `.svelte-kit/`.

## Svelte boundaries

`.svelte` views render and wire UI. `$state` holds local UI state rather than domain
models or caches; `$derived` and `$derived.by` compute view projections without domain
rules or side effects; `$effect` synchronizes external DOM or browser APIs rather than
driving domain state mutations or data fetching. Data fetching, persistence, and
business rules live in stores, services, or domain modules outside `.svelte` views.

## Soft fail-loud smells

Silent fallbacks and quiet degradation paths that deterministic AST rules cannot catch
are reviewed via `/architecture-review` (`fail-loud`) and the LLM judge (`llm_fail_loud`).

## Soft no-shims smells

Compatibility bridges, legacy fallbacks, and defensive shims that hide architectural
misalignments are reviewed via `/architecture-review` (`no-shims`) and the LLM judge
(`llm_no_shims`).

## Single-owner browser storage

Optional audit rule (`single-owner`): restrict direct `localStorage`, `sessionStorage`,
and `indexedDB` access to allowlisted storage service modules. Customize
`params.allowlist_globs` and flip `status` to `enforced` or `partial` to activate.

## State machines

Optional audit rule (`state-machine-discipline`): flow state mutations in stores and
domain modules pass through an explicit `transition()` validator rather than direct
field assignment. Customize `params.state_field` / `validator_name` and flip `status`
to activate.
