import { createContext, useContext, useEffect, useMemo, useState } from "react";
import { api } from "../api/client";

const AuthContext = createContext(null);

export function AuthProvider({ children }) {
  const [user, setUser] = useState(null);
  const [loading, setLoading] = useState(true);

  async function loadUser() {
    const token = localStorage.getItem("kc-token");
    if (!token) {
      setUser(null);
      setLoading(false);
      return;
    }

    try {
      const currentUser = await api.me();
      setUser(currentUser);
    } catch {
      localStorage.removeItem("kc-token");
      setUser(null);
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    loadUser();
  }, []);

  async function login(payload) {
    const data = await api.login(payload);
    localStorage.setItem("kc-token", data.access_token);
    await loadUser();
  }

  async function signup(payload) {
    const data = await api.signup(payload);
    localStorage.setItem("kc-token", data.access_token);
    await loadUser();
  }

  function logout() {
    localStorage.removeItem("kc-token");
    setUser(null);
  }

  const value = useMemo(
    () => ({ user, loading, login, signup, logout, refreshUser: loadUser }),
    [user, loading]
  );

  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>;
}

export function useAuth() {
  return useContext(AuthContext);
}
