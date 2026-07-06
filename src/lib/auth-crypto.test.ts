import { describe, expect, it } from "vitest";
import { hashPassword, verifyPassword } from "@/lib/crypto";
import { hashVerificationToken } from "@/lib/email-verification";

describe("crypto password hashing", () => {
  it("should hash a password and verify it successfully", () => {
    const pwd = "mySecurePassword123";
    const hashed = hashPassword(pwd);
    expect(hashed).toContain(":");
    expect(verifyPassword(pwd, hashed)).toBe(true);
    expect(verifyPassword("wrongPassword", hashed)).toBe(false);
  });
});

describe("verification token hashing", () => {
  it("should hash verification tokens before storage", () => {
    const token = "verification-token";
    const hashed = hashVerificationToken(token);
    expect(hashed).not.toBe(token);
    expect(hashed).toHaveLength(64);
  });
});
