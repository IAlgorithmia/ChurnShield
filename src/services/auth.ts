import type { Permission, Session, User } from "@/types";

import { logger } from "@/utils/logger";
import { isEmail, isNonEmptyString, sanitizeString } from "@/utils/validators";

const SESSION_STORAGE_KEY = "churnshield.session";
const APP_URL = process.env.APP_URL?.replace(/\/+$/, "") ?? "http://localhost:8000";

let cachedSession: Session | null = null;
let cacheLoaded = false;

function isBrowserStorageAvailable(): boolean {
  return typeof window !== "undefined" && typeof window.localStorage !== "undefined";
}

function isSession(value: unknown): value is Session {
  if (typeof value !== "object" || value === null) {
    return false;
  }

  const candidate = value as Partial<Session>;

  return (
    typeof candidate.sessionId === "string" &&
    typeof candidate.accessToken === "string" &&
    typeof candidate.refreshToken === "string" &&
    typeof candidate.expiresAt === "string" &&
    typeof candidate.user === "object" &&
    candidate.user !== null
  );
}

function persistSession(session: Session | null): void {
  if (!isBrowserStorageAvailable()) {
    return;
  }

  if (session) {
    window.localStorage.setItem(SESSION_STORAGE_KEY, JSON.stringify(session));
  } else {
    window.localStorage.removeItem(SESSION_STORAGE_KEY);
  }
}

function loadSessionFromStorage(): Session | null {
  if (!isBrowserStorageAvailable()) {
    return null;
  }

  const raw = window.localStorage.getItem(SESSION_STORAGE_KEY);
  if (!raw) {
    return null;
  }

  try {
    const parsed: unknown = JSON.parse(raw);
    return isSession(parsed) ? parsed : null;
  } catch {
    return null;
  }
}

async function requestSession(path: string, payload: Record<string, unknown>): Promise<Session> {
  const response = await fetch(`${APP_URL}${path}`, {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
    },
    body: JSON.stringify(payload),
  });

  if (!response.ok) {
    const message = `Authentication request failed (${response.status})`;
    logger.warn(message, { path, status: response.status });
    throw new Error(message);
  }

  const responseBody: unknown = await response.json();
  if (!isSession(responseBody)) {
    throw new Error("Authentication provider returned an invalid session shape");
  }

  cachedSession = responseBody;
  cacheLoaded = true;
  persistSession(responseBody);

  return responseBody;
}

export async function signIn(email: string, password: string): Promise<Session> {
  const cleanEmail = sanitizeString(email);

  if (!isEmail(cleanEmail)) {
    throw new Error("signIn requires a valid email address");
  }

  if (!isNonEmptyString(password)) {
    throw new Error("signIn requires a non-empty password");
  }

  return requestSession("/auth/sign-in", {
    email: cleanEmail,
    password,
  });
}

export async function signOut(): Promise<void> {
  const session = await getSession();

  try {
    await fetch(`${APP_URL}/auth/sign-out`, {
      method: "POST",
      headers: {
        Authorization: session ? `Bearer ${session.accessToken}` : "",
      },
    });
  } finally {
    cachedSession = null;
    cacheLoaded = true;
    persistSession(null);
  }
}

export async function getSession(): Promise<Session | null> {
  if (cacheLoaded) {
    return cachedSession;
  }

  cachedSession = loadSessionFromStorage();
  cacheLoaded = true;

  return cachedSession;
}

export async function refreshSession(): Promise<Session> {
  const currentSession = await getSession();

  if (!currentSession) {
    throw new Error("Cannot refresh session without an active session");
  }

  return requestSession("/auth/refresh", {
    refreshToken: currentSession.refreshToken,
  });
}

export function hasPermission(user: User, permission: Permission): boolean {
  const hasAdminRole = user.roles.includes("admin");
  return hasAdminRole || user.permissions.includes(permission);
}
