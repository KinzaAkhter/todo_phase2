import '../../styles/globals.css';
import type { Metadata } from 'next';
import { AuthProvider } from '../context/AuthContext';
import ErrorBoundary from '../components/ui/ErrorBoundary';

export const metadata: Metadata = {
  title: 'Frontend Auth App',
  description: 'A Next.js application with authentication and task management',
};

export default function RootLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <html lang="en">
      <body>
        <ErrorBoundary>
          <AuthProvider>
            {children}
          </AuthProvider>
        </ErrorBoundary>
      </body>
    </html>
  );
}