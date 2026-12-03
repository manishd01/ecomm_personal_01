import React, { createContext, useContext, useEffect, useState } from "react";
import { authAPI } from "../services/api";

const AuthContext = createContext(null);

export function AuthProvider({ children }) {
  // Access token is kept in memory.
  // It is NOT stored in localStorage/sessionStorage.
  const [accessToken, setAccessToken] = useState(null);

  const [user, setUser] = useState(null);
  const [loading, setLoading] = useState(true);

  // --------------------------------------------------
  // RESTORE SESSION
  // --------------------------------------------------
  useEffect(() => {
    const restoreSession = async () => {
      try {
        /*
         * The browser automatically sends the HttpOnly
         * refresh-token cookie to the backend.
         *
         * Backend:
         * refresh cookie → validates it → returns new access token
         */
        const response = await authAPI.refresh();

        if (!response.success) {
          setUser(null);
          setAccessToken(null);
          return;
        }

        const newAccessToken = response.data.access_token;

        setAccessToken(newAccessToken);

        // Get currently logged-in customer
        const userResponse = await authAPI.getCurrentUser(newAccessToken);

        if (userResponse.success) {
          setUser(userResponse.data);
        } else {
          setUser(null);
          setAccessToken(null);
        }
      } catch (error) {
        console.error("Could not restore session:", error);

        setUser(null);
        setAccessToken(null);
      } finally {
        setLoading(false);
      }
    };

    restoreSession();
  }, []);

  // --------------------------------------------------
  // LOGIN
  // --------------------------------------------------
  const login = async (credentials) => {
    const response = await authAPI.login(credentials);

    if (!response.success) {
      return response;
    }

    /*
     * Access token stays ONLY in React memory.
     */
    const token = response.data.access_token;

    setAccessToken(token);

    /*
     * Refresh token is NOT handled by JavaScript.
     *
     * Backend should already have set:
     *
     * HttpOnly + Secure + SameSite cookie
     */

    // Load logged-in customer
    const userResponse = await authAPI.getCurrentUser(token);

    if (!userResponse.success) {
      setAccessToken(null);
      setUser(null);

      return {
        success: false,
        error: "Could not load user profile.",
      };
    }

    setUser(userResponse.data);

    return response;
  };

  // --------------------------------------------------
  // LOGOUT
  // --------------------------------------------------
  const logout = async () => {
    try {
      /*
       * Backend clears the HttpOnly refresh-token cookie.
       */
      await authAPI.logout();
    } catch (error) {
      console.error("Logout request failed:", error);
    } finally {
      /*
       * Clear access token from React memory.
       */
      setAccessToken(null);
      setUser(null);
    }
  };

  return (
    <AuthContext.Provider
      value={{
        user,
        accessToken,
        loading,
        login,
        logout,
        isAuthenticated: !!user && !!accessToken,
      }}
    >
      {children}
    </AuthContext.Provider>
  );
}

export function useAuth() {
  return useContext(AuthContext);
}
