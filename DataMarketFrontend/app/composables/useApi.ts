import type { UseFetchOptions } from 'nuxt/app'

export interface ApiResponse<T = any> {
  code: number
  msg: string
  data?: T
}

export function useApi<T = any>(url: string, options?: UseFetchOptions<ApiResponse<T>>) {
  const { token } = useAuth()
  const apiBaseUrl = useApiBase()

  const defaultOptions: UseFetchOptions<ApiResponse<T>> = {
    baseURL: apiBaseUrl,
    headers: {
      ...(token.value ? { Authorization: `Bearer ${token.value}` } : {}),
    },
    onResponse({ response }) {
      if (response._data?.code !== 0) {
        console.error('API Error:', response._data?.msg)
      }
    },
  }

  return useFetch(url, { ...defaultOptions, ...options })
}

export async function apiPost<T = any>(url: string, body?: any) {
  const { token } = useAuth()
  const apiBaseUrl = useApiBase()
  return await $fetch<ApiResponse<T>>(url, {
    baseURL: apiBaseUrl,
    method: 'POST',
    body,
    headers: token.value ? { Authorization: `Bearer ${token.value}` } : {},
  })
}

export async function apiPut<T = any>(url: string, query: Record<string, any>, body?: any) {
  const { token } = useAuth()
  const apiBaseUrl = useApiBase()
  return await $fetch<ApiResponse<T>>(url, {
    baseURL: apiBaseUrl,
    method: 'PUT',
    query,
    body,
    headers: token.value ? { Authorization: `Bearer ${token.value}` } : {},
  })
}

export async function apiDelete<T = any>(url: string, query: Record<string, any>) {
  const { token } = useAuth()
  const apiBaseUrl = useApiBase()
  return await $fetch<ApiResponse<T>>(url, {
    baseURL: apiBaseUrl,
    method: 'DELETE',
    query,
    headers: token.value ? { Authorization: `Bearer ${token.value}` } : {},
  })
}
