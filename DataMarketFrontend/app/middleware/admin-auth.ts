import type { RouteLocationNormalized } from 'vue-router'

export default defineNuxtRouteMiddleware(
  async (to: RouteLocationNormalized, _from: RouteLocationNormalized) => {
    // 仅在客户端运行
    if (import.meta.server) {
      return
    }

    const { verify } = useAuth()

    // 验证 token
    const isValid = await verify()

    // 如果未认证且不是登录页，重定向到登录页
    if (!isValid && to.path !== '/admin/login') {
      return navigateTo('/admin/login')
    }

    // 如果已认证且在登录页，重定向到管理首页
    if (isValid && to.path === '/admin/login') {
      return navigateTo('/admin')
    }
  }
)
