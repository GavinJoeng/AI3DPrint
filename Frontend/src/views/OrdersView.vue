<template>
  <div>
    <v-container class="py-8">
      <!-- 页面标题 -->
      <v-row>
        <v-col cols="12" class="d-flex justify-space-between align-center mb-6">
          <div>
            <h1 class="text-h3 font-weight-bold mb-2">我的订单</h1>
            <p class="text-h6 text-grey-darken-1">
              管理您的3D打印订单
            </p>
          </div>
        </v-col>
      </v-row>

      <!-- 订单统计 -->
      <v-row class="mb-8">
        <v-col cols="12" sm="6" md="3">
          <v-card class="text-center pa-4" color="primary" dark>
            <v-icon size="48" class="mb-2">mdi-shopping</v-icon>
            <div class="text-h4 font-weight-bold">{{ orders.length }}</div>
            <div class="text-body-1">总订单数</div>
          </v-card>
        </v-col>
        <v-col cols="12" sm="6" md="3">
          <v-card class="text-center pa-4" color="success" dark>
            <v-icon size="48" class="mb-2">mdi-check-circle</v-icon>
            <div class="text-h4 font-weight-bold">{{ completedOrders.length }}</div>
            <div class="text-body-1">已完成</div>
          </v-card>
        </v-col>
        <v-col cols="12" sm="6" md="3">
          <v-card class="text-center pa-4" color="warning" dark>
            <v-icon size="48" class="mb-2">mdi-clock</v-icon>
            <div class="text-h4 font-weight-bold">{{ pendingOrders.length }}</div>
            <div class="text-body-1">处理中</div>
          </v-card>
        </v-col>
        <v-col cols="12" sm="6" md="3">
          <v-card class="text-center pa-4" color="info" dark>
            <v-icon size="48" class="mb-2">mdi-currency-cny</v-icon>
            <div class="text-h4 font-weight-bold">¥{{ totalAmount }}</div>
            <div class="text-body-1">总金额</div>
          </v-card>
        </v-col>
      </v-row>

      <!-- 订单列表 -->
      <v-row>
        <v-col cols="12">
          <v-card elevation="2">
            <v-card-title class="d-flex justify-space-between align-center">
              <span>订单列表</span>
              <v-text-field
                v-model="searchQuery"
                label="搜索订单"
                prepend-inner-icon="mdi-magnify"
                variant="outlined"
                density="compact"
                style="max-width: 300px;"
                clearable
              ></v-text-field>
            </v-card-title>
            <v-card-text>
              <v-data-table
                :headers="headers"
                :items="filteredOrders"
                :loading="loading"
                class="elevation-1"
              >
                <template v-slot:item.order_id="{ item }">
                  <span class="font-weight-bold">#{{ item.order_id }}</span>
                </template>
                
                <template v-slot:item.task_id="{ item }">
                  <v-btn
                    variant="text"
                    color="primary"
                    @click="$router.push(`/task/${item.task_id}`)"
                  >
                    查看任务
                  </v-btn>
                </template>
                
                <template v-slot:item.status="{ item }">
                  <v-chip
                    :color="getOrderStatusColor(item.status)"
                    size="small"
                  >
                    {{ getOrderStatusText(item.status) }}
                  </v-chip>
                </template>
                
                <template v-slot:item.amount="{ item }">
                  <span class="font-weight-bold">¥{{ item.amount }}</span>
                </template>
                
                <template v-slot:item.created_at="{ item }">
                  {{ formatDate(item.created_at) }}
                </template>
                
                <template v-slot:item.actions="{ item }">
                  <v-menu>
                    <template v-slot:activator="{ props }">
                      <v-btn
                        icon="mdi-dots-vertical"
                        size="small"
                        variant="text"
                        v-bind="props"
                      ></v-btn>
                    </template>
                    <v-list>
                      <v-list-item @click="viewOrder(item.order_id)">
                        <v-list-item-title>
                          <v-icon left>mdi-eye</v-icon>
                          查看详情
                        </v-list-item-title>
                      </v-list-item>
                      <v-list-item @click="downloadInvoice(item.order_id)" v-if="item.status === 'completed'">
                        <v-list-item-title>
                          <v-icon left>mdi-download</v-icon>
                          下载发票
                        </v-list-item-title>
                      </v-list-item>
                      <v-list-item @click="cancelOrder(item.order_id)" v-if="['pending', 'processing'].includes(item.status)">
                        <v-list-item-title>
                          <v-icon left>mdi-cancel</v-icon>
                          取消订单
                        </v-list-item-title>
                      </v-list-item>
                    </v-list>
                  </v-menu>
                </template>
              </v-data-table>
            </v-card-text>
          </v-card>
        </v-col>
      </v-row>
    </v-container>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted } from 'vue'
import { useRouter } from 'vue-router'

const router = useRouter()
const loading = ref(false)
const searchQuery = ref('')

// 模拟订单数据
const orders = ref([
  {
    order_id: 1001,
    task_id: 1,
    status: 'completed',
    amount: 299.00,
    created_at: '2024-01-15T10:30:00Z',
    description: '3D打印模型 - 小雕像'
  },
  {
    order_id: 1002,
    task_id: 2,
    status: 'processing',
    amount: 199.00,
    created_at: '2024-01-16T14:20:00Z',
    description: '3D打印模型 - 装饰品'
  },
  {
    order_id: 1003,
    task_id: 3,
    status: 'pending',
    amount: 399.00,
    created_at: '2024-01-17T09:15:00Z',
    description: '3D打印模型 - 玩具'
  }
])

// 表格头部
const headers = [
  { title: '订单号', key: 'order_id', sortable: true },
  { title: '任务', key: 'task_id', sortable: false },
  { title: '描述', key: 'description', sortable: false },
  { title: '状态', key: 'status', sortable: true },
  { title: '金额', key: 'amount', sortable: true },
  { title: '创建时间', key: 'created_at', sortable: true },
  { title: '操作', key: 'actions', sortable: false }
]

// 筛选后的订单
const filteredOrders = computed(() => {
  if (!searchQuery.value) return orders.value
  
  const query = searchQuery.value.toLowerCase()
  return orders.value.filter(order => 
    order.order_id.toString().includes(query) ||
    order.description.toLowerCase().includes(query)
  )
})

// 订单统计
const completedOrders = computed(() => 
  orders.value.filter(order => order.status === 'completed')
)

const pendingOrders = computed(() => 
  orders.value.filter(order => ['pending', 'processing'].includes(order.status))
)

const totalAmount = computed(() => 
  orders.value.reduce((sum, order) => sum + order.amount, 0).toFixed(2)
)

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

// 格式化日期
const formatDate = (dateString: string) => {
  return new Date(dateString).toLocaleString('zh-CN')
}

// 查看订单
const viewOrder = (orderId: number) => {
  // 这里可以跳转到订单详情页面
  console.log('查看订单:', orderId)
}

// 下载发票
const downloadInvoice = (orderId: number) => {
  console.log('下载发票:', orderId)
}

// 取消订单
const cancelOrder = (orderId: number) => {
  console.log('取消订单:', orderId)
}

// 初始化
onMounted(() => {
  // 这里可以加载订单数据
  loading.value = true
  setTimeout(() => {
    loading.value = false
  }, 1000)
})
</script> 