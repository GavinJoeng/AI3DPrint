import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import { userAPI } from '@/services/api'
import { toast } from 'vue3-toastify'

export interface User {
  id: number
  username: string
  email?: string
  phone?: string
  is_guest?: boolean
  is_admin: boolean
  created_at: string
  updated_at: string
}

export const useUserStore = defineStore('user', () => {
  const user = ref<User | null>(null)
  const token = ref<string | null>(null)
  const loading = ref(false)

  const isAuthenticated = computed(() => !!token.value)
  const isAdmin = computed(() => user.value?.is_admin || false)

  // 初始化用户状态
  const initAuth = () => {
    const savedToken = localStorage.getItem('token')
    const savedUser = localStorage.getItem('user')
    
    if (savedToken && savedUser) {
      token.value = savedToken
      user.value = JSON.parse(savedUser)
    }
  }

  // 登录
  const login = async (username: string, password: string) => {
    try {
      loading.value = true
      const response = await userAPI.login({ username, password })
      const { user: userData, token: userToken } = response.data
      
      user.value = userData
      token.value = userToken
      
      localStorage.setItem('token', userToken)
      localStorage.setItem('user', JSON.stringify(userData))
      
      toast.success('登录成功！')
      return true
    } catch (error: any) {
      toast.error(error.response?.data?.error || '登录失败')
      return false
    } finally {
      loading.value = false
    }
  }

  // 注册
  const register = async (userData: {
    username: string
    email?: string
    phone?: string
    password: string
  }) => {
    try {
      loading.value = true
      const response = await userAPI.register(userData)
      const { user: newUser, token: userToken } = response.data
      
      user.value = newUser
      token.value = userToken
      
      localStorage.setItem('token', userToken)
      localStorage.setItem('user', JSON.stringify(newUser))
      
      toast.success('注册成功！')
      return true
    } catch (error: any) {
      toast.error(error.response?.data?.error || '注册失败')
      return false
    } finally {
      loading.value = false
    }
  }

  // 游客登录
  const guestLogin = async () => {
    try {
      loading.value = true
      const response = await userAPI.createGuest()
      const { user: guestUser, token: userToken } = response.data
      
      user.value = guestUser
      token.value = userToken
      
      localStorage.setItem('token', userToken)
      localStorage.setItem('user', JSON.stringify(guestUser))
      
      toast.success('游客登录成功！')
      return true
    } catch (error: any) {
      toast.error('游客登录失败')
      return false
    } finally {
      loading.value = false
    }
  }

  // 获取用户资料
  const getProfile = async () => {
    try {
      const response = await userAPI.getProfile()
      user.value = response.data
      localStorage.setItem('user', JSON.stringify(response.data))
    } catch (error: any) {
      console.error('获取用户资料失败:', error)
    }
  }

  // 更新用户资料
  const updateProfile = async (profileData: Partial<User>) => {
    try {
      loading.value = true
      const response = await userAPI.updateProfile(profileData)
      user.value = response.data
      localStorage.setItem('user', JSON.stringify(response.data))
      
      toast.success('资料更新成功！')
      return true
    } catch (error: any) {
      toast.error(error.response?.data?.error || '资料更新失败')
      return false
    } finally {
      loading.value = false
    }
  }

  // 登出
  const logout = () => {
    user.value = null
    token.value = null
    localStorage.removeItem('token')
    localStorage.removeItem('user')
    toast.success('已退出登录')
  }

  // 微信登录
  const wechatLogin = async (code: string) => {
    try {
      loading.value = true
      const response = await userAPI.wechatLogin({ code })
      const { user: wechatUser, token: userToken } = response.data
      
      user.value = wechatUser
      token.value = userToken
      
      localStorage.setItem('token', userToken)
      localStorage.setItem('user', JSON.stringify(wechatUser))
      
      toast.success('微信登录成功！')
      return true
    } catch (error: any) {
      toast.error('微信登录失败')
      return false
    } finally {
      loading.value = false
    }
  }

  // 支付宝登录
  const alipayLogin = async (code: string) => {
    try {
      loading.value = true
      const response = await userAPI.alipayLogin({ code })
      const { user: alipayUser, token: userToken } = response.data
      
      user.value = alipayUser
      token.value = userToken
      
      localStorage.setItem('token', userToken)
      localStorage.setItem('user', JSON.stringify(alipayUser))
      
      toast.success('支付宝登录成功！')
      return true
    } catch (error: any) {
      toast.error('支付宝登录失败')
      return false
    } finally {
      loading.value = false
    }
  }

  return {
    user,
    token,
    loading,
    isAuthenticated,
    isAdmin,
    initAuth,
    login,
    register,
    guestLogin,
    getProfile,
    updateProfile,
    logout,
    wechatLogin,
    alipayLogin,
  }
}) 