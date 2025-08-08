<template>
  <div
    v-if="show"
    class="fixed inset-0 z-50 flex items-center justify-center p-4"
  >
    <!-- 背景遮罩 -->
    <div class="absolute inset-0 bg-black/50 backdrop-blur-sm" @click="closeModal"></div>

    <div @click.stop>
      <!-- 彈窗內容 -->
      <div class="relative w-[440px] bg-gradient-to-br from-primary-500 via-secondary-500 to-accent-500 rounded-2xl shadow-2xl overflow-hidden">
        <!-- 關閉按鈕 -->
        <button
          @click="closeModal"
          class="absolute top-4 right-4 z-[60] p-2 text-white hover:bg-white/20 rounded-lg transition-colors"
        >
          <svg class="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M6 18L18 6M6 6l12 12"></path>
          </svg>
        </button>
      <!-- 背景裝飾 -->
      <div class="absolute inset-0">
        <div class="absolute top-1/4 left-1/4 w-16 h-16 bg-white/10 rounded-full animate-float"></div>
        <div class="absolute top-3/4 right-1/4 w-20 h-20 bg-white/10 rounded-full animate-float" style="animation-delay: 2s;"></div>
        <div class="absolute bottom-1/4 left-1/3 w-12 h-12 bg-white/10 rounded-full animate-float" style="animation-delay: 4s;"></div>
      </div>

      <!-- 標題區域 -->
        <div :class="['relative z-10 p-8 text-center h-[738px] overflow-y-auto']">
        <div class="mb-8">
          <div class="w-20 h-20 bg-white/20 rounded-full flex items-center justify-center mx-auto mb-6 backdrop-blur-sm border border-white/30">
            <svg
              :class="isLogin ? 'w-10 h-10' : 'w-10 h-10'"
              fill="none"
              stroke="currentColor"
              viewBox="0 0 24 24"
              class="text-white"
            >
              <path
                v-if="isLogin"
                stroke-linecap="round"
                stroke-linejoin="round"
                stroke-width="2"
                d="M11 16l-4-4m0 0l4-4m-4 4h14m-5 4v1a3 3 0 01-3 3H6a3 3 0 01-3-3V7a3 3 0 013-3h7a3 3 0 013 3v1"
              ></path>
              <path
                v-else
                stroke-linecap="round"
                stroke-linejoin="round"
                stroke-width="2"
                d="M18 9v3m0 0v3m0-3h3m-3 0h-3m-2-5a4 4 0 11-8 0 4 4 0 018 0zM3 20a6 6 0 0112 0v1H3v-1z"
              ></path>
            </svg>
          </div>
          <h2 class="text-2xl font-bold text-white mb-3">
            {{ isLogin ? '歡迎回來' : '創建帳戶' }}
          </h2>
          <p class="text-white/80">
            {{ isLogin ? '登錄您的帳戶繼續使用AI3D打印服務' : '註冊新帳戶開始您的創意之旅' }}
          </p>
        </div>

        <!-- 切換按鈕 -->
        <div class="mb-8">
          <div class="bg-white/20 backdrop-blur-sm rounded-xl p-1 border border-white/30">
            <div class="flex">
              <button
                @click="isLogin = true"
                :class="[
                  'flex-1 px-4 py-2 rounded-lg font-medium transition-all duration-300',
                  isLogin
                    ? 'bg-white text-primary-600 shadow-lg'
                    : 'text-white hover:bg-white/10'
                ]"
              >
                <div class="flex items-center justify-center space-x-2">
                  <svg class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M11 16l-4-4m0 0l4-4m-4 4h14m-5 4v1a3 3 0 01-3 3H6a3 3 0 01-3-3V7a3 3 0 013-3h7a3 3 0 013 3v1"></path>
                  </svg>
                  <span>登錄</span>
                </div>
              </button>
              <button
                @click="isLogin = false"
                :class="[
                  'flex-1 px-4 py-2 rounded-lg font-medium transition-all duration-300',
                  !isLogin
                    ? 'bg-white text-primary-600 shadow-lg'
                    : 'text-white hover:bg-white/10'
                ]"
              >
                <div class="flex items-center justify-center space-x-2">
                  <svg class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M18 9v3m0 0v3m0-3h3m-3 0h-3m-2-5a4 4 0 11-8 0 4 4 0 018 0zM3 20a6 6 0 0112 0v1H3v-1z"></path>
                  </svg>
                  <span>註冊</span>
                </div>
              </button>
            </div>
          </div>
        </div>

        <!-- 登錄表單 -->
        <form
          v-if="isLogin"
          @submit.prevent="handleLogin"
          class="space-y-4"
        >
          <div>
            <input
              v-model="loginData.email"
              type="email"
              placeholder="電子郵箱"
              required
              class="w-full px-4 py-3 bg-white/10 backdrop-blur-sm border border-white/30 rounded-xl text-white placeholder-white/70 focus:outline-none focus:ring-2 focus:ring-white/50 focus:border-transparent transition-all"
            />
          </div>

          <div>
            <input
              v-model="loginData.password"
              type="password"
              placeholder="密碼"
              required
              class="w-full px-4 py-3 bg-white/10 backdrop-blur-sm border border-white/30 rounded-xl text-white placeholder-white/70 focus:outline-none focus:ring-2 focus:ring-white/50 focus:border-transparent transition-all"
            />
          </div>

          <div class="flex items-center justify-between">
            <label class="flex items-center space-x-2 text-white/80">
              <input
                v-model="loginData.remember"
                type="checkbox"
                class="w-4 h-4 text-primary-600 bg-white/10 border-white/30 rounded focus:ring-primary-500 focus:ring-2"
              />
              <span class="text-sm">記住我</span>
            </label>
            <button
              type="button"
              @click="forgotPassword"
              class="text-sm text-white/80 hover:text-white transition-colors"
            >
              忘記密碼？
            </button>
          </div>

          <button
            type="submit"
            :disabled="loading"
            class="w-full bg-white text-primary-600 font-semibold py-3 px-4 rounded-xl hover:bg-gray-100 transition-colors disabled:opacity-50 disabled:cursor-not-allowed"
          >
            <div class="flex items-center justify-center space-x-2">
              <svg v-if="loading" class="w-5 h-5 animate-spin" fill="none" viewBox="0 0 24 24">
                <circle class="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" stroke-width="4"></circle>
                <path class="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"></path>
              </svg>
              <svg v-else class="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M11 16l-4-4m0 0l4-4m-4 4h14m-5 4v1a3 3 0 01-3 3H6a3 3 0 01-3-3V7a3 3 0 013-3h7a3 3 0 013 3v1"></path>
              </svg>
              <span>登錄</span>
            </div>
          </button>
        </form>

        <!-- 註冊表單 -->
        <form
          v-else
          @submit.prevent="handleRegister"
          class="space-y-4"
        >
          <div>
            <input
              v-model="registerData.username"
              type="text"
              placeholder="用戶名"
              required
              class="w-full px-4 py-3 bg-white/10 backdrop-blur-sm border border-white/30 rounded-xl text-white placeholder-white/70 focus:outline-none focus:ring-2 focus:ring-white/50 focus:border-transparent transition-all"
            />
          </div>

          <div>
            <input
              v-model="registerData.email"
              type="email"
              placeholder="電子郵箱"
              required
              class="w-full px-4 py-3 bg-white/10 backdrop-blur-sm border border-white/30 rounded-xl text-white placeholder-white/70 focus:outline-none focus:ring-2 focus:ring-white/50 focus:border-transparent transition-all"
            />
          </div>

          <div>
            <input
              v-model="registerData.password"
              type="password"
              placeholder="密碼"
              required
              class="w-full px-4 py-3 bg-white/10 backdrop-blur-sm border border-white/30 rounded-xl text-white placeholder-white/70 focus:outline-none focus:ring-2 focus:ring-white/50 focus:border-transparent transition-all"
            />
          </div>

          <div>
            <input
              v-model="registerData.confirmPassword"
              type="password"
              placeholder="確認密碼"
              required
              class="w-full px-4 py-3 bg-white/10 backdrop-blur-sm border border-white/30 rounded-xl text-white placeholder-white/70 focus:outline-none focus:ring-2 focus:ring-white/50 focus:border-transparent transition-all"
            />
          </div>

          <label class="flex items-start space-x-2 text-white/80">
            <input
              v-model="registerData.agree"
              type="checkbox"
              required
              class="w-4 h-4 mt-1 text-primary-600 bg-white/10 border-white/30 rounded focus:ring-primary-500 focus:ring-2"
            />
            <span class="text-sm">我同意服務條款和隱私政策</span>
          </label>

          <button
            type="submit"
            :disabled="loading"
            class="w-full bg-white text-primary-600 font-semibold py-3 px-4 rounded-xl hover:bg-gray-100 transition-colors disabled:opacity-50 disabled:cursor-not-allowed"
          >
            <div class="flex items-center justify-center space-x-2">
              <svg v-if="loading" class="w-5 h-5 animate-spin" fill="none" viewBox="0 0 24 24">
                <circle class="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" stroke-width="4"></circle>
                <path class="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"></path>
              </svg>
              <svg v-else class="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M18 9v3m0 0v3m0-3h3m-3 0h-3m-2-5a4 4 0 11-8 0 4 4 0 018 0zM3 20a6 6 0 0112 0v1H3v-1z"></path>
              </svg>
              <span>註冊</span>
            </div>
          </button>
        </form>

        <!-- 社交登錄 -->
        <div class="mt-6">
          <div class="relative">
            <div class="absolute inset-0 flex items-center">
              <div class="w-full border-t border-white/30"></div>
            </div>
            <div class="relative flex justify-center text-sm">
              <span class="px-2 bg-transparent text-white/80">或使用</span>
            </div>
          </div>

          <div class="mt-4 space-y-3">
            <!-- 游客登录按钮 -->
            <button
              @click="guestLogin"
              :disabled="loading"
              class="w-full flex items-center justify-center space-x-2 px-4 py-3 bg-gradient-to-r from-blue-500 to-purple-600 backdrop-blur-sm border border-white/30 rounded-xl text-white hover:from-blue-600 hover:to-purple-700 transition-all duration-300 disabled:opacity-50 disabled:cursor-not-allowed"
            >
              <svg class="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M16 7a4 4 0 11-8 0 4 4 0 018 0zM12 14a7 7 0 00-7 7h14a7 7 0 00-7-7z"></path>
              </svg>
              <span>游客登录</span>
            </button>

            <button
              @click="socialLogin('google')"
              class="w-full flex items-center justify-center space-x-2 px-4 py-3 bg-white/10 backdrop-blur-sm border border-white/30 rounded-xl text-white hover:bg-white/20 transition-colors"
            >
              <svg class="w-5 h-5" viewBox="0 0 24 24">
                <path fill="currentColor" d="M22.56 12.25c0-.78-.07-1.53-.2-2.25H12v4.26h5.92c-.26 1.37-1.04 2.53-2.21 3.31v2.77h3.57c2.08-1.92 3.28-4.74 3.28-8.09z"/>
                <path fill="currentColor" d="M12 23c2.97 0 5.46-.98 7.28-2.66l-3.57-2.77c-.98.66-2.23 1.06-3.71 1.06-2.86 0-5.29-1.93-6.16-4.53H2.18v2.84C3.99 20.53 7.7 23 12 23z"/>
                <path fill="currentColor" d="M5.84 14.09c-.22-.66-.35-1.36-.35-2.09s.13-1.43.35-2.09V7.07H2.18C1.43 8.55 1 10.22 1 12s.43 3.45 1.18 4.93l2.85-2.22.81-.62z"/>
                <path fill="currentColor" d="M12 5.38c1.62 0 3.06.56 4.21 1.64l3.15-3.15C17.45 2.09 14.97 1 12 1 7.7 1 3.99 3.47 2.18 7.07l3.66 2.84c.87-2.6 3.3-4.53 6.16-4.53z"/>
              </svg>
              <span>{{ isLogin ? '登錄' : '註冊' }} Google</span>
            </button>

            <button
              @click="socialLogin('github')"
              class="w-full flex items-center justify-center space-x-2 px-4 py-3 bg-white/10 backdrop-blur-sm border border-white/30 rounded-xl text-white hover:bg-white/20 transition-colors"
            >
              <svg class="w-5 h-5" fill="currentColor" viewBox="0 0 24 24">
                <path d="M12 0c-6.626 0-12 5.373-12 12 0 5.302 3.438 9.8 8.207 11.387.599.111.793-.261.793-.577v-2.234c-3.338.726-4.033-1.416-4.033-1.416-.546-1.387-1.333-1.756-1.333-1.756-1.089-.745.083-.729.083-.729 1.205.084 1.839 1.237 1.839 1.237 1.07 1.834 2.807 1.304 3.492.997.107-.775.418-1.305.762-1.604-2.665-.305-5.467-1.334-5.467-5.931 0-1.311.469-2.381 1.236-3.221-.124-.303-.535-1.524.117-3.176 0 0 1.008-.322 3.301 1.23.957-.266 1.983-.399 3.003-.404 1.02.005 2.047.138 3.006.404 2.291-1.552 3.297-1.23 3.297-1.23.653 1.653.242 2.874.118 3.176.77.84 1.235 1.911 1.235 3.221 0 4.609-2.807 5.624-5.479 5.921.43.372.823 1.102.823 2.222v3.293c0 .319.192.694.801.576 4.765-1.589 8.199-6.086 8.199-11.386 0-6.627-5.373-12-12-12z"/>
              </svg>
              <span>{{ isLogin ? '登錄' : '註冊' }} GitHub</span>
            </button>
          </div>
        </div>

        <!-- 游客登录说明 -->
        <div class="mt-4 text-center">
          <p class="text-xs text-white/60">
            游客登录可以体验基本功能，但部分高级功能需要注册账户
          </p>
        </div>
      </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, computed } from 'vue'
import { useUserStore } from '@/stores/user'
import { toast } from 'vue3-toastify'
import { globalState, hideAuthModal } from '@/utils/eventBus'

interface Props {
  modelValue: boolean
}

interface Emits {
  (e: 'update:modelValue', value: boolean): void
}

const props = defineProps<Props>()
const emit = defineEmits<Emits>()

const userStore = useUserStore()
const loading = ref(false)
const isLogin = ref(true)

const show = computed({
  get: () => props.modelValue || globalState.value.showAuthModal,
  set: (value) => {
    emit('update:modelValue', value)
    globalState.value.showAuthModal = value
    if (!value) hideAuthModal()
  }
})

// 表單數據
const loginData = ref({
  email: '',
  password: '',
  remember: false
})

const registerData = ref({
  username: '',
  email: '',
  password: '',
  confirmPassword: '',
  agree: false
})

// 方法
const closeModal = () => {
  emit('update:modelValue', false)
  globalState.value.showAuthModal = false
  resetForms()
}

const resetForms = () => {
  loginData.value = {
    email: '',
    password: '',
    remember: false
  }
  registerData.value = {
    username: '',
    email: '',
    password: '',
    confirmPassword: '',
    agree: false
  }
}

const handleLogin = async () => {
  loading.value = true
  try {
    const success = await userStore.login(loginData.value.email, loginData.value.password)
    if (success) {
      closeModal()
    }
  } catch (error) {
    toast.error('登錄失敗，請檢查您的憑證')
  } finally {
    loading.value = false
  }
}

const handleRegister = async () => {
  loading.value = true
  try {
    const success = await userStore.register({
      username: registerData.value.username,
      email: registerData.value.email,
      password: registerData.value.password
    })
    if (success) {
      closeModal()
    }
  } catch (error) {
    toast.error('註冊失敗，請稍後再試')
  } finally {
    loading.value = false
  }
}

const forgotPassword = () => {
  toast.info('密碼重置功能即將推出')
}

const guestLogin = async () => {
  loading.value = true
  try {
    const success = await userStore.guestLogin()
    if (success) {
      closeModal()
    }
  } catch (error) {
    toast.error('游客登录失败，请稍后再试')
  } finally {
    loading.value = false
  }
}

const socialLogin = (provider: string) => {
  toast.info(`${provider} 登錄功能即將推出`)
}
</script>

<style scoped>
/* 自定義動畫 */
@keyframes float {
  0%, 100% {
    transform: translateY(0px) rotate(0deg);
  }
  50% {
    transform: translateY(-15px) rotate(180deg);
  }
}

.animate-float {
  animation: float 6s ease-in-out infinite;
}
</style>

