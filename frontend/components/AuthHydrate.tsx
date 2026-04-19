"use client";

import { useEffect } from "react";
import { useAuthStore } from "@/store/authStore";
import { refreshUser } from "@/lib/authClient";

export function AuthHydrate() {
  const setUser = useAuthStore((s) => s.setUser);
  const setHydrated = useAuthStore((s) => s.setHydrated);

  useEffect(() => {
    refreshUser()
      .then((user) => {
        setUser(user ?? null);
      })
      .finally(() => {
        setHydrated(true);
      });
  }, [setUser, setHydrated]);

  return null;
}
