import { describe, expect, it } from "vitest";
import { validatePassword, validateQuestion, validateUsername } from "../lib/validation";

describe("validation", () => {
  it.each([
    ["ab", false],
    ["abc", true],
    ["a".repeat(30), true],
    ["a".repeat(31), false],
    ["user_01", true],
    ["Alice", true],
    ["bad-name", false],
    ["has space", false],
    ["한글이름", false],
    [" abc", false],
  ])("username %j valid=%s", (value, valid) => {
    expect(validateUsername(value) === null).toBe(valid);
  });

  it.each([
    [7, false],
    [8, true],
    [128, true],
    [129, false],
  ])("password length %i valid=%s", (length, valid) => {
    expect(validatePassword("p".repeat(length)) === null).toBe(valid);
  });

  it("does not trim passwords", () => {
    // 6 visible chars + 2 spaces = 8 characters: valid because spaces count.
    expect(validatePassword(" abcdef ")).toBeNull();
    expect(validatePassword("       ")).not.toBeNull();
  });

  it("blocks empty and whitespace-only questions", () => {
    expect(validateQuestion("")).not.toBeNull();
    expect(validateQuestion("   \n\t  ")).not.toBeNull();
  });

  it("applies the 1..2000 limit after trimming", () => {
    expect(validateQuestion("a")).toBeNull();
    expect(validateQuestion(`  ${"a".repeat(2000)}  `)).toBeNull();
    expect(validateQuestion("a".repeat(2001))).not.toBeNull();
  });
});
