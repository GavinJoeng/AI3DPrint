<template>
  <div class="not-found-container">
    <v-container class="fill-height">
      <v-row align="center" justify="center">
        <v-col cols="12" md="6" class="text-center">
          <v-icon size="120" color="grey-lighten-1" class="mb-6">mdi-alert-circle</v-icon>
          <h1 class="text-h2 font-weight-bold text-grey-darken-1 mb-4">404</h1>
          <h2 class="text-h4 font-weight-bold mb-4">页面未找到</h2>
          <p class="text-body-1 text-grey-darken-1 mb-8">
            抱歉，您访问的页面不存在或已被移动。
          </p>
          <div class="d-flex justify-center gap-4">
            <v-btn
              color="primary"
              size="large"
              @click="goHome"
            >
              <v-icon left>mdi-home</v-icon>
              返回首页
            </v-btn>
            <v-btn
              variant="outlined"
              size="large"
              @click="goBack"
            >
              <v-icon left>mdi-arrow-left</v-icon>
              返回上页
            </v-btn>
          </div>
        </v-col>
      </v-row>
    </v-container>
  </div>
</template>

<script setup lang="ts">
import { useRouter } from 'vue-router'

const router = useRouter()

const goHome = () => {
  router.push('/')
}

const goBack = () => {
  router.go(-1)
}
</script>

<style scoped>
.not-found-container {
  min-height: 100vh;
  background: linear-gradient(135deg, #f5f7fa 0%, #c3cfe2 100%);
}

.gap-4 {
  gap: 16px;
}
</style> 