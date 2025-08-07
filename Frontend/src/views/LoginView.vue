<template>
  <!-- 頁面背景與版心設定：整頁背景與居中對齊 -->
  <div class="min-h-screen bg-gradient-to-br from-primary-500 via-secondary-500 to-purple-600 flex items-center justify-center p-4">
    <div class="w-full max-w-md">
      <!-- 登入卡片容器 -->
      <div class="card p-8 text-center">
        <!-- 頭部區塊：LOGO圖示與歡迎語 -->
        <div class="mb-8">
          <div class="w-16 h-16 bg-gradient-to-br from-primary-500 to-secondary-500 rounded-full flex items-center justify-center mx-auto mb-4">
            <svg class="w-8 h-8 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 15v2m-6 4h12a2 2 0 002-2v-6a2 2 0 00-2-2H6a2 2 0 00-2 2v6a2 2 0 002 2zm10-10V7a4 4 0 00-8 0v4h8z"></path>
            </svg>
          </div>
          <h1 class="text-2xl font-bold text-gray-800 mb-2">欢迎回来</h1>
          <p class="text-gray-600">登录您的AI3D打印账户</p>
        </div>

        <!-- 登入表單容器 -->
        <form @submit.prevent="handleLogin" class="space-y-6">
          <!-- 使用者名稱輸入欄 -->
          <div>
            <label for="username" class="block text-sm font-medium text-gray-700 mb-2 text-left">
              用户名
            </label>
            <!-- 使用者名稱輸入欄，綁定 form.username，作為登入帳號 -->
            <input
              id="username"
              v-model="form.username"
              type="text"
              required
              class="input-field"
              placeholder="请输入用户名"
            />
          </div>

          <!-- 密碼輸入欄 -->
          <div>
            <label for="password" class="block text-sm font-medium text-gray-700 mb-2 text-left">
              密码
            </label>
            <input
              id="password"
              v-model="form.password"
              type="password"
              required
              class="input-field"
              placeholder="请输入密码"
            />
          </div>

          <!-- 記住我選項與忘記密碼連結 -->
          <div class="flex items-center justify-between">
            <label class="flex items-center">
              <input
                v-model="form.remember"
                type="checkbox"
                class="w-4 h-4 text-primary-600 border-gray-300 rounded focus:ring-primary-500"
              />
              <span class="ml-2 text-sm text-gray-600">记住我</span>
            </label>
            <a href="#" class="text-sm text-primary-600 hover:text-primary-500">
              忘记密码？
            </a>
          </div>

          <!-- 登入按鈕 -->
          <button
            type="submit"
            :disabled="loading"
            class="w-full btn-primary py-3 text-lg disabled:opacity-50 disabled:cursor-not-allowed"
          >
            <!-- 按鈕內的載入動畫 -->
            <div v-if="loading" class="loading-spinner w-5 h-5 mr-2 inline"></div>
            <span v-else>
              <svg class="w-5 h-5 mr-2 inline" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M11 16l-4-4m0 0l4-4m-4 4h14m-5 4v1a3 3 0 01-3 3H6a3 3 0 01-3-3V7a3 3 0 013-3h7a3 3 0 013 3v1"></path>
              </svg>
            </span>
            {{ loading ? '登录中...' : '登录' }}
          </button>
        </form>

        <!-- 分隔線 -->
        <div class="my-6 flex items-center">
          <div class="flex-1 border-t border-gray-300"></div>
          <span class="px-4 text-sm text-gray-500">或者</span>
          <div class="flex-1 border-t border-gray-300"></div>
        </div>

        <!-- 游客登入按鈕 -->
        <button
          @click="handleGuestLogin"
          :disabled="loading"
          class="w-full btn-outline py-3 text-lg disabled:opacity-50 disabled:cursor-not-allowed"
        >
          <svg class="w-5 h-5 mr-2 inline" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M16 7a4 4 0 11-8 0 4 4 0 018 0zM12 14a7 7 0 00-7 7h14a7 7 0 00-7-7z"></path>
          </svg>
          游客登录
        </button>

        <!-- 註冊連結區塊 -->
        <div class="mt-6 text-center">
          <span class="text-gray-600">还没有账户？</span>
          <button
            @click="router.push('/register')"
            class="ml-2 text-primary-600 hover:text-primary-500 font-medium"
          >
            立即注册
          </button>
        </div>
      </div>

      <!-- 頁面底部資訊 -->
      <div class="text-center mt-6">
        <p class="text-white text-opacity-80 text-sm">
          © 2024 AI3D打印服务. 保留所有权利.
        </p>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
/**
 * 引入 Vue 相關函式與路由功能
 */
import { ref } from 'vue'
import { useRouter } from 'vue-router'
/**
 * 引入使用者狀態管理
 */
import { useUserStore } from '@/stores/user'
/**
 * 引入通知提示函式庫
 */
import { toast } from 'vue3-toastify'

/**
 * 取得路由實例，用於頁面跳轉
 */
const router = useRouter()
/**
 * 取得使用者狀態管理實例
 */
const userStore = useUserStore()

/**
 * loading 狀態，控制按鈕禁用與載入動畫顯示
 */
const loading = ref(false)
/**
 * 表單資料物件，包含使用者名稱、密碼與記住我選項
 */
const form = ref({
  username: '',
  password: '',
  remember: false
})

/**
 * 處理登入表單提交事件
 */
const handleLogin = async () => {
  // 檢查使用者名稱與密碼是否輸入完整
  if (!form.value.username || !form.value.password) {
    toast.error('请填写完整的登录信息') // 顯示錯誤訊息
    return
  }

  loading.value = true // 設定為載入中狀態，禁用按鈕並顯示載入動畫
  try {
    // 呼叫使用者狀態管理中的登入方法，傳入帳號與密碼
    await userStore.login(form.value.username, form.value.password)
    toast.success('登录成功！') // 登入成功提示
    router.push('/') // 導向首頁
  } catch (error) {
    // 登入失敗時的錯誤處理
    console.error('Login failed:', error)
    toast.error((error as Error).message || '登录失败，请检查用户名和密码') // 顯示錯誤訊息
  } finally {
    loading.value = false // 不論成功或失敗，都取消載入狀態
  }
}

/**
 * 處理遊客登入按鈕點擊事件
 */
const handleGuestLogin = async () => {
  loading.value = true // 設定為載入中狀態
  try {
    // 呼叫使用者狀態管理中的遊客登入方法
    await userStore.guestLogin()
    toast.success('游客登录成功！') // 遊客登入成功提示
    router.push('/') // 導向首頁
  } catch (error) {
    // 遊客登入失敗時的錯誤處理
    console.error('Guest login failed:', error)
    toast.error((error as Error).message || '游客登录失败') // 顯示錯誤訊息
  } finally {
    loading.value = false // 取消載入狀態
  }
}
</script>

<!--
  此區塊為局部樣式，僅作用於本組件
  主要使用 Tailwind CSS 工具類別，故無額外自訂樣式
-->
<style scoped>
/* Tailwind classes are used directly in the template */
/* No specific styles needed for this component */
</style>
