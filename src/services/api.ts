import { getSession } from "@/services/auth";
import { logger } from "@/utils/logger";

const APP_URL = process.env.APP_URL?.replace(/\/+$/, "") ?? "http://localhost:8000";

type HttpMethod = "GET" | "POST" | "PUT" | "PATCH" | "DELETE";

type ApiErrorParams = {
  code: string;
  message: string;
  status: number;
  details?: unknown;
};

function isRecord(value: unknown): value is Record<string, unknown> {
  return typeof value === "object" && value !== null && !Array.isArray(value);
}

async function parseResponseBody(response: Response): Promise<unknown> {
  const rawBody = await response.text();

  if (!rawBody) {
    return null;
  }

  try {
    return JSON.parse(rawBody) as unknown;
  } catch {
    return rawBody;
  }
}

export class ApiError extends Error {
  public readonly code: string;
  public readonly status: number;
  public readonly details?: unknown;

  constructor(params: ApiErrorParams) {
    super(params.message);
    this.name = "ApiError";
    this.code = params.code;
    this.status = params.status;
    this.details = params.details;
  }
}

class ApiClient {
  constructor(private readonly baseUrl: string) {}

  async get<T>(path: string, init?: RequestInit): Promise<T> {
    return this.request<T>("GET", path, undefined, init);
  }

  async post<T>(path: string, body?: unknown, init?: RequestInit): Promise<T> {
    return this.request<T>("POST", path, body, init);
  }

  async put<T>(path: string, body?: unknown, init?: RequestInit): Promise<T> {
    return this.request<T>("PUT", path, body, init);
  }

  async patch<T>(path: string, body?: unknown, init?: RequestInit): Promise<T> {
    return this.request<T>("PATCH", path, body, init);
  }

  async delete<T>(path: string, init?: RequestInit): Promise<T> {
    return this.request<T>("DELETE", path, undefined, init);
  }

  private async request<T>(
    method: HttpMethod,
    path: string,
    body?: unknown,
    init: RequestInit = {},
  ): Promise<T> {
    const url = `${this.baseUrl}${path.startsWith("/") ? path : `/${path}`}`;
    const session = await getSession();

    const headers = new Headers(init.headers);
    headers.set("Accept", "application/json");

    if (session?.accessToken) {
      headers.set("Authorization", `Bearer ${session.accessToken}`);
    }

    const hasJsonBody = body !== undefined && !(body instanceof FormData);
    if (hasJsonBody) {
      headers.set("Content-Type", "application/json");
    }

    logger.info("API request", { method, path, url });

    const requestInit: RequestInit = {
      ...init,
      method,
      headers,
    };

    if (hasJsonBody) {
      requestInit.body = JSON.stringify(body);
    } else if (body instanceof FormData) {
      requestInit.body = body;
    }

    const response = await fetch(url, requestInit);

    const payload = await parseResponseBody(response);

    logger.info("API response", {
      method,
      path,
      status: response.status,
      ok: response.ok,
    });

    if (!response.ok) {
      const payloadRecord = isRecord(payload) ? payload : null;
      const code =
        payloadRecord && typeof payloadRecord.code === "string"
          ? payloadRecord.code
          : `HTTP_${response.status}`;
      const message =
        payloadRecord && typeof payloadRecord.message === "string"
          ? payloadRecord.message
          : `Request failed with status ${response.status}`;

      throw new ApiError({
        code,
        message,
        status: response.status,
        details: payload,
      });
    }

    return payload as T;
  }
}

export const apiClient = new ApiClient(APP_URL);

export const get = <T>(path: string, init?: RequestInit): Promise<T> => apiClient.get<T>(path, init);
export const post = <T>(path: string, body?: unknown, init?: RequestInit): Promise<T> =>
  apiClient.post<T>(path, body, init);
export const put = <T>(path: string, body?: unknown, init?: RequestInit): Promise<T> =>
  apiClient.put<T>(path, body, init);
export const patch = <T>(path: string, body?: unknown, init?: RequestInit): Promise<T> =>
  apiClient.patch<T>(path, body, init);
export const del = <T>(path: string, init?: RequestInit): Promise<T> => apiClient.delete<T>(path, init);
