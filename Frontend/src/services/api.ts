import axios from 'axios'

// 创建axios实例
const api = axios.create({
  baseURL: 'http://localhost:5001/api',
  timeout: 10000,
  withCredentials: true,
  headers: {
    'Content-Type': 'application/json',
  },
})

// 请求拦截器
api.interceptors.request.use(
  (config) => {
    const token = localStorage.getItem('token')
    if (token) {
      config.headers.Authorization = `Bearer ${token}`
    }
    return config
  },
  (error) => {
    return Promise.reject(error)
  }
)

// 响应拦截器
api.interceptors.response.use(
  (response) => {
    return response
  },
  (error) => {
    if (error.response?.status === 401) {
      localStorage.removeItem('token')
      localStorage.removeItem('user')
      window.location.href = '/login'
    }
    return Promise.reject(error)
  }
)

// 用户相关API
export const userAPI = {
  register: (data: any) => api.post('/user/register', data),
  login: (data: any) => api.post('/user/login', data),
  createGuest: () => api.post('/user/guest'),
  getProfile: () => api.get('/user/profile'),
  updateProfile: (data: any) => api.put('/user/profile', data),
  wechatLogin: (data: any) => api.post('/user/wechat/login', data),
  alipayLogin: (data: any) => api.post('/user/alipay/login', data),
}

// 任务相关API
export const taskAPI = {
  upload: (file: File) => {
    const formData = new FormData()
    formData.append('file', file)
    return api.post('/upload', formData, {
      headers: {
        'Content-Type': 'multipart/form-data',
      },
    })
  },
  getStatus: (taskId: number) => api.get(`/status/${taskId}`),
  getResult: (taskId: number) => api.get(`/result/${taskId}`),
  listTasks: (params?: any) => api.get('/tasks', { params }),
  processTask: (taskId: number) => api.post(`/process/${taskId}`),
  retryTask: (taskId: number) => api.post(`/retry/${taskId}`),
  cancelTask: (taskId: number) => api.post(`/cancel/${taskId}`),
  getTask: (taskId: number) => api.get(`/${taskId}`),
  downloadObj: (taskId: number) => api.get(`/${taskId}/obj`, { responseType: 'blob' }),
  downloadStl: (taskId: number) => api.get(`/${taskId}/stl`, { responseType: 'blob' }),
}

// 订单相关API
export const orderAPI = {
  createOrder: (data: any) => api.post('/order', data),
  getOrders: (params?: any) => api.get('/order', { params }),
  getOrder: (orderId: number) => api.get(`/order/${orderId}`),
  updateOrder: (orderId: number, data: any) => api.put(`/order/${orderId}`, data),
  deleteOrder: (orderId: number) => api.delete(`/order/${orderId}`),
  processPayment: (orderId: number, data: any) => api.post(`/order/${orderId}/payment`, data),
}

// 打印机相关API
export const printerAPI = {
  getPrinters: () => api.get('/printer'),
  getPrinter: (printerId: number) => api.get(`/printer/${printerId}`),
  updatePrinter: (printerId: number, data: any) => api.put(`/printer/${printerId}`, data),
  getPrinterStatus: (printerId: number) => api.get(`/printer/${printerId}/status`),
}

// 通知相关API
export const notificationAPI = {
  getNotifications: (params?: any) => api.get('/notification', { params }),
  markAsRead: (notificationId: number) => api.put(`/notification/${notificationId}/read`),
  deleteNotification: (notificationId: number) => api.delete(`/notification/${notificationId}`),
}

// 管理员相关API
export const adminAPI = {
  getDashboard: () => api.get('/admin/dashboard'),
  getUsers: (params?: any) => api.get('/admin/users', { params }),
  updateUser: (userId: number, data: any) => api.put(`/admin/users/${userId}`, data),
  deleteUser: (userId: number) => api.delete(`/admin/users/${userId}`),
  getSystemMetrics: () => api.get('/admin/metrics'),
}

// 指标相关API
export const metricsAPI = {
  getPerformanceMetrics: (params?: any) => api.get('/metrics/performance', { params }),
  getErrorMetrics: (params?: any) => api.get('/metrics/errors', { params }),
  getUsageMetrics: (params?: any) => api.get('/metrics/usage', { params }),
}

// 创新功能相关API
export const innovationAPI = {
  // 图片分析
  analyzeImage: (file: File) => {
    const formData = new FormData()
    formData.append('file', file)
    return api.post('/innovation/analyze-image', formData, {
      headers: {
        'Content-Type': 'multipart/form-data',
      },
    })
  },
  
  // 可打印性检查
  checkPrintability: (meshPath: string) => api.post('/innovation/check-printability', { mesh_path: meshPath }),
  
  // 自动修复
  autoFixMesh: (meshPath: string) => api.post('/innovation/auto-fix', { mesh_path: meshPath }),
  
  // 渐进式预览
  generatePreviews: (meshPath: string, taskId: string) => api.post('/innovation/generate-previews', { 
    mesh_path: meshPath, 
    task_id: taskId 
  }),
  
  // 预览状态
  getPreviewStatus: (taskId: string) => api.get(`/innovation/preview-status/${taskId}`),
  
  // 尺寸校准
  calibrateScale: (data: any) => api.post('/innovation/calibrate-scale', data),
  
  // 验证校准
  validateCalibration: (data: any) => api.post('/innovation/validate-calibration', data),
  
  // SLA管理
  registerTask: (taskId: string, taskType: string) => api.post('/innovation/register-task', { 
    task_id: taskId, 
    task_type: taskType 
  }),
  
  startTask: (taskId: string) => api.post(`/innovation/start-task/${taskId}`),
  
  completeTask: (taskId: string, success: boolean, errorMessage?: string) => api.post(`/innovation/complete-task/${taskId}`, {
    success,
    error_message: errorMessage
  }),
  
  getTaskStatus: (taskId: string) => api.get(`/innovation/task-status/${taskId}`),
  
  getSLAStats: () => api.get('/innovation/sla-stats'),
  
  // 创新功能摘要
  getInnovationSummary: () => api.get('/innovation/innovation-summary'),
}

export default api 