<template>
  <div class="algo-health-check">
    <el-tooltip
      effect="dark"
      :content="tooltipContent"
      placement="bottom"
    >
      <el-button
        :class="[
          'status-button',
          health.status === 'ok' ? 'status-normal' : 'status-error'
        ]"
        size="small"
        plain
        @click="checkHealth"
      >
        <template #icon>
          <el-icon class="status-icon" :class="{ 'is-spinning': checking }">
            <Monitor v-if="health.status === 'ok'" />
            <Warning v-else />
          </el-icon>
        </template>
        <span class="service-name">算法服务</span>
        <el-tag
          v-if="health.status"
          size="small"
          :class="health.status === 'ok' ? 'tag-normal' : 'tag-error'"
          class="status-tag"
          effect="plain"
        >
          <template #icon>
            <el-icon><CircleCheck v-if="health.status === 'ok'" /><CircleClose v-else /></el-icon>
          </template>
          {{ health.status === 'ok' ? '正常' : '异常' }}
        </el-tag>
      </el-button>
    </el-tooltip>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted, computed } from 'vue'
import { Monitor, Warning, CircleCheck, CircleClose } from '@element-plus/icons-vue'
import { checkAlgoHealth } from '@/api/algo_health'
import type { HealthResponse } from '@/api/algo_health'

const health = ref<HealthResponse>({
  status: '',
  service: '',
  version: ''
})

const checking = ref(false)

const tooltipContent = computed(() => {
  if (!health.value.status) return '正在检查服务状态...'
  return health.value.status === 'ok' 
    ? `服务正常运行中 (${health.value.version})`
    : '服务异常，点击重试'
})

const checkHealth = async () => {
  checking.value = true
  try {
    const data = await checkAlgoHealth()
    health.value = data
  } catch (error) {
    console.error('检查算法服务状态失败:', error)
    health.value.status = 'error'
  } finally {
    checking.value = false
  }
}

onMounted(() => {
  checkHealth()
})
</script>

<style scoped>
.algo-health-check {
  display: inline-block;
}

.status-button {
  padding: 8px 12px;
  transition: all 0.3s ease;
  border: none;
  border-radius: 8px;
}

.status-button:hover {
  transform: translateY(-2px);
  box-shadow: 0 6px 16px rgba(0, 212, 170, 0.2);
}

.status-normal {
  background: linear-gradient(135deg, rgba(0, 212, 170, 0.15) 0%, rgba(0, 230, 184, 0.1) 100%);
  color: #00d4aa;
  border: 1px solid rgba(0, 212, 170, 0.3);
  box-shadow: 0 2px 8px rgba(0, 212, 170, 0.15);
}

.status-normal:hover {
  background: linear-gradient(135deg, rgba(0, 212, 170, 0.25) 0%, rgba(0, 230, 184, 0.15) 100%);
  border-color: rgba(0, 212, 170, 0.4);
  box-shadow: 0 6px 16px rgba(0, 212, 170, 0.25);
}

.status-error {
  background: linear-gradient(135deg, rgba(245, 101, 101, 0.15) 0%, rgba(252, 129, 129, 0.1) 100%);
  color: #f56565;
  border: 1px solid rgba(245, 101, 101, 0.3);
  box-shadow: 0 2px 8px rgba(245, 101, 101, 0.15);
}

.status-error:hover {
  background: linear-gradient(135deg, rgba(245, 101, 101, 0.25) 0%, rgba(252, 129, 129, 0.15) 100%);
  border-color: rgba(245, 101, 101, 0.4);
  box-shadow: 0 6px 16px rgba(245, 101, 101, 0.25);
}

.service-name {
  font-weight: 500;
  margin: 0 4px;
}

.status-icon {
  font-size: 16px;
  transition: all 0.3s ease;
  opacity: 0.9;
  filter: drop-shadow(0 1px 2px rgba(0, 212, 170, 0.2));
}

.status-icon.is-spinning {
  animation: spin 1s linear infinite;
}

.status-tag {
  margin-left: 8px;
  font-weight: 500;
  display: inline-flex;
  align-items: center;
  gap: 4px;
  border: none;
  border-radius: 6px;
}

.tag-normal {
  background: linear-gradient(135deg, rgba(0, 212, 170, 0.2) 0%, rgba(0, 230, 184, 0.15) 100%);
  color: #00d4aa;
  border: 1px solid rgba(0, 212, 170, 0.3);
  box-shadow: 0 2px 4px rgba(0, 212, 170, 0.1);
}

.tag-error {
  background: linear-gradient(135deg, rgba(245, 101, 101, 0.2) 0%, rgba(252, 129, 129, 0.15) 100%);
  color: #f56565;
  border: 1px solid rgba(245, 101, 101, 0.3);
  box-shadow: 0 2px 4px rgba(245, 101, 101, 0.1);
}

:deep(.el-button) {
  display: flex;
  align-items: center;
  gap: 4px;
}

@keyframes spin {
  from {
    transform: rotate(0deg);
  }
  to {
    transform: rotate(360deg);
  }
}
</style> 