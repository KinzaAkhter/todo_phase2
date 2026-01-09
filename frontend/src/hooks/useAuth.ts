import { useState, useEffect } from 'react';
import { User, AuthResponse } from '../lib/types';
import {
  getCurrentUser,
  isAuthenticated as checkIsAuthenticated,
  signIn as signInService,
  signOut as signOutService,
  signUp as signUpService,
  getAuthToken,
  removeAuthToken
} from '../lib/auth';

// Custom hook for authentication state management
export const useAuth = () => {
  const [user, setUser] = useState<User | null>(null);
  const [loading, setLoading] = useState(true);
  const [token, setToken] = useState<string | null>(getAuthToken());

  // Initialize authentication state on mount
  useEffect(() => {
    const initAuth = async () => {
      if (checkIsAuthenticated()) {
        const currentUser = getCurrentUser();
        if (currentUser) {
          setUser(currentUser);
        } else {
          // Token exists but is invalid, clear it
          removeAuthToken();
          setToken(null);
          setUser(null);
        }
      }
      setLoading(false);
    };

    initAuth();

    // Listen for storage changes (in case of logout from another tab)
    const handleStorageChange = () => {
      const currentToken = getAuthToken();
      if (currentToken !== token) {
        setToken(currentToken);
        if (currentToken && checkIsAuthenticated()) {
          const currentUser = getCurrentUser();
          setUser(currentUser);
        } else {
          setUser(null);
        }
      }
    };

    // Listen for visibility change to check auth status when user returns to tab
    const handleVisibilityChange = () => {
      if (!document.hidden) {
        // Tab is visible again, check auth status
        const currentToken = getAuthToken();
        if (currentToken && !checkIsAuthenticated()) {
          // Token expired while tab was hidden, clear it
          removeAuthToken();
          setToken(null);
          setUser(null);
        }
      }
    };

    window.addEventListener('storage', handleStorageChange);
    window.addEventListener('visibilitychange', handleVisibilityChange);

    return () => {
      window.removeEventListener('storage', handleStorageChange);
      window.removeEventListener('visibilitychange', handleVisibilityChange);
    };
  }, [token]);

  // Sign up function
  const signUp = async (email: string, password: string, name?: string): Promise<AuthResponse> => {
    setLoading(true);
    try {
      const response = await signUpService(email, password, name);
      setToken(response.token);
      setUser(response.user);
      return response;
    } catch (error) {
      throw error;
    } finally {
      setLoading(false);
    }
  };

  // Sign in function
  const signIn = async (email: string, password: string): Promise<AuthResponse> => {
    setLoading(true);
    try {
      const response = await signInService(email, password);
      setToken(response.token);
      setUser(response.user);
      return response;
    } catch (error) {
      throw error;
    } finally {
      setLoading(false);
    }
  };

  // Sign out function
  const signOut = async (): Promise<void> => {
    setLoading(true);
    try {
      await signOutService();
      setToken(null);
      setUser(null);
    } catch (error) {
      throw error;
    } finally {
      setLoading(false);
    }
  };

  // Update user information
  const updateUser = (userData: Partial<User>) => {
    setUser(prevUser => prevUser ? { ...prevUser, ...userData } : null);
  };

  // Check if user is authenticated
  const isAuthenticated = (): boolean => {
    return !!user && !!token;
  };

  return {
    user,
    token,
    loading,
    isAuthenticated: isAuthenticated(),
    signUp,
    signIn,
    signOut,
    updateUser,
  };
};