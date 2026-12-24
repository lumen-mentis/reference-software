// @vitest-environment node
import { readdirSync, readFileSync, statSync } from "node:fs";
import { join, relative } from "node:path";
import { fileURLToPath } from "node:url";
import { describe, expect, it } from "vitest";

const srcRoot = fileURLToPath(new URL("..", import.meta.url));

function listFiles(dir: string): string[] {
  return readdirSync(dir).flatMap((name) => {
    const full = join(dir, name);
    return statSync(full).isDirectory() ? listFiles(full) : [full];
  });
}

// Library sources only; this test file itself necessarily names the forbidden patterns.
const files = listFiles(srcRoot).filter((file) => !file.endsWith("boundary.test.ts"));

describe("ui boundary", () => {
  it("scans a non-empty set of files", () => {
    expect(files.length).toBeGreaterThan(5);
  });

  it.each(files.map((file) => [relative(srcRoot, file), file]))("%s stays generic and presentational", (_name, file) => {
    const content = readFileSync(file, "utf8");
    expect(content).not.toMatch(/from\s+["'][^"']*frontend[^"']*["']/);
    expect(content).not.toMatch(/import\(\s*["'][^"']*frontend/);
    expect(content).not.toMatch(/\bfetch\s*\(/);
    expect(content).not.toMatch(/XMLHttpRequest|axios/);
    expect(content).not.toMatch(/react-router/);
    expect(content).not.toMatch(/codyssey/i);
    expect(content).not.toMatch(/lumen/i);
    expect(content).not.toMatch(/dangerouslySetInnerHTML|innerHTML/);
    expect(content).not.toMatch(/document\.cookie|localStorage|sessionStorage/);
  });
});
