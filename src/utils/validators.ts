const EMAIL_REGEX = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
const UUID_REGEX =
  /^[0-9a-f]{8}-[0-9a-f]{4}-[1-5][0-9a-f]{3}-[89ab][0-9a-f]{3}-[0-9a-f]{12}$/i;

export function isEmail(v: unknown): v is string {
  return typeof v === "string" && EMAIL_REGEX.test(v.trim());
}

export function isUUID(v: unknown): v is string {
  return typeof v === "string" && UUID_REGEX.test(v.trim());
}

export function isNonEmptyString(v: unknown): v is string {
  return typeof v === "string" && v.trim().length > 0;
}

export function isPositiveInteger(v: unknown): v is number {
  return typeof v === "number" && Number.isInteger(v) && v > 0;
}

export function validateRequired(obj: Record<string, unknown>, fields: string[]): string[] {
  return fields.filter((field) => {
    const value = obj[field];

    if (value === null || value === undefined) {
      return true;
    }

    if (typeof value === "string") {
      return value.trim().length === 0;
    }

    return false;
  });
}

export function sanitizeString(v: string): string {
  return v.replace(/\0/g, "").trim().replace(/\s+/g, " ");
}
