'use client';

import React, { createContext, useContext, useEffect, useState, ReactNode } from 'react';
import { User, AuthResponse, AuthContextType } from '../lib/types';
import { getCurrentUser, isAuthenticated as checkIsAuthenticated, signIn, signOut, signUp } from '../lib/auth';

const AuthContext = createContext<AuthContextType | undefined>(undefined);

interface AuthProviderProps {
  children: ReactNode;
}

export const AuthProvider: React.FC<AuthProviderProps> = ({ children }) => {
  const [user, setUser] = useState<User | null>(null);
  const [loading, setLoading] = useState(true);

  // Get token from localStorage
  const getToken = () => {
    if (typeof window !== 'undefined') {
      return localStorage.getItem('auth_token');
    }
    return null;
  };

  const [token, setToken] = useState<string | null>(getToken());

  // Check authentication status on mount
  useEffect(() => {
    const checkAuthStatus = async () => {
      if (checkIsAuthenticated()) {
        const currentUser = getCurrentUser();
        if (currentUser) {
          setUser(currentUser);
        } else {
          // Token exists but is invalid, clear it
          localStorage.removeItem('auth_token');
          setToken(null);
        }
      }
      setLoading(false);
    };

    checkAuthStatus();

    // Listen for storage changes (in case of logout from another tab)
    const handleStorageChange = () => {
      const currentToken = getToken();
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

    window.addEventListener('storage', handleStorageChange);

    return () => {
      window.removeEventListener('storage', handleStorageChange);
    };
  }, []);

  const updateUser = (userData: Partial<User>) => {
    setUser(prevUser => prevUser ? { ...prevUser, ...userData } : null);
  };

  const signInWrapper = async (email: string, password: string): Promise<AuthResponse> => {
    setLoading(true);
    try {
      const response = await signIn(email, password);
      setToken(response.token);
      setUser(response.user);
      return response;
    } finally {
      setLoading(false);
    }
  };

  const signUpWrapper = async (email: string, password: string, name?: string): Promise<AuthResponse> => {
    setLoading(true);
    try {
      const response = await signUp(email, password, name);
      setToken(response.token);
      setUser(response.user);
      return response;
    } finally {
      setLoading(false);
    }
  };

  const signOutWrapper = async (): Promise<void> => {
    setLoading(true);
    try {
      await signOut();
      setToken(null);
      setUser(null);
    } finally {
      setLoading(false);
    }
  };

  const contextValue: AuthContextType = {
    user,
    token,
    loading,
    isAuthenticated: !!user && !!token,
    signUp: signUpWrapper,
    signIn: signInWrapper,
    signOut: signOutWrapper,
    updateUser,
  };

  return (
    <AuthContext.Provider value={contextValue}>
      {children}
    </AuthContext.Provider>
  );
};

export const useAuth = () => {
  const context = useContext(AuthContext);
  if (context === undefined) {
    throw new Error('useAuth must be used within an AuthProvider');
  }
  return context;
};