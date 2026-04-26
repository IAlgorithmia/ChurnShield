export type SortOrder = "asc" | "desc";

export type Permission =
  | "dashboard:read"
  | "predictions:read"
  | "predictions:write"
  | "explanations:read"
  | "cross-sell:read"
  | "cross-sell:write"
  | "retrain:run"
  | "admin:manage";

export type ApiError = {
  code: string;
  message: string;
  status: number;
  details?: unknown;
};

export type ApiResponseSuccess<T> = {
  ok: true;
  data: T;
  meta?: Record<string, unknown>;
};

export type ApiResponseFailure = {
  ok: false;
  error: ApiError;
};

export type ApiResponse<T> = ApiResponseSuccess<T> | ApiResponseFailure;

export type User = {
  id: string;
  email: string;
  fullName: string;
  roles: string[];
  permissions: Permission[];
  isActive: boolean;
  createdAt: string;
  updatedAt: string;
};

export type Session = {
  sessionId: string;
  user: User;
  accessToken: string;
  refreshToken: string;
  expiresAt: string;
};

export type PaginatedResponse<T> = {
  items: T[];
  total: number;
  page: number;
  pageSize: number;
};
