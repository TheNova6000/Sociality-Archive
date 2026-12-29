import { createContext, useCallback, useContext, useEffect, useState } from "react";
import { api, getToken, saveToken } from "./api.js";

// Who is logged in, shared by every page. The token is valid for one hour; after that the user logs in again.
const Auth = createContext(null);

export function AuthProvider({ children }) {
  const [user, setUser] = useState(null);
  const [ready, setReady] = useState(false);

  // A page was opened: is there a token that still works?
  useEffect(() => {
    if (!getToken()) return setReady(true);
    api("/users/profile").then(setUser)
      .catch((error) => { if ([401, 403, 404].includes(error.status)) saveToken(null); })
      .finally(() => setReady(true));
  }, []);

  const login = useCallback(async (email, password) => {
    const { token } = await api("/auth/login", { method: "POST", body: { email, password } });
    saveToken(token);
    setUser(await api("/users/profile"));
  }, []);
  const register = useCallback(async (fields) => {
    await api("/auth/register", { method: "POST", body: fields });
    await login(fields.email, fields.password);
  }, [login]);
  // Logging out means forgetting the token.
  const logout = useCallback(() => { saveToken(null); setUser(null); }, []);

  return <Auth.Provider value={{ user, ready, setUser, login, register, logout }}>{children}</Auth.Provider>;
}

export const useAuth = () => useContext(Auth);
