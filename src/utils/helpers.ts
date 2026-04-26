const DEFAULT_DATE_FORMAT = "YYYY-MM-DD";

function pad(value: number): string {
  return String(value).padStart(2, "0");
}

export function sleep(ms: number): Promise<void> {
  if (ms < 0) {
    throw new Error("sleep duration must be non-negative");
  }

  return new Promise((resolve) => {
    setTimeout(resolve, ms);
  });
}

export function chunk<T>(arr: T[], size: number): T[][] {
  if (!Number.isInteger(size) || size <= 0) {
    throw new Error("chunk size must be a positive integer");
  }

  const output: T[][] = [];
  for (let index = 0; index < arr.length; index += size) {
    output.push(arr.slice(index, index + size));
  }

  return output;
}

export function omit<T extends object, K extends keyof T>(obj: T, keys: K[]): Omit<T, K> {
  const keySet = new Set<keyof T>(keys);
  const result: Partial<T> = {};

  for (const [key, value] of Object.entries(obj) as Array<[keyof T, T[keyof T]]>) {
    if (!keySet.has(key)) {
      result[key] = value;
    }
  }

  return result as Omit<T, K>;
}

export function pick<T extends object, K extends keyof T>(obj: T, keys: K[]): Pick<T, K> {
  const result: Partial<Pick<T, K>> = {};

  for (const key of keys) {
    if (Object.prototype.hasOwnProperty.call(obj, key)) {
      result[key] = obj[key];
    }
  }

  return result as Pick<T, K>;
}

export function formatDate(date: Date | string, format: string = DEFAULT_DATE_FORMAT): string {
  const parsed = typeof date === "string" ? new Date(date) : date;

  if (Number.isNaN(parsed.getTime())) {
    throw new Error("formatDate received an invalid date");
  }

  const replacements: Record<string, string> = {
    YYYY: String(parsed.getUTCFullYear()),
    MM: pad(parsed.getUTCMonth() + 1),
    DD: pad(parsed.getUTCDate()),
    HH: pad(parsed.getUTCHours()),
    mm: pad(parsed.getUTCMinutes()),
    ss: pad(parsed.getUTCSeconds()),
  };

  return format.replace(/YYYY|MM|DD|HH|mm|ss/g, (token) => replacements[token]);
}

export async function retry<T>(fn: () => Promise<T>, attempts: number, delayMs: number): Promise<T> {
  if (!Number.isInteger(attempts) || attempts < 1) {
    throw new Error("retry attempts must be an integer greater than or equal to 1");
  }

  if (delayMs < 0) {
    throw new Error("retry delayMs must be non-negative");
  }

  let lastError: unknown;

  for (let attempt = 1; attempt <= attempts; attempt += 1) {
    try {
      return await fn();
    } catch (error) {
      lastError = error;
      if (attempt < attempts && delayMs > 0) {
        await sleep(delayMs);
      }
    }
  }

  throw lastError instanceof Error ? lastError : new Error("retry failed");
}
