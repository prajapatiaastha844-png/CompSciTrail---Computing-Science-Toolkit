import { apiRequest } from "./api";
import {
  clearTokens,
  getRefreshToken,
  getStoredUser,
  setStoredUser,
  setTokens,
} from "./jwt";

export async function loginWithCredentials({ username, password }) {
  const trimmedUsername = (username || "").trim();
  if (!trimmedUsername || !password) {
    throw new Error("Username and password are required.");
  }

  const tokens = await apiRequest("/auth/token/", {
    method: "POST",
    body: JSON.stringify({ username: trimmedUsername, password }),
  });
  setTokens(tokens);

  let user = { username: trimmedUsername };
  try {
    const me = await apiRequest("/accounts/me/");
    if (me?.data) {
      user = me.data;
    }
  } catch {
    // Fallback to minimal user object if profile fetch is unavailable
  }

  setStoredUser(user);
  return user;
}

export async function registerAccount({ username, email, firstName, password }) {
  const res = await apiRequest("/accounts/register/", {
    method: "POST",
    body: JSON.stringify({
      username: (username || "").trim(),
      email: (email || "").trim(),
      first_name: (firstName || "").trim(),
      password,
    }),
  });
  return res.data;
}

export async function updateProfile({ email, first_name, last_name }) {
  const res = await apiRequest("/accounts/me/", {
    method: "PATCH",
    body: JSON.stringify({ email, first_name, last_name }),
  });
  if (res?.data) {
    setStoredUser(res.data);
  }
  return res.data;
}

export async function changePassword({ old_password, new_password }) {
  return apiRequest("/accounts/change-password/", {
    method: "POST",
    body: JSON.stringify({ old_password, new_password }),
  });
}

export async function refreshAccessToken() {
  const refresh = getRefreshToken();
  if (!refresh) {
    throw new Error("No refresh token available");
  }
  const tokens = await apiRequest("/auth/token/refresh/", {
    method: "POST",
    body: JSON.stringify({ refresh }),
  });
  setTokens(tokens);
  return tokens;
}

export function logoutUser() {
  clearTokens();
}

export function getCurrentUser() {
  return getStoredUser();
}
