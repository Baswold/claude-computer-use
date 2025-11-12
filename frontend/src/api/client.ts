import axios, { AxiosError } from 'axios';

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL ?? 'http://localhost:8000';

export const api = axios.create({
  baseURL: API_BASE_URL,
});

// Add response interceptor for global error handling
api.interceptors.response.use(
  (response) => response,
  (error: AxiosError) => {
    // Log errors for debugging
    console.error('API Error:', error);

    // Enhance error message based on status code
    if (error.response) {
      const status = error.response.status;
      const errorMessage = (error.response.data as any)?.detail || error.message;

      switch (status) {
        case 404:
          console.error(`Resource not found: ${errorMessage}`);
          break;
        case 422:
          console.error(`Validation error: ${errorMessage}`);
          break;
        case 500:
          console.error(`Server error: ${errorMessage}`);
          break;
        default:
          console.error(`Error ${status}: ${errorMessage}`);
      }
    } else if (error.request) {
      // Network error
      console.error('Network error: Unable to reach the server');
    }

    return Promise.reject(error);
  }
);

// Helper function to extract user-friendly error messages
export function getErrorMessage(error: unknown): string {
  if (axios.isAxiosError(error)) {
    const detail = (error.response?.data as any)?.detail;
    if (typeof detail === 'string') {
      return detail;
    }
    if (Array.isArray(detail)) {
      return detail.map((err: any) => err.msg).join(', ');
    }
    if (error.response?.status === 404) {
      return 'Resource not found';
    }
    if (error.response?.status === 422) {
      return 'Invalid input data';
    }
    if (error.response?.status === 500) {
      return 'Server error. Please try again later.';
    }
    if (!error.response) {
      return 'Network error. Please check your connection.';
    }
  }
  return error instanceof Error ? error.message : 'An unexpected error occurred';
}
