import { defineNuxtRouteMiddleware, navigateTo } from '#app'
import { useAuth } from '~/composables/useAuth'

export default defineNuxtRouteMiddleware((to) => {
  // Autenticação baseada em localStorage/JWT corre apenas no cliente
  if (import.meta.server) return

  const { initAuth, isAuthenticated, isOfflineMode } = useAuth()
  initAuth()

  if (to.path === '/login') {
    if (isAuthenticated.value) {
      return navigateTo('/')
    }
    return
  }

  if (!isAuthenticated.value && !isOfflineMode.value) {
    return navigateTo('/login')
  }
})
