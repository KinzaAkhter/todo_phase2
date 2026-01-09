'use client';

import { useEffect } from 'react';
import { useRouter } from 'next/navigation';
import { useAuth } from '@/hooks/useAuth';

export default function SignOutPage() {
  const { signOut, loading, isAuthenticated } = useAuth();
  const router = useRouter();

  useEffect(() => {
    const handleSignOut = async () => {
      if (isAuthenticated) {
        try {
          await signOut();
          router.push('/'); // Redirect to home page after signing out
        } catch (error) {
          console.error('Error during sign out:', error);
          // Even if there's an error, still redirect to home
          router.push('/');
        }
      } else {
        // If not authenticated, just redirect to home
        router.push('/');
      }
    };

    handleSignOut();
  }, [signOut, router, isAuthenticated]);

  return (
    <div className="min-h-screen flex items-center justify-center bg-gray-50 py-12 px-4 sm:px-6 lg:px-8">
      <div className="text-center">
        <div className="inline-block animate-spin rounded-full h-12 w-12 border-t-2 border-b-2 border-indigo-600"></div>
        <p className="mt-4 text-lg text-gray-600">
          {loading ? 'Signing out...' : 'Redirecting...'}
        </p>
      </div>
    </div>
  );
}