import { ref } from 'vue'

/**
 * 通用分页 composable
 * 封装分页状态和常用操作
 */
export function usePagination(defaultSize: number = 10) {
  const pagination = ref({
    current: 1,
    size: defaultSize,
    total: 0
  })

  const resetPage = () => {
    pagination.value.current = 1
  }

  const handlePageChange = () => {
    resetPage()
  }

  return {
    pagination,
    resetPage,
    handlePageChange
  }
}
