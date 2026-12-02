
const API_BASE_URL = import.meta.env.VITE_API_URL || "http://localhost:8000";

// Keep the access token in memory.
let accessToken = null;

export function setAccessToken(token) {
  accessToken = token;
}

export function clearAccessToken() {
  accessToken = null;
}

export async function apiRequest(path, options = {}) {
  const headers = {
    ...options.headers,
  };

  if (accessToken) {
    headers.Authorization = `Bearer ${accessToken}`;
  }

  if (options.body && !(options.body instanceof FormData)) {
    headers["Content-Type"] = "application/json";
  }

  const response = await fetch(`${API_BASE_URL}${path}`, {
    ...options,
    headers,
  });

  if (!response.ok) {
    const errorData = await response.json().catch(() => ({}));

    throw new Error(
      errorData.detail || `Request failed with status ${response.status}`
    );
  }

  return response.json();
}

export async function checkApiHealth() {
  const response = await fetch(`${API_BASE_URL}/api/health`);

  if (!response.ok) {
    throw new Error("Backend API request failed");
  }

  const data = await response.json();

  if (data.status !== "healthy") {
    throw new Error("Backend is not healthy");
  }

  return data;
}

export async function loginUser(username, password) {
  const response = await fetch(`${API_BASE_URL}/api/auth/login`, {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
    },
    body: JSON.stringify({ username, password }),
  });

  const data = await response.json().catch(() => ({}));

  if (!response.ok) {
    throw new Error(data.detail || "Login failed.");
  }

  setAccessToken(data.access_token);

  try {
    const user = await apiRequest("/api/auth/me");
    return user;
  } catch (error) {
    clearAccessToken();
    throw error;
  }
}

export async function getCurrentUser() {
  return apiRequest("/api/auth/me");
}

export async function getDashboardTest() {
  return apiRequest("/api/dashboard/test");
}
