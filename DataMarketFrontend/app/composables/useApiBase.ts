export function useApiBase() {
  const config = useRuntimeConfig()
  return config.public.apiBaseUrl as string
}
