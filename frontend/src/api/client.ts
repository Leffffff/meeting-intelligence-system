/**
 * Typed fetch wrapper. What: single place that talks to the backend and normalises errors.
 * Why: pages/hooks stay declarative and never hand-roll fetch or error parsing.
 */

const API_BASE = import.meta.env.VITE_API_BASE ?? "/api";

/** Error thrown for any non-2xx response, carrying the backend's machine code when present. */
export class ApiError extends Error {
  readonly status: number;
  readonly code: string;

  constructor(status: number, code: string, message: string) {
    super(message);
    this.name = "ApiError";
    this.status = status;
    this.code = code;
  }
}

interface ErrorEnvelope {
  error?: { code?: string; message?: string };
}

async function parseError(response: Response): Promise<never> {
  let code = "http_error";
  let message = `Request failed with status ${response.status}`;
  try {
    const body = (await response.json()) as ErrorEnvelope;
    if (body.error?.code) code = body.error.code;
    if (body.error?.message) message = body.error.message;
  } catch {
    // Non-JSON error body; keep defaults.
  }
  throw new ApiError(response.status, code, message);
}

/** Perform a JSON request against the API and return the typed payload. */
export async function apiFetch<T>(
  path: string,
  init?: RequestInit,
): Promise<T> {
  const response = await fetch(`${API_BASE}${path}`, {
    headers: { Accept: "application/json", ...init?.headers },
    ...init,
  });
  if (!response.ok) await parseError(response);
  // 204 No Content (e.g. DELETE) has no body to parse.
  if (response.status === 204) return undefined as T;
  return (await response.json()) as T;
}
