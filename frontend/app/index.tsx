import React, { useEffect } from 'react';
import { useRouter, useSegments } from 'expo-router';
import { useAuthStore } from '../src/store/authStore';
import LoadingSpinner from '../src/components/LoadingSpinner';
import { UserRole } from '../src/types';

export default function Index() {
  const router = useRouter();
  const segments = useSegments();
  const { user, isAuthenticated, isLoading, loadUser } = useAuthStore();

  useEffect(() => {
    loadUser();
  }, []);

  useEffect(() => {
    if (isLoading) return;

    const inAuthGroup = segments[0] === 'auth';

    if (!isAuthenticated && !inAuthGroup) {
      // Redirect to login if not authenticated
      router.replace('/auth/login');
    } else if (isAuthenticated && inAuthGroup) {
      // Redirect to appropriate dashboard if authenticated
      if (user?.role === UserRole.ADMIN) {
        router.replace('/admin/dashboard');
      } else {
        router.replace('/customer/home');
      }
    } else if (isAuthenticated && segments.length === 0) {
      // Initial redirect after auth
      if (user?.role === UserRole.ADMIN) {
        router.replace('/admin/dashboard');
      } else {
        router.replace('/customer/home');
      }
    }
  }, [isAuthenticated, isLoading, segments, user]);

  if (isLoading) {
    return <LoadingSpinner />;
  }

  return <LoadingSpinner />;
}
