export function getApiBase(): string {
  const rawEnv = process.env.NEXT_PUBLIC_API_URL?.trim();
  if (rawEnv) {
    const firstToken = rawEnv.split(/\s+/)[0] || "";
    try {
      const parsed = new URL(firstToken);
      const cleanPath = parsed.pathname.replace(/\/+$/, "");
      const apiPath = cleanPath.endsWith("/api/v1") ? cleanPath : "/api/v1";
      return `${parsed.origin}${apiPath}`;
    } catch {
      // Ignore malformed env var and fall through to runtime origin detection
    }
  }
  if (typeof window !== "undefined") {
    const { protocol, hostname } = window.location;
    if (hostname.includes(".app.github.dev")) {
      return `${protocol}//${hostname.replace("-3000.", "-8000.")}/api/v1`;
    }
    if (hostname.endsWith(".vercel.app")) {
      return "https://buildwise-ai-backend-95gv.onrender.com/api/v1";
    }
  }
  return "http://localhost:8000/api/v1";
}

export const API_BASE = getApiBase();

export function getStoredToken(): string | null {
  if (typeof window === "undefined") return null;
  return localStorage.getItem("buildwise_token");
}

export function setStoredToken(token: string | null) {
  if (typeof window === "undefined") return;
  if (token) localStorage.setItem("buildwise_token", token);
  else localStorage.removeItem("buildwise_token");
}

export async function apiFetch<T = any>(
  path: string,
  options: RequestInit = {}
): Promise<T> {
  const token = getStoredToken();
  const headers: Record<string, string> = {
    ...(options.headers as Record<string, string>),
  };

  if (!(options.body instanceof FormData) && !headers["Content-Type"]) {
    headers["Content-Type"] = "application/json";
  }
  if (token) {
    headers["Authorization"] = `Bearer ${token}`;
  }

  const res = await fetch(`${getApiBase()}${path}`, {
    ...options,
    headers,
  });

  if (!res.ok) {
    let message = `Request failed (${res.status})`;
    try {
      const err = await res.json();
      message = err.detail || message;
    } catch {
      // ignore parse error
    }
    throw new Error(message);
  }

  const contentType = res.headers.get("content-type") || "";
  if (contentType.includes("application/json")) {
    return res.json();
  }
  return res as unknown as T;
}

export function formatINR(amount: number | null | undefined): string {
  if (amount === null || amount === undefined || Number.isNaN(amount)) return "₹0";
  return new Intl.NumberFormat("en-IN", {
    style: "currency",
    currency: "INR",
    maximumFractionDigits: 0,
  }).format(amount);
}

export function formatCompactINR(amount: number | null | undefined): string {
  if (!amount) return "₹0";
  if (amount >= 10000000) return `₹${(amount / 10000000).toFixed(2)} Cr`;
  if (amount >= 100000) return `₹${(amount / 100000).toFixed(2)} L`;
  return formatINR(amount);
}
