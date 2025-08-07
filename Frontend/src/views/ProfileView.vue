<template>
  <div>
    <v-container class="py-8">
      <v-row>
        <v-col cols="12" class="text-center mb-8">
          <h1 class="text-h3 font-weight-bold mb-4">个人资料</h1>
          <p class="text-h6 text-grey-darken-1">
            管理您的账户信息和设置
          </p>
        </v-col>
      </v-row>

      <v-row justify="center">
        <v-col cols="12" md="8" lg="6">
          <!-- 基本信息 -->
          <v-card class="mb-6" elevation="2">
            <v-card-title class="d-flex align-center">
              <v-icon class="mr-3" color="primary">mdi-account-circle</v-icon>
              基本信息
            </v-card-title>
            <v-card-text>
              <v-form @submit.prevent="updateProfile" ref="profileForm">
                <v-row>
                  <v-col cols="12" sm="6">
                    <v-text-field
                      v-model="profile.username"
                      label="用户名"
                      variant="outlined"
                      :rules="[rules.required, rules.username]"
                      required
                      class="mb-4"
                    ></v-text-field>
                  </v-col>
                  <v-col cols="12" sm="6">
                    <v-text-field
                      v-model="profile.email"
                      label="邮箱"
                      type="email"
                      variant="outlined"
                      :rules="[rules.email]"
                      class="mb-4"
                    ></v-text-field>
                  </v-col>
                  <v-col cols="12" sm="6">
                    <v-text-field
                      v-model="profile.phone"
                      label="手机号"
                      variant="outlined"
                      :rules="[rules.phone]"
                      class="mb-4"
                    ></v-text-field>
                  </v-col>
                  <v-col cols="12" sm="6">
                    <v-text-field
                      :value="userStore.user?.created_at ? formatDate(userStore.user.created_at) : ''"
                      label="注册时间"
                      variant="outlined"
                      readonly
                      class="mb-4"
                    ></v-text-field>
                  </v-col>
                </v-row>

                <v-btn
                  type="submit"
                  color="primary"
                  size="large"
                  block
                  :loading="userStore.loading"
                  :disabled="userStore.loading"
                >
                  <v-icon left>mdi-content-save</v-icon>
                  保存更改
                </v-btn>
              </v-form>
            </v-card-text>
          </v-card>

          <!-- 账户统计 -->
          <v-card class="mb-6" elevation="2">
            <v-card-title class="d-flex align-center">
              <v-icon class="mr-3" color="primary">mdi-chart-line</v-icon>
              账户统计
            </v-card-title>
            <v-card-text>
              <v-row>
                <v-col cols="12" sm="4" class="text-center">
                  <div class="text-h4 font-weight-bold text-primary mb-2">
                    {{ taskStats.total }}
                  </div>
                  <div class="text-body-2 text-grey-darken-1">总任务数</div>
                </v-col>
                <v-col cols="12" sm="4" class="text-center">
                  <div class="text-h4 font-weight-bold text-success mb-2">
                    {{ taskStats.completed }}
                  </div>
                  <div class="text-body-2 text-grey-darken-1">已完成</div>
                </v-col>
                <v-col cols="12" sm="4" class="text-center">
                  <div class="text-h4 font-weight-bold text-warning mb-2">
                    {{ taskStats.pending }}
                  </div>
                  <div class="text-body-2 text-grey-darken-1">进行中</div>
                </v-col>
              </v-row>
            </v-card-text>
          </v-card>

          <!-- 账户设置 -->
          <v-card class="mb-6" elevation="2">
            <v-card-title class="d-flex align-center">
              <v-icon class="mr-3" color="primary">mdi-cog</v-icon>
              账户设置
            </v-card-title>
            <v-card-text>
              <v-list>
                <v-list-item @click="showChangePasswordDialog = true">
                  <template v-slot:prepend>
                    <v-icon color="primary">mdi-lock</v-icon>
                  </template>
                  <v-list-item-title>修改密码</v-list-item-title>
                  <v-list-item-subtitle>更新您的账户密码</v-list-item-subtitle>
                  <template v-slot:append>
                    <v-icon>mdi-chevron-right</v-icon>
                  </template>
                </v-list-item>

                <v-divider></v-divider>

                <v-list-item @click="showDeleteAccountDialog = true">
                  <template v-slot:prepend>
                    <v-icon color="error">mdi-delete</v-icon>
                  </template>
                  <v-list-item-title class="text-error">删除账户</v-list-item-title>
                  <v-list-item-subtitle>永久删除您的账户和所有数据</v-list-item-subtitle>
                  <template v-slot:append>
                    <v-icon>mdi-chevron-right</v-icon>
                  </template>
                </v-list-item>
              </v-list>
            </v-card-text>
          </v-card>

          <!-- 最近活动 -->
          <v-card elevation="2">
            <v-card-title class="d-flex align-center">
              <v-icon class="mr-3" color="primary">mdi-clock</v-icon>
              最近活动
            </v-card-title>
            <v-card-text>
              <v-list v-if="recentTasks.length > 0">
                <v-list-item
                  v-for="task in recentTasks"
                  :key="task.id"
                  @click="$router.push(`/task/${task.id}`)"
                >
                  <template v-slot:prepend>
                    <v-avatar size="40">
                      <v-img :src="task.photo_url"></v-img>
                    </v-avatar>
                  </template>
                  <v-list-item-title>任务 #{{ task.id }}</v-list-item-title>
                  <v-list-item-subtitle>
                    {{ formatDate(task.created_at) }}
                  </v-list-item-subtitle>
                  <template v-slot:append>
                    <v-chip
                      :color="getStatusColor(task.status)"
                      size="small"
                    >
                      {{ getStatusText(task.status) }}
                    </v-chip>
                  </template>
                </v-list-item>
              </v-list>
              <div v-else class="text-center py-8">
                <v-icon size="48" color="grey-lighten-1" class="mb-4">mdi-clock</v-icon>
                <p class="text-grey-darken-1">暂无活动记录</p>
              </div>
            </v-card-text>
          </v-card>
        </v-col>
      </v-row>
    </v-container>

    <!-- 修改密码对话框 -->
    <v-dialog v-model="showChangePasswordDialog" max-width="400">
      <v-card>
        <v-card-title>修改密码</v-card-title>
        <v-card-text>
          <v-form @submit.prevent="changePassword" ref="passwordForm">
            <v-text-field
              v-model="passwordForm.currentPassword"
              label="当前密码"
              type="password"
              variant="outlined"
              :rules="[rules.required]"
              required
              class="mb-4"
            ></v-text-field>

            <v-text-field
              v-model="passwordForm.newPassword"
              label="新密码"
              type="password"
              variant="outlined"
              :rules="[rules.required, rules.minLength, rules.password]"
              required
              class="mb-4"
            ></v-text-field>

            <v-text-field
              v-model="passwordForm.confirmPassword"
              label="确认新密码"
              type="password"
              variant="outlined"
              :rules="[rules.required, rules.confirmPassword]"
              required
              class="mb-4"
            ></v-text-field>
          </v-form>
        </v-card-text>
        <v-card-actions>
          <v-spacer></v-spacer>
          <v-btn
            variant="outlined"
            @click="showChangePasswordDialog = false"
          >
            取消
          </v-btn>
          <v-btn
            color="primary"
            @click="changePassword"
            :loading="changingPassword"
          >
            确认修改
          </v-btn>
        </v-card-actions>
      </v-card>
    </v-dialog>

    <!-- 删除账户对话框 -->
    <v-dialog v-model="showDeleteAccountDialog" max-width="400">
      <v-card>
        <v-card-title class="text-error">
          <v-icon left>mdi-alert</v-icon>
          删除账户
        </v-card-title>
        <v-card-text>
          <p class="text-body-1 mb-4">
            此操作将永久删除您的账户和所有相关数据，无法恢复。
          </p>
          <v-text-field
            v-model="deleteConfirm"
            label="请输入 'DELETE' 确认删除"
            variant="outlined"
            required
          ></v-text-field>
        </v-card-text>
        <v-card-actions>
          <v-spacer></v-spacer>
          <v-btn
            variant="outlined"
            @click="showDeleteAccountDialog = false"
          >
            取消
          </v-btn>
          <v-btn
            color="error"
            @click="deleteAccount"
            :disabled="deleteConfirm !== 'DELETE'"
            :loading="deletingAccount"
          >
            确认删除
          </v-btn>
        </v-card-actions>
      </v-card>
    </v-dialog>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, computed, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { useUserStore } from '@/stores/user'
import { useTaskStore } from '@/stores/task'

const router = useRouter()
const userStore = useUserStore()
const taskStore = useTaskStore()

const profileForm = ref()
const passwordForm = ref()
const showChangePasswordDialog = ref(false)
const showDeleteAccountDialog = ref(false)
const changingPassword = ref(false)
const deletingAccount = ref(false)
const deleteConfirm = ref('')

// 表单数据
const profile = reactive({
  username: userStore.user?.username || '',
  email: userStore.user?.email || '',
  phone: userStore.user?.phone || ''
})

const passwordFormData = reactive({
  currentPassword: '',
  newPassword: '',
  confirmPassword: ''
})

// 验证规则
const rules = {
  required: (value: string) => !!value || '此字段为必填项',
  username: (value: string) => {
    if (!value) return true
    const pattern = /^[a-zA-Z0-9_]{3,20}$/
    return pattern.test(value) || '用户名只能包含字母、数字和下划线，长度3-20位'
  },
  email: (value: string) => {
    if (!value) return true
    const pattern = /^[^\s@]+@[^\s@]+\.[^\s@]+$/
    return pattern.test(value) || '请输入有效的邮箱地址'
  },
  phone: (value: string) => {
    if (!value) return true
    const pattern = /^1[3-9]\d{9}$/
    return pattern.test(value) || '请输入有效的手机号码'
  },
  minLength: (value: string) => value.length >= 6 || '密码至少需要6个字符',
  password: (value: string) => {
    if (!value) return true
    const pattern = /^(?=.*[a-z])(?=.*[A-Z])(?=.*\d)[a-zA-Z\d@$!%*?&]{6,}$/
    return pattern.test(value) || '密码必须包含大小写字母和数字'
  },
  confirmPassword: (value: string) => {
    if (!value) return true
    return value === passwordFormData.confirmPassword || '两次输入的密码不一致'
  }
}

// 任务统计
const taskStats = computed(() => ({
  total: taskStore.tasks.length,
  completed: taskStore.completedTasks.length,
  pending: taskStore.pendingTasks.length + taskStore.processingTasks.length
}))

// 最近任务
const recentTasks = computed(() => {
  return taskStore.tasks.slice(0, 5)
})

// 更新资料
const updateProfile = async () => {
  const { valid } = await profileForm.value.validate()
  
  if (valid) {
    const success = await userStore.updateProfile({
      username: profile.username,
      email: profile.email,
      phone: profile.phone
    })
    
    if (success) {
      // 更新本地表单数据
      profile.username = userStore.user?.username || ''
      profile.email = userStore.user?.email || ''
      profile.phone = userStore.user?.phone || ''
    }
  }
}

// 修改密码
const changePassword = async () => {
  const { valid } = await passwordForm.value.validate()
  
  if (valid) {
    try {
      changingPassword.value = true
      // 这里需要调用修改密码的API
      // await userStore.changePassword(passwordFormData.currentPassword, passwordFormData.newPassword)
      showChangePasswordDialog.value = false
      // 重置表单
      passwordFormData.currentPassword = ''
      passwordFormData.newPassword = ''
      passwordFormData.confirmPassword = ''
    } catch (error) {
      console.error('修改密码失败:', error)
    } finally {
      changingPassword.value = false
    }
  }
}

// 删除账户
const deleteAccount = async () => {
  if (deleteConfirm.value !== 'DELETE') return
  
  try {
    deletingAccount.value = true
    // 这里需要调用删除账户的API
    // await userStore.deleteAccount()
    userStore.logout()
    router.push('/')
  } catch (error) {
    console.error('删除账户失败:', error)
  } finally {
    deletingAccount.value = false
    showDeleteAccountDialog.value = false
    deleteConfirm.value = ''
  }
}

// 获取状态颜色
const getStatusColor = (status: string) => {
  const colors = {
    pending: 'warning',
    processing: 'info',
    completed: 'success',
    failed: 'error'
  }
  return colors[status as keyof typeof colors] || 'grey'
}

// 获取状态文本
const getStatusText = (status: string) => {
  const texts = {
    pending: '等待中',
    processing: '处理中',
    completed: '已完成',
    failed: '失败'
  }
  return texts[status as keyof typeof texts] || status
}

// 格式化日期
const formatDate = (dateString: string) => {
  return new Date(dateString).toLocaleString('zh-CN')
}

// 初始化
onMounted(async () => {
  // 初始化表单数据
  profile.username = userStore.user?.username || ''
  profile.email = userStore.user?.email || ''
  profile.phone = userStore.user?.phone || ''
  
  // 获取任务列表
  await taskStore.fetchTasks({ limit: 50 })
})
</script> 