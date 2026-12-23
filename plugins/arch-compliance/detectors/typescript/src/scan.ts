#!/usr/bin/env node
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";
import { parse as parseSvelte } from "svelte/compiler";
import { Project } from "ts-morph";
import { findEmptyCatches } from "./rules/emptyCatch.js";
import { findExplicitAny } from "./rules/explicitAny.js";
import type { Finding } from "./rules/emptyCatch.js";

/** The `--lines` value; an empty one is an empty set, which puts no line in scope. */
function parseLines(raw: string | undefined): Set<number> {
  if (raw === "") return new Set();
  const entries = raw?.split(",") ?? [""];
  if (!entries.every((s) => /^[1-9]\d*$/.test(s))) {
    console.error(`--lines must be comma-separated line numbers, got ${JSON.stringify(raw)}`);
    process.exit(2);
  }
  return new Set(entries.map(Number));
}

function parseArgs(argv: string[]): { file: string; lines: Set<number> | null } {
  let file: string | undefined;
  let lines: Set<number> | null = null;

  for (let i = 0; i < argv.length; i++) {
    const arg = argv[i];
    if (arg === "--file") {
      file = argv[++i];
    } else if (arg === "--lines") {
      lines = parseLines(argv[++i]);
    }
  }

  if (!file) {
    console.error("Usage: scan --file <path> [--lines 1,2,3]");
    process.exit(2);
  }

  return { file, lines };
}

function toPosix(p: string): string {
  return p.split(path.sep).join("/");
}

/** null is the whole file; an empty set is nothing, as in `acf.engine.is_in_scope`. */
function inScope(line: number, lines: Set<number> | null): boolean {
  if (lines === null) return true;
  return lines.has(line);
}

function countNewlines(text: string): number {
  let count = 0;
  for (let i = 0; i < text.length; i++) {
    if (text.charCodeAt(i) === 10) count++;
  }
  return count;
}

function scanSvelteSource(
  project: Project,
  source: string,
  posix: string,
): Finding[] {
  const ast = parseSvelte(source, { modern: true });
  const scripts = [ast.module, ast.instance].filter(
    (node): node is NonNullable<typeof node> => node != null,
  );
  if (scripts.length === 0) return [];

  const findings: Finding[] = [];
  scripts.forEach((script, idx) => {
    const content = script.content as unknown as { start: number; end: number };
    const leadingNewlines = countNewlines(source.slice(0, content.start));
    const padded = "\n".repeat(leadingNewlines) + source.slice(content.start, content.end);
    const sourceFile = project.createSourceFile(
      `__svelte_script_${idx}.ts`,
      padded,
      { overwrite: true },
    );
    findings.push(
      ...findEmptyCatches(sourceFile, posix),
      ...findExplicitAny(sourceFile, posix),
    );
  });
  return findings;
}

function scanFile(file: string, lines: Set<number> | null): Finding[] {
  const abs = path.resolve(file);
  const posix = toPosix(file);

  const project = new Project({
    compilerOptions: {
      allowJs: true,
      jsx: 4 /* ReactJSX */,
      target: 99 /* ESNext */,
      strict: false,
      skipLibCheck: true,
    },
    skipAddingFilesFromTsConfig: true,
  });

  let raw: Finding[];
  if (abs.toLowerCase().endsWith(".svelte")) {
    const source = fs.readFileSync(abs, "utf8");
    raw = scanSvelteSource(project, source, posix);
  } else {
    const sourceFile = project.addSourceFileAtPath(abs);
    raw = [
      ...findEmptyCatches(sourceFile, posix),
      ...findExplicitAny(sourceFile, posix),
    ];
  }

  return raw
    .filter((f) => inScope(f.line, lines))
    .map((f) => ({ ...f, path: toPosix(f.path) }));
}

function selfTest(): void {
  const here = path.dirname(fileURLToPath(import.meta.url));
  const fixtures = path.resolve(here, "../../../tests/fixtures/typescript");
  const failures: string[] = [];

  const expectFinding = (
    findings: Finding[],
    detector: string,
    line: number,
    severity: Finding["severity"],
  ): void => {
    const hit = findings.find(
      (f) => f.detector === detector && f.line === line && f.severity === severity,
    );
    if (!hit) {
      failures.push(
        `expected ${detector} at line ${line} (${severity}); got ` +
          JSON.stringify(findings),
      );
    }
  };

  const bad = scanFile(path.join(fixtures, "bad.tsx"), null);
  expectFinding(bad, "empty_catch", 4, "BLOCK");
  expectFinding(bad, "explicit_any", 7, "WARN");
  expectFinding(bad, "explicit_any", 8, "WARN");
  if (bad.length !== 3) {
    failures.push(`bad.tsx: expected exactly 3 findings, got ${bad.length}`);
  }

  const good = scanFile(path.join(fixtures, "good.tsx"), null);
  if (good.length !== 0) {
    failures.push(`good.tsx: expected 0 findings, got ${JSON.stringify(good)}`);
  }

  const scoped = scanFile(path.join(fixtures, "bad.tsx"), new Set([1]));
  if (scoped.length !== 0) {
    failures.push(`--lines filter: expected 0 findings, got ${JSON.stringify(scoped)}`);
  }

  const nothing = scanFile(path.join(fixtures, "bad.tsx"), new Set());
  if (nothing.length !== 0) {
    failures.push(`empty --lines: expected 0 findings, got ${JSON.stringify(nothing)}`);
  }

  const badSvelte = scanFile(path.join(fixtures, "bad.svelte"), null);
  expectFinding(badSvelte, "explicit_any", 2, "WARN");
  expectFinding(badSvelte, "explicit_any", 7, "WARN");
  expectFinding(badSvelte, "empty_catch", 10, "BLOCK");
  if (badSvelte.length !== 3) {
    failures.push(
      `bad.svelte: expected exactly 3 findings (ignoring <svelte:head>), got ${JSON.stringify(badSvelte)}`,
    );
  }

  const scopedSvelte = scanFile(path.join(fixtures, "bad.svelte"), new Set([10]));
  if (scopedSvelte.length !== 1 || scopedSvelte[0].detector !== "empty_catch") {
    failures.push(
      `bad.svelte --lines filter: expected 1 empty_catch, got ${JSON.stringify(scopedSvelte)}`,
    );
  }

  const goodSvelte = scanFile(path.join(fixtures, "good.svelte"), null);
  if (goodSvelte.length !== 0) {
    failures.push(`good.svelte: expected 0 findings, got ${JSON.stringify(goodSvelte)}`);
  }

  const markupOnlyProject = new Project({ skipAddingFilesFromTsConfig: true });
  const markupOnly = scanSvelteSource(markupOnlyProject, "<h1>Hello</h1>\n", "markup.svelte");
  if (markupOnly.length !== 0) {
    failures.push(`markup-only .svelte: expected 0 findings, got ${JSON.stringify(markupOnly)}`);
  }

  if (failures.length > 0) {
    for (const f of failures) console.error(`self-test FAIL: ${f}`);
    process.exit(1);
  }
  console.log(
    "self-test OK: bad.tsx (3), good.tsx (0), bad.svelte (3), good.svelte (0), markup-only, line filter",
  );
}

function main(): void {
  if (process.argv.includes("--self-test")) {
    selfTest();
    return;
  }
  const { file, lines } = parseArgs(process.argv.slice(2));
  const out = scanFile(file, lines);
  process.stdout.write(JSON.stringify(out) + "\n");
}

main();
