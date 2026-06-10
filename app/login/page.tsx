"use client";

import { useEffect } from "react";
import { useRouter } from "next/navigation";
import { useGoogleLogin } from "@react-oauth/google";
import { TrendingUp, ShieldCheck } from "lucide-react";
import { useAuth } from "@/lib/context/AuthContext";

const AUTH_ENABLED = Boolean(process.env.NEXT_PUBLIC_GOOGLE_CLIENT_ID);

function GoogleIcon() {
  return (
    <svg width="18" height="18" viewBox="0 0 18 18" fill="none">
      <path d="M17.64 9.2c0-.637-.057-1.251-.164-1.84H9v3.481h4.844c-.209 1.125-.843 2.078-1.796 2.717v2.258h2.908c1.702-1.567 2.684-3.875 2.684-6.615z" fill="#4285F4"/>
      <path d="M9 18c2.43 0 4.467-.806 5.956-2.184l-2.908-2.258c-.806.54-1.837.86-3.048.86-2.344 0-4.328-1.584-5.036-3.711H.957v2.332A8.997 8.997 0 0 0 9 18z" fill="#34A853"/>
      <path d="M3.964 10.707A5.41 5.41 0 0 1 3.682 9c0-.593.102-1.17.282-1.707V4.961H.957A8.996 8.996 0 0 0 0 9c0 1.452.348 2.827.957 4.039l3.007-2.332z" fill="#FBBC05"/>
      <path d="M9 3.58c1.321 0 2.508.454 3.44 1.345l2.582-2.58C13.463.891 11.426 0 9 0A8.997 8.997 0 0 0 .957 4.961L3.964 7.293C4.672 5.163 6.656 3.58 9 3.58z" fill="#EA4335"/>
    </svg>
  );
}

export default function LoginPage() {
  const { user, loading, loginError, loginWithToken } = useAuth();
  const router = useRouter();

  useEffect(() => {
    if (!AUTH_ENABLED) { router.replace("/dashboard"); return; }
    if (!loading && user) router.replace("/dashboard");
  }, [user, loading, router]);

  const handleLogin = useGoogleLogin({
    onSuccess: async (response) => {
      await loginWithToken(response.access_token);
      router.replace("/dashboard");
    },
    onError: () => console.error("Google login failed"),
  });

  if (loading || user) return null;

  return (
    <div
      className="min-h-screen flex flex-col items-center justify-center px-4"
      style={{ background: "var(--bg-base)" }}
    >
      {/* Card */}
      <div
        className="w-full max-w-sm rounded-2xl p-8 flex flex-col items-center gap-6"
        style={{ background: "var(--bg-card)", border: "1px solid var(--border)" }}
      >
        {/* Logo */}
        <div className="flex flex-col items-center gap-3">
          <div
            className="w-14 h-14 rounded-2xl flex items-center justify-center"
            style={{ background: "var(--gold-dim)", border: "1px solid rgba(240,180,41,0.3)" }}
          >
            <TrendingUp size={28} style={{ color: "var(--gold)" }} />
          </div>
          <div className="text-center">
            <div className="text-xl font-bold tracking-wider" style={{ color: "var(--text-primary)" }}>
              ALPHA<span style={{ color: "var(--gold)" }}>SEARCH</span>
            </div>
            <div className="text-xs tracking-widest uppercase mt-0.5" style={{ color: "var(--text-muted)" }}>
              Wealth Intelligence Platform
            </div>
          </div>
        </div>

        {/* Divider */}
        <div className="w-full h-px" style={{ background: "var(--border)" }} />

        {/* Sign in section */}
        <div className="w-full flex flex-col items-center gap-4">
          <p className="text-sm text-center" style={{ color: "var(--text-secondary)" }}>
            Sign in to access the platform
          </p>

          <button
            onClick={() => handleLogin()}
            className="w-full flex items-center justify-center gap-3 px-4 py-3 rounded-xl text-sm font-medium transition-all duration-150 hover:opacity-90 active:scale-[0.98]"
            style={{
              background: "var(--bg-surface)",
              border: "1px solid var(--border)",
              color: "var(--text-primary)",
            }}
          >
            <GoogleIcon />
            Continue with Google
          </button>
        </div>

        {/* Auth error */}
        {loginError && (
          <div className="w-full px-3 py-2 rounded-lg text-xs text-center" style={{ background: "rgba(220,38,38,0.1)", border: "1px solid rgba(220,38,38,0.3)", color: "#f87171" }}>
            {loginError}
          </div>
        )}

        {/* Security note */}
        <div className="flex items-center gap-2 text-[11px]" style={{ color: "var(--text-muted)" }}>
          <ShieldCheck size={12} />
          Secure · Confidential · Authorized personnel only
        </div>
      </div>

      {/* Footer */}
      <p className="mt-6 text-[11px]" style={{ color: "var(--text-muted)" }}>
        © 2026 Alpha Search. All rights reserved.
      </p>
    </div>
  );
}
