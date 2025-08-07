<template>
  <div class="register-container">
    <div class="register-background">
      <div class="background-overlay"></div>
    </div>
    
    <v-container class="register-content">
      <v-row justify="center" align="center" class="fill-height">
        <v-col cols="12" sm="8" md="6" lg="4">
          <v-card class="register-card" elevation="12">
            <div class="register-header">
              <v-icon size="64" color="white" class="mb-4">mdi-account-plus</v-icon>
              <h1 class="text-h3 font-weight-bold text-white mb-2">创建账户</h1>
              <p class="text-h6 text-white">加入AI3D打印服务</p>
            </div>
            
            <v-card-text class="pa-8">
              <v-form @submit.prevent="handleRegister" ref="form">
                <v-text-field
                  v-model="form.username"
                  label="用户名"
                  prepend-icon="mdi-account"
                  variant="outlined"
                  :rules="[rules.required, rules.username]"
                  class="mb-4"
                ></v-text-field>
                
                <v-text-field
                  v-model="form.email"
                  label="邮箱"
                  type="email"
                  prepend-icon="mdi-email"
                  variant="outlined"
                  :rules="[rules.required, rules.email]"
                  class="mb-4"
                ></v-text-field>
                
                <v-text-field
                  v-model="form.phone"
                  label="手机号"
                  prepend-icon="mdi-phone"
                  variant="outlined"
                  :rules="[rules.required, rules.phone]"
                  class="mb-4"
                ></v-text-field>
                
                <v-text-field
                  v-model="form.password"
                  label="密码"
                  type="password"
                  prepend-icon="mdi-lock"
                  variant="outlined"
                  :rules="[rules.required, rules.minLength]"
                  class="mb-4"
                ></v-text-field>
                
                <v-text-field
                  v-model="form.confirmPassword"
                  label="确认密码"
                  type="password"
                  prepend-icon="mdi-lock-check"
                  variant="outlined"
                  :rules="[rules.required, rules.confirmPassword]"
                  class="mb-6"
                ></v-text-field>
                
                <v-checkbox
                  v-model="form.agreeTerms"
                  label="我同意服务条款和隐私政策"
                  :rules="[rules.agreeTerms]"
                  class="mb-6"
                ></v-checkbox>
                
                <v-btn
                  type="submit"
                  color="primary"
                  size="large"
                  block
                  :loading="loading"
                  prepend-icon="mdi-account-plus"
                  class="mb-4"
                >
                  {{ loading ? '注册中...' : '注册' }}
                </v-btn>
                
                <div class="text-center">
                  <p class="text-body-2 text-medium-emphasis mb-2">
                    已有账户？
                  </p>
                  <v-btn
                    variant="text"
                    color="primary"
                    @click="router.push('/login')"
                    prepend-icon="mdi-login"
                  >
                    立即登录
                  </v-btn>
                </div>
              </v-form>
            </v-card-text>
          </v-card>
        </v-col>
      </v-row>
    </v-container>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive } from 'vue'
import { useRouter } from 'vue-router'
import { useUserStore } from '@/stores/user'
import { toast } from 'vue3-toastify'

const router = useRouter()
const userStore = useUserStore()

const form = reactive({
  username: '',
  email: '',
  phone: '',
  password: '',
  confirmPassword: '',
  agreeTerms: false
})

const loading = ref(false)

const rules = {
  required: (value: string) => !!value || '此字段为必填项',
  username: (value: string) => {
    if (!value) return true
    return value.length >= 3 || '用户名至少需要3个字符'
  },
  email: (value: string) => {
    if (!value) return true
    const emailRegex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/
    return emailRegex.test(value) || '请输入有效的邮箱地址'
  },
  phone: (value: string) => {
    if (!value) return true
    const phoneRegex = /^1[3-9]\d{9}$/
    return phoneRegex.test(value) || '请输入有效的手机号码'
  },
  minLength: (value: string) => value.length >= 6 || '密码至少需要6个字符',
  confirmPassword: (value: string) => {
    if (!value) return true
    return value === form.password || '两次输入的密码不一致'
  },
  agreeTerms: (value: boolean) => value || '请同意服务条款和隐私政策'
}

const handleRegister = async () => {
  loading.value = true
  try {
    await userStore.register({
      username: form.username,
      email: form.email,
      phone: form.phone,
      password: form.password
    })
    toast.success('注册成功！')
    router.push('/upload')
  } catch (error) {
    console.error('Registration failed:', error)
    toast.error('注册失败，请重试')
  } finally {
    loading.value = false
  }
}
</script>

<style scoped>
.register-container {
  min-height: 100vh;
  position: relative;
  display: flex;
  align-items: center;
  justify-content: center;
}

.register-background {
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  z-index: -2;
}

.background-overlay {
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: url('https://images.unsplash.com/photo-1518709268805-4e9042af2176?ixlib=rb-4.0.3&ixid=M3wxMjA3fDB8MHxwaG90by1wYWdlfHx8fGVufDB8fHx8fA%3D%3D&auto=format&fit=crop&w=1920&q=80') center/cover;
  opacity: 0.1;
  z-index: -1;
}

.register-content {
  position: relative;
  z-index: 1;
}

.register-card {
  border-radius: 20px;
  overflow: hidden;
  backdrop-filter: blur(10px);
  background: rgba(255, 255, 255, 0.95);
}

.register-header {
  background: linear-gradient(135deg, #4CAF50, #2E7D32);
  color: white;
  padding: 2rem;
  text-align: center;
}

.register-card .v-card-text {
  background: white;
}

/* Responsive adjustments */
@media (max-width: 768px) {
  .register-header {
    padding: 1.5rem;
  }
  
  .register-card .v-card-text {
    padding: 1.5rem;
  }
}
</style> 