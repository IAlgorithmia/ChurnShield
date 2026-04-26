export type LogLevel = "debug" | "info" | "warn" | "error";

export type LogContext = Record<string, unknown>;

const SENSITIVE_FIELDS = new Set([
  "password",
  "token",
  "secret",
  "key",
  "authorization",
]);

type LogEntry = {
  timestamp: string;
  level: LogLevel;
  message: string;
} & LogContext;

function isRecord(value: unknown): value is Record<string, unknown> {
  return typeof value === "object" && value !== null && !Array.isArray(value);
}

function redact(value: unknown): unknown {
  if (Array.isArray(value)) {
    return value.map((item) => redact(item));
  }

  if (!isRecord(value)) {
    return value;
  }

  const output: Record<string, unknown> = {};
  for (const [key, nestedValue] of Object.entries(value)) {
    if (SENSITIVE_FIELDS.has(key.toLowerCase())) {
      output[key] = "[REDACTED]";
      continue;
    }

    output[key] = redact(nestedValue);
  }

  return output;
}

function buildEntry(level: LogLevel, message: string, context: LogContext): LogEntry {
  const sanitizedContext = redact(context);
  const recordContext = isRecord(sanitizedContext) ? sanitizedContext : {};

  return {
    timestamp: new Date().toISOString(),
    level,
    message,
    ...recordContext,
  };
}

function emit(entry: LogEntry): void {
  const isProduction = process.env.NODE_ENV === "production";

  if (isProduction) {
    const line = JSON.stringify(entry);
    const stream = entry.level === "error" || entry.level === "warn" ? process.stderr : process.stdout;
    stream.write(`${line}\n`);
    return;
  }

  const { timestamp, level, message, ...context } = entry;
  const contextText = Object.keys(context).length > 0 ? ` ${JSON.stringify(context, null, 2)}` : "";
  const line = `[${timestamp}] ${level.toUpperCase()} ${message}${contextText}`;

  const stream = level === "error" || level === "warn" ? process.stderr : process.stdout;
  stream.write(`${line}\n`);
}

export const logger = {
  debug(message: string, context: LogContext = {}): void {
    emit(buildEntry("debug", message, context));
  },
  info(message: string, context: LogContext = {}): void {
    emit(buildEntry("info", message, context));
  },
  warn(message: string, context: LogContext = {}): void {
    emit(buildEntry("warn", message, context));
  },
  error(message: string, context: LogContext = {}): void {
    emit(buildEntry("error", message, context));
  },
};
