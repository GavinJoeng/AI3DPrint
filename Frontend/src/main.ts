import { createApp } from 'vue'
import { createPinia } from 'pinia'
import Vue3Toastify, { type ToastContainerOptions } from 'vue3-toastify'
import 'vue3-toastify/dist/index.css'
import './assets/main.css' // 引入 Tailwind CSS

import App from './App.vue'
import router from './router'
import vuetify from './plugins/vuetify'
import { useUserStore } from './stores/user'

const app = createApp(App)
const pinia = createPinia()

app.use(pinia)
app.use(router)
app.use(vuetify)
app.use(Vue3Toastify, {
  autoClose: 3000,
  position: 'top-right',
} as ToastContainerOptions)

// 初始化用户认证状态
const userStore = useUserStore()
userStore.initAuth()

app.mount('#app')
