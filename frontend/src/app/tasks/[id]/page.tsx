'use client';

import { useState, useEffect } from 'react';
import { useParams, useRouter } from 'next/navigation';
import { useAuth } from '@/hooks/useAuth';
import { taskApi } from '../../../lib/api';
import { Task } from '../../../lib/types';
import Link from 'next/link';

export default function TaskDetailPage() {
  const { id } = useParams();
  const router = useRouter();
  const { user, loading, isAuthenticated } = useAuth();
  const [task, setTask] = useState<Task | null>(null);
  const [loadingTask, setLoadingTask] = useState(true);
  const [error, setError] = useState<string | null>(null);

  // Redirect to sign in if not authenticated
  useEffect(() => {
    if (!loading && !isAuthenticated) {
      router.push('/auth/sign-in');
    }
  }, [isAuthenticated, loading, router]);

  // Fetch task details
  useEffect(() => {
    if (isAuthenticated && id) {
      fetchTask();
    }
  }, [isAuthenticated, id]);

  const fetchTask = async () => {
    try {
      setLoadingTask(true);
      setError(null);
      // Note: We don't have an individual task endpoint in our API client yet
      // This will be a placeholder until the backend is ready
      const response = await taskApi.getTaskById(id as string);
      setTask(response);
    } catch (err: any) {
      setError(err.message || 'Failed to load task');
    } finally {
      setLoadingTask(false);
    }
  };

  if (loading || loadingTask) {
    return (
      <div className="min-h-screen flex items-center justify-center bg-gray-50 py-12 px-4 sm:px-6 lg:px-8">
        <div className="text-center">
          <div className="inline-block animate-spin rounded-full h-12 w-12 border-t-2 border-b-2 border-indigo-600"></div>
          <p className="mt-4 text-lg text-gray-600">Loading...</p>
        </div>
      </div>
    );
  }

  if (!isAuthenticated) {
    return null; // Will redirect via useEffect
  }

  if (error) {
    return (
      <div className="min-h-screen bg-gray-50">
        <nav className="bg-white shadow">
          <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
            <div className="flex justify-between h-16">
              <div className="flex">
                <div className="flex-shrink-0 flex items-center">
                  <span className="text-xl font-bold text-indigo-600">Task Manager</span>
                </div>
              </div>
              <div className="flex items-center">
                <div className="ml-3 relative">
                  <div className="text-sm">
                    <p className="text-gray-700">Welcome, {user?.name || user?.email}</p>
                  </div>
                  <div className="mt-1 text-sm text-gray-500">
                    <Link href="/auth/sign-out" className="text-indigo-600 hover:text-indigo-900">
                      Sign out
                    </Link>
                  </div>
                </div>
              </div>
            </div>
          </div>
        </nav>

        <div className="py-6">
          <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
            <div className="bg-white overflow-hidden shadow rounded-lg">
              <div className="px-4 py-5 sm:p-6">
                <h1 className="text-2xl font-bold text-gray-900">Task Not Found</h1>
                <p className="mt-2 text-gray-600">{error}</p>
                <div className="mt-6">
                  <Link
                    href="/tasks"
                    className="inline-flex items-center px-4 py-2 border border-transparent text-sm font-medium rounded-md shadow-sm text-white bg-indigo-600 hover:bg-indigo-700 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-indigo-500"
                  >
                    Back to Tasks
                  </Link>
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-gray-50">
      <nav className="bg-white shadow">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="flex justify-between h-16">
            <div className="flex">
              <div className="flex-shrink-0 flex items-center">
                <span className="text-xl font-bold text-indigo-600">Task Manager</span>
              </div>
              <div className="hidden sm:ml-6 sm:flex sm:space-x-8">
                <Link
                  href="/dashboard"
                  className="border-transparent text-gray-500 hover:border-gray-300 hover:text-gray-700 inline-flex items-center px-1 pt-1 border-b-2 text-sm font-medium"
                >
                  Dashboard
                </Link>
                <Link
                  href="/tasks"
                  className="border-indigo-500 text-gray-900 inline-flex items-center px-1 pt-1 border-b-2 text-sm font-medium"
                >
                  Tasks
                </Link>
              </div>
            </div>
            <div className="flex items-center">
              <div className="ml-3 relative">
                <div className="text-sm">
                  <p className="text-gray-700">Welcome, {user?.name || user?.email}</p>
                </div>
                <div className="mt-1 text-sm text-gray-500">
                  <Link href="/auth/sign-out" className="text-indigo-600 hover:text-indigo-900">
                    Sign out
                  </Link>
                </div>
              </div>
            </div>
          </div>
        </div>
      </nav>

      <div className="py-6">
        <div className="max-w-3xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="bg-white shadow overflow-hidden sm:rounded-lg">
            <div className="px-4 py-5 sm:px-6 border-b border-gray-200">
              <div className="flex justify-between items-center">
                <h3 className="text-lg leading-6 font-medium text-gray-900">
                  {task?.title || 'Task Details'}
                </h3>
                <span className={`inline-flex items-center px-3 py-0.5 rounded-full text-sm font-medium ${
                  task?.status === 'pending' ? 'bg-yellow-100 text-yellow-800' :
                  task?.status === 'in-progress' ? 'bg-blue-100 text-blue-800' :
                  'bg-green-100 text-green-800'
                }`}>
                  {task?.status?.replace('-', ' ') || 'Unknown'}
                </span>
              </div>
            </div>
            <div className="px-4 py-5 sm:p-6">
              <div className="mb-6">
                <h4 className="text-sm font-medium text-gray-500">Description</h4>
                <p className="mt-1 text-gray-900">
                  {task?.description || 'No description provided.'}
                </p>
              </div>

              <div className="grid grid-cols-2 gap-4 mb-6">
                <div>
                  <h4 className="text-sm font-medium text-gray-500">Created</h4>
                  <p className="mt-1 text-gray-900">
                    {task?.createdAt ? new Date(task.createdAt).toLocaleString() : 'Unknown'}
                  </p>
                </div>
                <div>
                  <h4 className="text-sm font-medium text-gray-500">Last Updated</h4>
                  <p className="mt-1 text-gray-900">
                    {task?.updatedAt ? new Date(task.updatedAt).toLocaleString() : 'Unknown'}
                  </p>
                </div>
              </div>

              <div className="flex justify-end space-x-3">
                <Link
                  href="/tasks"
                  className="inline-flex items-center px-4 py-2 border border-gray-300 shadow-sm text-sm font-medium rounded-md text-gray-700 bg-white hover:bg-gray-50 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-indigo-500"
                >
                  Back to Tasks
                </Link>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}