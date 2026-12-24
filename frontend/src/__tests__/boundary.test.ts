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

const appFiles = listFiles(srcRoot).filter((file) => !file.includes("__tests__") && !file.includes(join("src", "generated")));

describe("frontend boundary", () => {
  it.each(appFiles.map((file) => [relative(srcRoot, file), file]))("%s has no secrets, provider calls or service hardcoding", (_name, file) => {
    const content = readFileSync(file, "utf8");
    expect(content).not.toMatch(/codyssey/i);
    expect(content).not.toMatch(/anthropic|openai|claude|gemini/i);
    expect(content).not.toMatch(/api[_-]?key|secret|system[_ ]?prompt/i);
    expect(content).not.toMatch(/https?:\/\/(?!127\.0\.0\.1|localhost)/);
    expect(content).not.toMatch(/body:\s*\{[^}]*user_id/);
    expect(content).not.toMatch(/dangerouslySetInnerHTML|document\.cookie|localStorage|sessionStorage/);
  });

  it("consumes only public display keys from the generated profile", () => {
    const profile = JSON.parse(readFileSync(join(srcRoot, "generated", "public-profile.json"), "utf8")) as Record<string, unknown>;
    expect(Object.keys(profile).sort()).toEqual(["description", "name", "profile_id", "roles", "version"]);
  });

  it("only calls same-origin /api paths", () => {
    const client = readFileSync(join(srcRoot, "api", "client.ts"), "utf8");
    expect(client).toMatch(/const API_BASE = "\/api";/);
    const fetchUsers = appFiles.filter((file) => /\bfetch\s*\(/.test(readFileSync(file, "utf8")));
    expect(fetchUsers.map((file) => relative(srcRoot, file))).toEqual([join("api", "client.ts")]);
  });
});
