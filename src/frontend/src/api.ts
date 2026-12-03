/**
 * Same-origin API paths work with the Vite development proxy and production host.
 */
export const API_BASE_PATH = "/api";

export function apiPath(endpoint: string): string {
  const normalizedEndpoint = endpoint.replace(/^\/+/, "");
  return normalizedEndpoint
    ? `${API_BASE_PATH}/${normalizedEndpoint}`
    : API_BASE_PATH;
}
