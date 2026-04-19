import type { User } from "@/store/authStore";

const API = "/api/auth";

export async function login(email: string, password: string): Promise<User> {
  const res = await fetch(`${API}/login`, {
    method: "POST",
    credentials: "include",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ email, password }),
  });
  const data = await res.json();
  if (!res.ok) throw new Error(data.detail ?? "Login failed");
  return data.user;
}

export async function register(
  email: string,
  password: string,
  role: string = "student"
): Promise<User> {
  const res = await fetch(`${API}/register`, {
    method: "POST",
    credentials: "include",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ email, password, role }),
  });
  const data = await res.json();
  if (!res.ok) throw new Error(data.detail ?? "Registration failed");
  return data;
}

export async function fetchUser(): Promise<User | null> {
  const res = await fetch(`${API}/me`, { credentials: "include" });
  if (res.status === 401) return null;
  const data = await res.json();
  if (!res.ok) throw new Error(data.detail ?? "Request failed");
  return data;
}

export async function refreshUser(): Promise<User | null> {
  const res = await fetch(`${API}/refresh`, {
    method: "POST",
    credentials: "include",
  });
  if (res.status === 401) return null;
  const data = await res.json();
  if (!res.ok) return null;
  return data.user ?? null;
}

export async function logout(): Promise<void> {
  await fetch(`${API}/logout`, {
    method: "POST",
    credentials: "include",
  });
}
