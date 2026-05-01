import { ref } from 'vue'

/**
 * 延迟 loading 遮罩 composable
 * 请求超过 delay 毫秒后才显示 loading 遮罩，避免快速请求时页面闪烁
 */
export function useLoadingDelay(delay: number = 300) {
  const loading = ref(false)
  const showLoadingMask = ref(false)
  const loadingDelayTimer = ref<ReturnType<typeof setTimeout> | null>(null)

  const startLoading = () => {
    loading.value = true
    showLoadingMask.value = false
    if (loadingDelayTimer.value) {
      clearTimeout(loadingDelayTimer.value)
    }
    loadingDelayTimer.value = setTimeout(() => {
      loadingDelayTimer.value = null
      showLoadingMask.value = true
    }, delay)
  }

  const stopLoading = () => {
    if (loadingDelayTimer.value) {
      clearTimeout(loadingDelayTimer.value)
      loadingDelayTimer.value = null
    }
    loading.value = false
    showLoadingMask.value = false
  }

  return { loading, showLoadingMask, startLoading, stopLoading }
}
