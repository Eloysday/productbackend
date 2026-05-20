import { ref, computed } from 'vue'

interface Admin {
  id: number
  username: string
  email: string
}

const admin = ref<Admin | null>(null)
const token = ref<string | null>(null)

export const useAuth = () => {
  if (import.meta.client && !token.value) {
    token.value = localStorage.getItem('admin_token')
  }

  const isAuthenticated = computed(() => !!token.value && !!admin.value)

  const login = async (username: string, password: string) => {
    const apiBaseUrl = useApiBase()
    try {
      const response = await $fetch<{
        code: number
        msg: string
        data?: {
          token: string
          admin: Admin
        }
      }>('/api/auth/login', {
        baseURL: apiBaseUrl,
        method: 'POST',
        body: { username, password },
      })

      if (response.code === 0 && response.data) {
        token.value = response.data.token
        admin.value = response.data.admin

        if (import.meta.client) {
          localStorage.setItem('admin_token', response.data.token)
        }

        return { success: true }
      }

      return { success: false, message: response.msg || '登录失败' }
    } catch (error: any) {
      console.error('Login error:', error)
      return {
        success: false,
        message: error.data?.msg || '登录失败，请检查用户名和密码',
      }
    }
  }

  const logout = async () => {
    const apiBaseUrl = useApiBase()
    try {
      if (token.value) {
        await $fetch('/api/auth/logout', {
          baseURL: apiBaseUrl,
          method: 'POST',
          headers: {
            Authorization: `Bearer ${token.value}`,
          },
        })
      }
    } catch (error) {
      console.error('Logout error:', error)
    } finally {
      token.value = null
      admin.value = null

      if (import.meta.client) {
        localStorage.removeItem('admin_token')
      }
    }
  }

  const verify = async () => {
    if (!token.value) {
      return false
    }

    const apiBaseUrl = useApiBase()
    try {
      const response = await $fetch<{
        code: number
        msg: string
        data?: {
          admin: Admin
        }
      }>('/api/auth/verify', {
        baseURL: apiBaseUrl,
        headers: {
          Authorization: `Bearer ${token.value}`,
        },
      })

      if (response.code === 0 && response.data) {
        admin.value = response.data.admin
        return true
      }

      token.value = null
      admin.value = null
      if (import.meta.client) {
        localStorage.removeItem('admin_token')
      }
      return false
    } catch (error) {
      console.error('Verify error:', error)
      token.value = null
      admin.value = null
      if (import.meta.client) {
        localStorage.removeItem('admin_token')
      }
      return false
    }
  }

  const getAuthHeaders = () => {
    return token.value ? { Authorization: `Bearer ${token.value}` } : { Authorization: '' }
  }

  return {
    admin,
    token,
    isAuthenticated,
    login,
    logout,
    verify,
    getAuthHeaders,
  }
}
