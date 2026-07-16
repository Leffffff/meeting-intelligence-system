import { apiFetch } from "@/api/client";

export interface HealthResponse {
  status: "ok";
}

/** GET /api/health — liveness check used by the header status indicator. */
export function getHealth(): Promise<HealthResponse> {
  return apiFetch<HealthResponse>("/health");
}
