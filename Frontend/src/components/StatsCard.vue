<template>
  <v-card class="stats-card" elevation="0">
    <v-card-text class="pa-6">
      <div class="d-flex align-center justify-space-between mb-4">
        <div class="stats-icon" :style="{ background: iconBg }">
          <v-icon :color="iconColor" size="24">{{ icon }}</v-icon>
        </div>
        <v-chip :color="trendColor" variant="tonal" size="small">
          <v-icon start size="16">{{ trendIcon }}</v-icon>
          {{ trend }}
        </v-chip>
      </div>

      <div class="stats-content">
        <h3 class="text-h4 font-weight-bold mb-2">{{ value }}</h3>
        <p class="text-body-2 text-medium-emphasis mb-4">{{ label }}</p>

        <div class="progress-section">
          <div class="d-flex justify-space-between align-center mb-2">
            <span class="text-caption text-medium-emphasis">進度</span>
            <span class="text-caption font-weight-medium">{{ progress }}%</span>
          </div>
          <v-progress-linear
            :model-value="progress"
            :color="progressColor"
            height="6"
            rounded
            class="mb-2"
          ></v-progress-linear>
        </div>

        <div class="stats-footer">
          <div class="d-flex align-center">
            <v-icon size="16" color="success" class="mr-1">mdi-trending-up</v-icon>
            <span class="text-caption text-success">{{ growth }}% 增長</span>
          </div>
          <span class="text-caption text-medium-emphasis">相比上月</span>
        </div>
      </div>
    </v-card-text>
  </v-card>
</template>

<script setup lang="ts">
interface Props {
  icon: string
  iconColor: string
  iconBg: string
  value: string
  label: string
  trend: string
  trendIcon?: string
  trendColor: string
  progress: number
  progressColor: string
  growth: number
}

defineProps<Props>()
</script>

<style scoped>
.stats-card {
  border: 1px solid rgba(0, 0, 0, 0.05);
  transition: all 0.3s ease;
  border-radius: 16px;
}

.stats-card:hover {
  transform: translateY(-4px);
  box-shadow: 0 12px 24px rgba(0, 0, 0, 0.1);
}

.stats-icon {
  width: 48px;
  height: 48px;
  border-radius: 12px;
  display: flex;
  align-items: center;
  justify-content: center;
}

.stats-content {
  text-align: left;
}

.progress-section {
  margin-bottom: 16px;
}

.stats-footer {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

/* 深色主題適配 */
.v-theme--dark .stats-card {
  border-color: rgba(255, 255, 255, 0.1);
}
</style>
