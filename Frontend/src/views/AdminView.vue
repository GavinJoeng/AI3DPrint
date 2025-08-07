<template>
  <div>
    <v-container class="py-8">
      <!-- 页面标题 -->
      <v-row>
        <v-col cols="12" class="mb-6">
          <h1 class="text-h3 font-weight-bold mb-2">管理后台</h1>
          <p class="text-h6 text-grey-darken-1">
            系统管理和数据监控
          </p>
        </v-col>
      </v-row>

      <!-- 统计卡片 -->
      <v-row class="mb-8">
        <v-col cols="12" sm="6" md="3">
          <v-card class="text-center pa-4" color="primary" dark>
            <v-icon size="48" class="mb-2">mdi-account-group</v-icon>
            <div class="text-h4 font-weight-bold">{{ stats.totalUsers }}</div>
            <div class="text-body-1">总用户数</div>
          </v-card>
        </v-col>
        <v-col cols="12" sm="6" md="3">
          <v-card class="text-center pa-4" color="success" dark>
            <v-icon size="48" class="mb-2">mdi-format-list-bulleted</v-icon>
            <div class="text-h4 font-weight-bold">{{ stats.totalTasks }}</div>
            <div class="text-body-1">总任务数</div>
          </v-card>
        </v-col>
        <v-col cols="12" sm="6" md="3">
          <v-card class="text-center pa-4" color="warning" dark>
            <v-icon size="48" class="mb-2">mdi-shopping</v-icon>
            <div class="text-h4 font-weight-bold">{{ stats.totalOrders }}</div>
            <div class="text-body-1">总订单数</div>
          </v-card>
        </v-col>
        <v-col cols="12" sm="6" md="3">
          <v-card class="text-center pa-4" color="info" dark>
            <v-icon size="48" class="mb-2">mdi-currency-cny</v-icon>
            <div class="text-h4 font-weight-bold">¥{{ stats.totalRevenue }}</div>
            <div class="text-body-1">总收入</div>
          </v-card>
        </v-col>
      </v-row>

      <!-- 管理面板 -->
      <v-row>
        <v-col cols="12" lg="8">
          <!-- 系统状态 -->
          <v-card class="mb-6" elevation="2">
            <v-card-title>系统状态</v-card-title>
            <v-card-text>
              <v-row>
                <v-col cols="12" sm="6" md="3" class="text-center">
                  <v-icon size="48" color="success" class="mb-2">mdi-server</v-icon>
                  <div class="text-h6 font-weight-bold text-success">在线</div>
                  <div class="text-caption text-grey-darken-1">服务器状态</div>
                </v-col>
                <v-col cols="12" sm="6" md="3" class="text-center">
                  <v-icon size="48" color="success" class="mb-2">mdi-database</v-icon>
                  <div class="text-h6 font-weight-bold text-success">正常</div>
                  <div class="text-caption text-grey-darken-1">数据库状态</div>
                </v-col>
                <v-col cols="12" sm="6" md="3" class="text-center">
                  <v-icon size="48" color="success" class="mb-2">mdi-printer-3d</v-icon>
                  <div class="text-h6 font-weight-bold text-success">可用</div>
                  <div class="text-caption text-grey-darken-1">打印机状态</div>
                </v-col>
                <v-col cols="12" sm="6" md="3" class="text-center">
                  <v-icon size="48" color="success" class="mb-2">mdi-brain</v-icon>
                  <div class="text-h6 font-weight-bold text-success">运行中</div>
                  <div class="text-caption text-grey-darken-1">AI服务状态</div>
                </v-col>
              </v-row>
            </v-card-text>
          </v-card>

          <!-- 最近活动 -->
          <v-card elevation="2">
            <v-card-title>最近活动</v-card-title>
            <v-card-text>
              <v-list>
                <v-list-item
                  v-for="activity in recentActivities"
                  :key="activity.id"
                >
                  <template v-slot:prepend>
                    <v-avatar :color="activity.color" size="40">
                      <v-icon color="white">{{ activity.icon }}</v-icon>
                    </v-avatar>
                  </template>
                  <v-list-item-title>{{ activity.title }}</v-list-item-title>
                  <v-list-item-subtitle>{{ activity.description }}</v-list-item-subtitle>
                  <template v-slot:append>
                    <span class="text-caption text-grey-darken-1">
                      {{ formatTime(activity.time) }}
                    </span>
                  </template>
                </v-list-item>
              </v-list>
            </v-card-text>
          </v-card>
        </v-col>

        <!-- 侧边栏 -->
        <v-col cols="12" lg="4">
          <!-- 快速操作 -->
          <v-card class="mb-6" elevation="2">
            <v-card-title>快速操作</v-card-title>
            <v-card-text>
              <v-list>
                <v-list-item @click="showUserManagement = true">
                  <template v-slot:prepend>
                    <v-icon color="primary">mdi-account-multiple</v-icon>
                  </template>
                  <v-list-item-title>用户管理</v-list-item-title>
                </v-list-item>
                <v-list-item @click="showTaskManagement = true">
                  <template v-slot:prepend>
                    <v-icon color="primary">mdi-format-list-bulleted</v-icon>
                  </template>
                  <v-list-item-title>任务管理</v-list-item-title>
                </v-list-item>
                <v-list-item @click="showOrderManagement = true">
                  <template v-slot:prepend>
                    <v-icon color="primary">mdi-shopping</v-icon>
                  </template>
                  <v-list-item-title>订单管理</v-list-item-title>
                </v-list-item>
                <v-list-item @click="showSystemSettings = true">
                  <template v-slot:prepend>
                    <v-icon color="primary">mdi-cog</v-icon>
                  </template>
                  <v-list-item-title>系统设置</v-list-item-title>
                </v-list-item>
              </v-list>
            </v-card-text>
          </v-card>

          <!-- 系统信息 -->
          <v-card elevation="2">
            <v-card-title>系统信息</v-card-title>
            <v-card-text>
              <v-list>
                <v-list-item>
                  <template v-slot:prepend>
                    <v-icon color="primary">mdi-information</v-icon>
                  </template>
                  <v-list-item-title>版本</v-list-item-title>
                  <v-list-item-subtitle>v1.0.0</v-list-item-subtitle>
                </v-list-item>
                <v-list-item>
                  <template v-slot:prepend>
                    <v-icon color="primary">mdi-calendar</v-icon>
                  </template>
                  <v-list-item-title>运行时间</v-list-item-title>
                  <v-list-item-subtitle>{{ uptime }}</v-list-item-subtitle>
                </v-list-item>
                <v-list-item>
                  <template v-slot:prepend>
                    <v-icon color="primary">mdi-memory</v-icon>
                  </template>
                  <v-list-item-title>内存使用</v-list-item-title>
                  <v-list-item-subtitle>{{ memoryUsage }}</v-list-item-subtitle>
                </v-list-item>
                <v-list-item>
                  <template v-slot:prepend>
                    <v-icon color="primary">mdi-harddisk</v-icon>
                  </template>
                  <v-list-item-title>磁盘使用</v-list-item-title>
                  <v-list-item-subtitle>{{ diskUsage }}</v-list-item-subtitle>
                </v-list-item>
              </v-list>
            </v-card-text>
          </v-card>
        </v-col>
      </v-row>
    </v-container>

    <!-- 用户管理对话框 -->
    <v-dialog v-model="showUserManagement" max-width="800">
      <v-card>
        <v-card-title>用户管理</v-card-title>
        <v-card-text>
          <v-data-table
            :headers="userHeaders"
            :items="users"
            :loading="loading"
          >
            <template v-slot:item.actions="{ item }">
              <v-btn
                size="small"
                color="primary"
                variant="text"
                @click="editUser(item)"
              >
                编辑
              </v-btn>
              <v-btn
                size="small"
                color="error"
                variant="text"
                @click="deleteUser(item.id)"
              >
                删除
              </v-btn>
            </template>
          </v-data-table>
        </v-card-text>
        <v-card-actions>
          <v-spacer></v-spacer>
          <v-btn @click="showUserManagement = false">关闭</v-btn>
        </v-card-actions>
      </v-card>
    </v-dialog>

    <!-- 任务管理对话框 -->
    <v-dialog v-model="showTaskManagement" max-width="800">
      <v-card>
        <v-card-title>任务管理</v-card-title>
        <v-card-text>
          <v-data-table
            :headers="taskHeaders"
            :items="tasks"
            :loading="loading"
          >
            <template v-slot:item.status="{ item }">
              <v-chip
                :color="getTaskStatusColor(item.status)"
                size="small"
              >
                {{ getTaskStatusText(item.status) }}
              </v-chip>
            </template>
          </v-data-table>
        </v-card-text>
        <v-card-actions>
          <v-spacer></v-spacer>
          <v-btn @click="showTaskManagement = false">关闭</v-btn>
        </v-card-actions>
      </v-card>
    </v-dialog>

    <!-- 订单管理对话框 -->
    <v-dialog v-model="showOrderManagement" max-width="800">
      <v-card>
        <v-card-title>订单管理</v-card-title>
        <v-card-text>
          <v-data-table
            :headers="orderHeaders"
            :items="orders"
            :loading="loading"
          >
            <template v-slot:item.status="{ item }">
              <v-chip
                :color="getOrderStatusColor(item.status)"
                size="small"
              >
                {{ getOrderStatusText(item.status) }}
              </v-chip>
            </template>
          </v-data-table>
        </v-card-text>
        <v-card-actions>
          <v-spacer></v-spacer>
          <v-btn @click="showOrderManagement = false">关闭</v-btn>
        </v-card-actions>
      </v-card>
    </v-dialog>

    <!-- 系统设置对话框 -->
    <v-dialog v-model="showSystemSettings" max-width="600">
      <v-card>
        <v-card-title>系统设置</v-card-title>
        <v-card-text>
          <v-form>
            <v-text-field
              v-model="systemSettings.maxFileSize"
              label="最大文件大小 (MB)"
              type="number"
              variant="outlined"
            ></v-text-field>
            <v-text-field
              v-model="systemSettings.maxTasksPerUser"
              label="每用户最大任务数"
              type="number"
              variant="outlined"
            ></v-text-field>
            <v-switch
              v-model="systemSettings.maintenanceMode"
              label="维护模式"
              color="warning"
            ></v-switch>
          </v-form>
        </v-card-text>
        <v-card-actions>
          <v-spacer></v-spacer>
          <v-btn @click="showSystemSettings = false">取消</v-btn>
          <v-btn color="primary" @click="saveSystemSettings">保存</v-btn>
        </v-card-actions>
      </v-card>
    </v-dialog>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, onMounted } from 'vue'

const loading = ref(false)
const showUserManagement = ref(false)
const showTaskManagement = ref(false)
const showOrderManagement = ref(false)
const showSystemSettings = ref(false)

// 统计数据
const stats = reactive({
  totalUsers: 1250,
  totalTasks: 3420,
  totalOrders: 1890,
  totalRevenue: '125,680.00'
})

// 系统信息
const uptime = ref('15天 8小时 32分钟')
const memoryUsage = ref('68% (2.1GB / 3.0GB)')
const diskUsage = ref('45% (450GB / 1TB)')

// 最近活动
const recentActivities = ref([
  {
    id: 1,
    title: '新用户注册',
    description: '用户 user123 注册了账户',
    time: new Date(Date.now() - 5 * 60 * 1000),
    icon: 'mdi-account-plus',
    color: 'success'
  },
  {
    id: 2,
    title: '任务完成',
    description: '任务 #1234 已完成处理',
    time: new Date(Date.now() - 15 * 60 * 1000),
    icon: 'mdi-check-circle',
    color: 'success'
  },
  {
    id: 3,
    title: '新订单',
    description: '收到新订单 #5678',
    time: new Date(Date.now() - 30 * 60 * 1000),
    icon: 'mdi-shopping',
    color: 'info'
  },
  {
    id: 4,
    title: '系统警告',
    description: '磁盘空间使用率超过80%',
    time: new Date(Date.now() - 60 * 60 * 1000),
    icon: 'mdi-alert',
    color: 'warning'
  }
])

// 用户数据
const users = ref([
  { id: 1, username: 'user1', email: 'user1@example.com', status: 'active' },
  { id: 2, username: 'user2', email: 'user2@example.com', status: 'active' },
  { id: 3, username: 'user3', email: 'user3@example.com', status: 'inactive' }
])

const userHeaders = [
  { title: 'ID', key: 'id' },
  { title: '用户名', key: 'username' },
  { title: '邮箱', key: 'email' },
  { title: '状态', key: 'status' },
  { title: '操作', key: 'actions' }
]

// 任务数据
const tasks = ref([
  { id: 1, user_id: 1, status: 'completed', created_at: '2024-01-15' },
  { id: 2, user_id: 2, status: 'processing', created_at: '2024-01-16' },
  { id: 3, user_id: 3, status: 'pending', created_at: '2024-01-17' }
])

const taskHeaders = [
  { title: 'ID', key: 'id' },
  { title: '用户ID', key: 'user_id' },
  { title: '状态', key: 'status' },
  { title: '创建时间', key: 'created_at' }
]

// 订单数据
const orders = ref([
  { id: 1, user_id: 1, amount: 299.00, status: 'completed' },
  { id: 2, user_id: 2, amount: 199.00, status: 'processing' },
  { id: 3, user_id: 3, amount: 399.00, status: 'pending' }
])

const orderHeaders = [
  { title: 'ID', key: 'id' },
  { title: '用户ID', key: 'user_id' },
  { title: '金额', key: 'amount' },
  { title: '状态', key: 'status' }
]

// 系统设置
const systemSettings = reactive({
  maxFileSize: 10,
  maxTasksPerUser: 50,
  maintenanceMode: false
})

// 获取任务状态颜色
const getTaskStatusColor = (status: string) => {
  const colors = {
    pending: 'warning',
    processing: 'info',
    completed: 'success',
    failed: 'error'
  }
  return colors[status as keyof typeof colors] || 'grey'
}

// 获取任务状态文本
const getTaskStatusText = (status: string) => {
  const texts = {
    pending: '等待中',
    processing: '处理中',
    completed: '已完成',
    failed: '失败'
  }
  return texts[status as keyof typeof texts] || status
}

// 获取订单状态颜色
const getOrderStatusColor = (status: string) => {
  const colors = {
    pending: 'warning',
    processing: 'info',
    completed: 'success',
    cancelled: 'error'
  }
  return colors[status as keyof typeof colors] || 'grey'
}

// 获取订单状态文本
const getOrderStatusText = (status: string) => {
  const texts = {
    pending: '待处理',
    processing: '处理中',
    completed: '已完成',
    cancelled: '已取消'
  }
  return texts[status as keyof typeof texts] || status
}

// 格式化时间
const formatTime = (time: Date) => {
  const now = new Date()
  const diff = now.getTime() - time.getTime()
  const minutes = Math.floor(diff / (1000 * 60))
  const hours = Math.floor(diff / (1000 * 60 * 60))
  const days = Math.floor(diff / (1000 * 60 * 60 * 24))

  if (days > 0) return `${days}天前`
  if (hours > 0) return `${hours}小时前`
  if (minutes > 0) return `${minutes}分钟前`
  return '刚刚'
}

// 编辑用户
const editUser = (user: any) => {
  console.log('编辑用户:', user)
}

// 删除用户
const deleteUser = (userId: number) => {
  console.log('删除用户:', userId)
}

// 保存系统设置
const saveSystemSettings = () => {
  console.log('保存系统设置:', systemSettings)
  showSystemSettings.value = false
}

// 初始化
onMounted(() => {
  // 这里可以加载管理数据
})
</script> 