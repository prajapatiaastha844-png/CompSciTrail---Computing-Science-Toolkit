import { clearTokens, getAccessToken, getRefreshToken, isTokenExpired, setTokens } from "./jwt";

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || "/api";

async function tryRefreshToken() {
  const refresh = getRefreshToken();
  if (!refresh || isTokenExpired(refresh)) {
    return null;
  }
  const response = await fetch(`${API_BASE_URL}/auth/token/refresh/`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ refresh }),
  });
  if (!response.ok) {
    clearTokens();
    return null;
  }
  const data = await response.json();
  setTokens(data);
  return data.access || null;
}

export async function apiRequest(path, options = {}) {
  const headers = {
    "Content-Type": "application/json",
    ...(options.headers || {}),
  };

  let token = getAccessToken();
  if (token && isTokenExpired(token)) {
    token = await tryRefreshToken();
  }
  if (token && !isTokenExpired(token)) {
    headers.Authorization = `Bearer ${token}`;
  }

  const response = await fetch(`${API_BASE_URL}${path}`, {
    ...options,
    headers,
  });

  const contentType = response.headers.get("content-type") || "";
  const body = contentType.includes("application/json")
    ? await response.json()
    : await response.text();

  if (!response.ok) {
    const message =
      (typeof body === "object" && (body.message || body.detail)) ||
      `Request failed with status ${response.status}`;
    const err = new Error(message);
    err.status = response.status;
    err.body = body;
    throw err;
  }

  return body;
}
