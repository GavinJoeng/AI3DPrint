import { createRouter, createWebHistory } from 'vue-router'
import { useUserStore } from '@/stores/user'
import { globalState, showAuthModal } from '@/utils/eventBus'
import HomeView from '@/views/HomeView.vue'
import UploadView from '@/views/UploadView.vue'
import TasksView from '@/views/TasksView.vue'
import TaskDetailView from '@/views/TaskDetailView.vue'
import ProfileView from '@/views/ProfileView.vue'
import OrdersView from '@/views/OrdersView.vue'
import AdminView from '@/views/AdminView.vue'
import AboutView from '@/views/AboutView.vue'
import NotFoundView from '@/views/NotFoundView.vue'
import DemoView from '@/views/DemoView.vue'
import InnovationView from '@/views/InnovationView.vue'

const router = createRouter({
  history: createWebHistory(import.meta.env.BASE_URL),
  routes: [
    {
      path: '/',
      name: 'home',
      component: HomeView,
      meta: { title: '首页 - AI3D打印服务' }
    },
    {
      path: '/upload',
      name: 'upload',
      component: UploadView,
      meta: { 
        title: '上传文件 - AI3D打印服务',
        requiresAuth: true 
      }
    },
    {
      path: '/tasks',
      name: 'tasks',
      component: TasksView,
      meta: { 
        title: '我的任务 - AI3D打印服务',
        requiresAuth: true 
      }
    },
    {
      path: '/task/:id',
      name: 'task-detail',
      component: TaskDetailView,
      meta: { 
        title: '任务详情 - AI3D打印服务',
        requiresAuth: true 
      }
    },
    {
      path: '/profile',
      name: 'profile',
      component: ProfileView,
      meta: { 
        title: '个人资料 - AI3D打印服务',
        requiresAuth: true 
      }
    },
    {
      path: '/orders',
      name: 'orders',
      component: OrdersView,
      meta: { 
        title: '我的订单 - AI3D打印服务',
        requiresAuth: true 
      }
    },
    {
      path: '/innovation',
      name: 'innovation',
      component: InnovationView,
      meta: { 
        title: '创新功能 - AI3D打印服务',
        requiresAuth: true 
      }
    },
    {
      path: '/admin',
      name: 'admin',
      component: AdminView,
      meta: { 
        title: '管理后台 - AI3D打印服务',
        requiresAuth: true,
        requiresAdmin: true 
      }
    },
    {
      path: '/about',
      name: 'about',
      component: AboutView,
      meta: { title: '关于我们 - AI3D打印服务' }
    },
    {
      path: '/demo',
      name: 'demo',
      component: DemoView,
      meta: { title: 'UI演示 - AI3D打印服务' }
    },
    {
      path: '/:pathMatch(.*)*',
      name: 'not-found',
      component: NotFoundView,
      meta: { title: '页面未找到 - AI3D打印服务' }
    }
  ]
})

// 全局导航守卫
router.beforeEach((to, from, next) => {
  // 设置页面标题
  if (to.meta.title) {
    document.title = to.meta.title as string
  }

  const userStore = useUserStore()

  // 检查是否需要认证
  if (to.meta.requiresAuth && !userStore.isAuthenticated) {
    // 显示登录弹窗而不是跳转到登录页面
    showAuthModal()
    // 阻止导航，保持在当前页面
    next(false)
    return
  }

  // 检查是否需要管理员权限
  if (to.meta.requiresAdmin && !userStore.isAdmin) {
    next('/')
    return
  }

  next()
})

export default router
