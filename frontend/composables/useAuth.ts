import { computed } from 'vue'
import { useRuntimeConfig, useState, navigateTo } from '#app'

export interface AuthUser {
  id: string
  username: string
  email: string
  first_name: string
  last_name: string
  role: string
  phone?: string
}

export interface AuthTenant {
  id: string
  name: string
  slug: string
  province?: string
  plan: string
  phone?: string
}

interface StoredAuth {
  access: string
  refresh: string
  user: AuthUser
  tenant: AuthTenant
}

const STORAGE_KEY = 'agrotrack_auth_v1'
const OFFLINE_MODE_KEY = 'agrotrack_offline_mode'

export const useAuth = () => {
  const config = useRuntimeConfig()
  const apiBase = config.public.apiBase

  const accessToken = useState<string | null>('auth_access', () => null)
  const refreshToken = useState<string | null>('auth_refresh', () => null)
  const user = useState<AuthUser | null>('auth_user', () => null)
  const tenant = useState<AuthTenant | null>('auth_tenant', () => null)
  const isOfflineMode = useState<boolean>('auth_offline_mode', () => false)
  const initialized = useState<boolean>('auth_initialized', () => false)

  const initAuth = () => {
    if (initialized.value || typeof window === 'undefined') return
    try {
      const raw = localStorage.getItem(STORAGE_KEY)
      if (raw) {
        const parsed: StoredAuth = JSON.parse(raw)
        accessToken.value = parsed.access || null
        refreshToken.value = parsed.refresh || null
        user.value = parsed.user || null
        tenant.value = parsed.tenant || null
      }
      isOfflineMode.value = localStorage.getItem(OFFLINE_MODE_KEY) === '1'
    } catch {
      localStorage.removeItem(STORAGE_KEY)
    } finally {
      initialized.value = true
    }
  }

  const persist = (data: StoredAuth) => {
    accessToken.value = data.access
    refreshToken.value = data.refresh
    user.value = data.user
    tenant.value = data.tenant
    isOfflineMode.value = false
    if (typeof window !== 'undefined') {
      localStorage.setItem(STORAGE_KEY, JSON.stringify(data))
      localStorage.removeItem(OFFLINE_MODE_KEY)
    }
  }

  const enterOfflineMode = () => {
    isOfflineMode.value = true
    if (typeof window !== 'undefined') {
      localStorage.setItem(OFFLINE_MODE_KEY, '1')
    }
  }

  const clearOfflineMode = () => {
    isOfflineMode.value = false
    if (typeof window !== 'undefined') {
      localStorage.removeItem(OFFLINE_MODE_KEY)
    }
  }

  const isAuthenticated = computed(() => Boolean(accessToken.value && user.value))

  const getAuthHeaders = (): Record<string, string> => {
    initAuth()
    if (!accessToken.value) return {}
    return {
      Authorization: `Bearer ${accessToken.value}`,
    }
  }

  const login = async (username: string, password: string) => {
    const res = await $fetch<StoredAuth>(`${apiBase}/auth/login`, {
      method: 'POST',
      body: { username, password },
    })
    persist(res)
    return res
  }

  const registerFarm = async (payload: {
    farm_name: string
    province?: string
    phone?: string
    owner_name: string
    email: string
    password: string
  }) => {
    const res = await $fetch<StoredAuth>(`${apiBase}/auth/register`, {
      method: 'POST',
      body: payload,
    })
    persist(res)
    return res
  }

  const refreshAccessToken = async (): Promise<boolean> => {
    initAuth()
    if (!refreshToken.value) return false
    try {
      const res = await $fetch<{ access: string }>(`${apiBase}/auth/refresh`, {
        method: 'POST',
        body: { refresh: refreshToken.value },
      })
      accessToken.value = res.access
      if (typeof window !== 'undefined' && user.value && tenant.value) {
        localStorage.setItem(
          STORAGE_KEY,
          JSON.stringify({
            access: res.access,
            refresh: refreshToken.value,
            user: user.value,
            tenant: tenant.value,
          }),
        )
      }
      return true
    } catch {
      return false
    }
  }

  const authedFetch = async <T>(path: string, options: any = {}): Promise<T> => {
    initAuth()
    try {
      return await $fetch<T>(`${apiBase}${path}`, {
        ...options,
        headers: {
          ...(options.headers || {}),
          ...getAuthHeaders(),
        },
      })
    } catch (err: any) {
      if (err?.status === 401 || err?.statusCode === 401) {
        const refreshed = await refreshAccessToken()
        if (refreshed) {
          return await $fetch<T>(`${apiBase}${path}`, {
            ...options,
            headers: {
              ...(options.headers || {}),
              ...getAuthHeaders(),
            },
          })
        }
        await logout()
      }
      throw err
    }
  }

  const fetchMe = async (): Promise<boolean> => {
    initAuth()
    if (!accessToken.value) return false
    try {
      const res = await authedFetch<{ user: AuthUser; tenant: AuthTenant }>('/auth/me')
      if (res?.user && res?.tenant) {
        user.value = res.user
        tenant.value = res.tenant
        if (typeof window !== 'undefined' && accessToken.value && refreshToken.value) {
          localStorage.setItem(
            STORAGE_KEY,
            JSON.stringify({
              access: accessToken.value,
              refresh: refreshToken.value,
              user: res.user,
              tenant: res.tenant,
            }),
          )
        }
      }
      return true
    } catch {
      return false
    }
  }

  const logout = async () => {
    accessToken.value = null
    refreshToken.value = null
    user.value = null
    tenant.value = null
    isOfflineMode.value = false
    if (typeof window !== 'undefined') {
      localStorage.removeItem(STORAGE_KEY)
      localStorage.removeItem(OFFLINE_MODE_KEY)
    }
    await navigateTo('/login')
  }

  return {
    accessToken,
    refreshToken,
    user,
    tenant,
    isOfflineMode,
    isAuthenticated,
    initAuth,
    login,
    registerFarm,
    refreshAccessToken,
    authedFetch,
    fetchMe,
    enterOfflineMode,
    clearOfflineMode,
    getAuthHeaders,
    logout,
  }
}
