<template>
  <div class="demo-container">
    <!-- Color Palette Section -->
    <v-container class="py-8">
      <v-row>
        <v-col cols="12" class="text-center mb-8">
          <h1 class="text-h2 font-weight-bold mb-4">多彩UI设计展示</h1>
          <p class="text-h5 text-medium-emphasis">丰富的色彩搭配和视觉效果</p>
        </v-col>
      </v-row>

      <!-- Color Cards -->
      <v-row>
        <v-col cols="12" sm="6" md="3" class="mb-4">
          <v-card class="color-card primary-card" elevation="8">
            <v-card-text class="text-center pa-6">
              <v-icon size="48" color="white" class="mb-3">mdi-palette</v-icon>
              <h3 class="text-h5 font-weight-bold text-white mb-2">主色调</h3>
              <p class="text-white text-body-2">#2196F3 - #1976D2</p>
            </v-card-text>
          </v-card>
        </v-col>

        <v-col cols="12" sm="6" md="3" class="mb-4">
          <v-card class="color-card success-card" elevation="8">
            <v-card-text class="text-center pa-6">
              <v-icon size="48" color="white" class="mb-3">mdi-check-circle</v-icon>
              <h3 class="text-h5 font-weight-bold text-white mb-2">成功色</h3>
              <p class="text-white text-body-2">#4CAF50 - #388E3C</p>
            </v-card-text>
          </v-card>
        </v-col>

        <v-col cols="12" sm="6" md="3" class="mb-4">
          <v-card class="color-card warning-card" elevation="8">
            <v-card-text class="text-center pa-6">
              <v-icon size="48" color="white" class="mb-3">mdi-alert</v-icon>
              <h3 class="text-h5 font-weight-bold text-white mb-2">警告色</h3>
              <p class="text-white text-body-2">#FF9800 - #F57C00</p>
            </v-card-text>
          </v-card>
        </v-col>

        <v-col cols="12" sm="6" md="3" class="mb-4">
          <v-card class="color-card error-card" elevation="8">
            <v-card-text class="text-center pa-6">
              <v-icon size="48" color="white" class="mb-3">mdi-close-circle</v-icon>
              <h3 class="text-h5 font-weight-bold text-white mb-2">错误色</h3>
              <p class="text-white text-body-2">#F44336 - #D32F2F</p>
            </v-card-text>
          </v-card>
        </v-col>
      </v-row>

      <!-- Interactive Elements -->
      <v-row class="mt-8">
        <v-col cols="12" class="text-center mb-6">
          <h2 class="text-h3 font-weight-bold mb-4">交互元素</h2>
        </v-col>

        <v-col cols="12" md="6" class="mb-6">
          <v-card class="interactive-card" elevation="6">
            <v-card-title class="d-flex align-center">
              <v-icon color="primary" class="mr-2">mdi-gesture-tap</v-icon>
              按钮样式
            </v-card-title>
            <v-card-text class="pa-6">
              <div class="d-flex flex-wrap gap-3">
                <v-btn color="primary" prepend-icon="mdi-star">主要按钮</v-btn>
                <v-btn color="success" prepend-icon="mdi-check">成功按钮</v-btn>
                <v-btn color="warning" prepend-icon="mdi-alert">警告按钮</v-btn>
                <v-btn color="error" prepend-icon="mdi-close">错误按钮</v-btn>
                <v-btn variant="outlined" color="primary">轮廓按钮</v-btn>
                <v-btn variant="text" color="primary">文本按钮</v-btn>
              </div>
            </v-card-text>
          </v-card>
        </v-col>

        <v-col cols="12" md="6" class="mb-6">
          <v-card class="interactive-card" elevation="6">
            <v-card-title class="d-flex align-center">
              <v-icon color="success" class="mr-2">mdi-chart-line</v-icon>
              进度指示器
            </v-card-title>
            <v-card-text class="pa-6">
              <div class="mb-4">
                <div class="d-flex justify-space-between mb-2">
                  <span>上传进度</span>
                  <span>75%</span>
                </div>
                <v-progress-linear
                  model-value="75"
                  color="primary"
                  height="8"
                  rounded
                ></v-progress-linear>
              </div>
              <div class="mb-4">
                <div class="d-flex justify-space-between mb-2">
                  <span>处理进度</span>
                  <span>45%</span>
                </div>
                <v-progress-linear
                  model-value="45"
                  color="success"
                  height="8"
                  rounded
                ></v-progress-linear>
              </div>
              <div>
                <div class="d-flex justify-space-between mb-2">
                  <span>AI分析</span>
                  <span>90%</span>
                </div>
                <v-progress-linear
                  model-value="90"
                  color="warning"
                  height="8"
                  rounded
                ></v-progress-linear>
              </div>
            </v-card-text>
          </v-card>
        </v-col>
      </v-row>

      <!-- Animation Showcase -->
      <v-row class="mt-8">
        <v-col cols="12" class="text-center mb-6">
          <h2 class="text-h3 font-weight-bold mb-4">动画效果</h2>
        </v-col>

        <v-col cols="12" md="4" class="mb-6">
          <v-card class="animation-card hover-card" elevation="6">
            <v-card-text class="text-center pa-6">
              <v-icon size="64" color="primary" class="mb-4">mdi-cursor-pointer</v-icon>
              <h3 class="text-h5 font-weight-bold mb-2">悬停效果</h3>
              <p class="text-body-2 text-medium-emphasis">鼠标悬停时卡片会上升</p>
            </v-card-text>
          </v-card>
        </v-col>

        <v-col cols="12" md="4" class="mb-6">
          <v-card class="animation-card pulse-card" elevation="6">
            <v-card-text class="text-center pa-6">
              <v-icon size="64" color="success" class="mb-4">mdi-heart-pulse</v-icon>
              <h3 class="text-h5 font-weight-bold mb-2">脉冲动画</h3>
              <p class="text-body-2 text-medium-emphasis">持续的脉冲效果</p>
            </v-card-text>
          </v-card>
        </v-col>

        <v-col cols="12" md="4" class="mb-6">
          <v-card class="animation-card rotate-card" elevation="6">
            <v-card-text class="text-center pa-6">
              <v-icon size="64" color="warning" class="mb-4">mdi-rotate-3d-variant</v-icon>
              <h3 class="text-h5 font-weight-bold mb-2">旋转效果</h3>
              <p class="text-body-2 text-medium-emphasis">图标持续旋转</p>
            </v-card-text>
          </v-card>
        </v-col>
      </v-row>

      <!-- Gradient Showcase -->
      <v-row class="mt-8">
        <v-col cols="12" class="text-center mb-6">
          <h2 class="text-h3 font-weight-bold mb-4">渐变效果</h2>
        </v-col>

        <v-col cols="12" md="6" class="mb-6">
          <v-card class="gradient-card rainbow-gradient" elevation="8">
            <v-card-text class="text-center pa-8">
              <v-icon size="64" color="white" class="mb-4">mdi-rainbow</v-icon>
              <h3 class="text-h4 font-weight-bold text-white mb-2">彩虹渐变</h3>
              <p class="text-white text-body-1">多彩的渐变背景效果</p>
            </v-card-text>
          </v-card>
        </v-col>

        <v-col cols="12" md="6" class="mb-6">
          <v-card class="gradient-card sunset-gradient" elevation="8">
            <v-card-text class="text-center pa-8">
              <v-icon size="64" color="white" class="mb-4">mdi-weather-sunset</v-icon>
              <h3 class="text-h4 font-weight-bold text-white mb-2">日落渐变</h3>
              <p class="text-white text-body-1">温暖的日落色彩</p>
            </v-card-text>
          </v-card>
        </v-col>
      </v-row>
    </v-container>
  </div>
</template>

<script setup lang="ts">
// Demo component logic
</script>

<style scoped>
.demo-container {
  min-height: 100vh;
  background: linear-gradient(135deg, #f5f7fa 0%, #c3cfe2 100%);
}

.color-card {
  border-radius: 16px;
  overflow: hidden;
  transition: transform 0.3s ease, box-shadow 0.3s ease;
}

.color-card:hover {
  transform: translateY(-8px);
  box-shadow: 0 12px 24px rgba(0, 0, 0, 0.15) !important;
}

.primary-card {
  background: linear-gradient(135deg, #2196F3, #1976D2);
}

.success-card {
  background: linear-gradient(135deg, #4CAF50, #388E3C);
}

.warning-card {
  background: linear-gradient(135deg, #FF9800, #F57C00);
}

.error-card {
  background: linear-gradient(135deg, #F44336, #D32F2F);
}

.interactive-card {
  border-radius: 16px;
  overflow: hidden;
  transition: transform 0.3s ease;
}

.interactive-card:hover {
  transform: translateY(-4px);
}

.animation-card {
  border-radius: 16px;
  overflow: hidden;
  transition: all 0.3s ease;
}

.hover-card:hover {
  transform: translateY(-12px);
  box-shadow: 0 16px 32px rgba(0, 0, 0, 0.2) !important;
}

.pulse-card {
  animation: pulse 2s infinite;
}

.rotate-card .v-icon {
  animation: rotate 3s linear infinite;
}

.gradient-card {
  border-radius: 20px;
  overflow: hidden;
  transition: transform 0.3s ease;
}

.gradient-card:hover {
  transform: scale(1.05);
}

.rainbow-gradient {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 25%, #f093fb 50%, #f5576c 75%, #4facfe 100%);
}

.sunset-gradient {
  background: linear-gradient(135deg, #ff9a9e 0%, #fecfef 25%, #fecfef 50%, #fecfef 75%, #ff9a9e 100%);
}

@keyframes pulse {
  0% {
    transform: scale(1);
  }
  50% {
    transform: scale(1.05);
  }
  100% {
    transform: scale(1);
  }
}

@keyframes rotate {
  from {
    transform: rotate(0deg);
  }
  to {
    transform: rotate(360deg);
  }
}

.gap-3 {
  gap: 12px;
}

/* Responsive adjustments */
@media (max-width: 768px) {
  .demo-container {
    padding: 1rem;
  }
  
  .gradient-card .v-card-text {
    padding: 1.5rem;
  }
}
</style> 