"use client";

import { createContext, useContext, useEffect, useState } from "react";

interface User {
  email: string;
  name: string;
  picture: string;
}

interface AuthContextType {
  user: User | null;
  loading: boolean;
  loginError: string | null;
  login: (credential: string) => void;
  loginWithToken: (accessToken: string) => Promise<void>;
  logout: () => void;
}

const ALLOWED_EMAILS = (process.env.NEXT_PUBLIC_ALLOWED_EMAILS ?? "").split(",").map(e => e.trim().toLowerCase()).filter(Boolean);
const ALLOWED_DOMAIN = (process.env.NEXT_PUBLIC_ALLOWED_DOMAIN ?? "").toLowerCase();

function isEmailAllowed(email: string): boolean {
  if (ALLOWED_EMAILS.length > 0) return ALLOWED_EMAILS.includes(email.toLowerCase());
  if (ALLOWED_DOMAIN) return email.toLowerCase().endsWith(`@${ALLOWED_DOMAIN}`);
  return true;
}

const AuthContext = createContext<AuthContextType>({
  user: null,
  loading: true,
  loginError: null,
  login: () => {},
  loginWithToken: async () => {},
  logout: () => {},
});

const STORAGE_KEY = "alpha_user";
const TOKEN_KEY = "alpha_token";

export function AuthProvider({ children }: { children: React.ReactNode }) {
  const [user, setUser] = useState<User | null>(null);
  const [loading, setLoading] = useState(true);
  const [loginError, setLoginError] = useState<string | null>(null);

  useEffect(() => {
    try {
      const stored = localStorage.getItem(STORAGE_KEY);
      if (stored) setUser(JSON.parse(stored));
    } catch {}
    setLoading(false);
  }, []);

  // Called with Google ID token (credential) — decode JWT payload directly
  const login = (credential: string) => {
    try {
      const payload = JSON.parse(atob(credential.split(".")[1]));
      const u: User = { email: payload.email, name: payload.name, picture: payload.picture };
      setUser(u);
      localStorage.setItem(STORAGE_KEY, JSON.stringify(u));
    } catch {
      console.error("Failed to decode credential");
    }
  };

  // Called with access token — fetch userinfo from Google
  const loginWithToken = async (accessToken: string) => {
    setLoginError(null);
    const res = await fetch("https://www.googleapis.com/oauth2/v3/userinfo", {
      headers: { Authorization: `Bearer ${accessToken}` },
    });
    const payload = await res.json();
    if (!isEmailAllowed(payload.email ?? "")) {
      setLoginError("Access restricted. Your account is not authorised.");
      return;
    }
    const u: User = { email: payload.email, name: payload.name, picture: payload.picture };
    setUser(u);
    localStorage.setItem(STORAGE_KEY, JSON.stringify(u));
    localStorage.setItem(TOKEN_KEY, accessToken);
  };

  const logout = () => {
    setUser(null);
    localStorage.removeItem(STORAGE_KEY);
    localStorage.removeItem(TOKEN_KEY);
  };

  return (
    <AuthContext.Provider value={{ user, loading, loginError, login, loginWithToken, logout }}>
      {children}
    </AuthContext.Provider>
  );
}

export function useAuth() {
  return useContext(AuthContext);
}
