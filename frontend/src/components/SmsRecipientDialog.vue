<template>
  <el-dialog
    v-model="visible"
    width="520px"
    align-center
    class="user-form-dialog sms-recipient-dialog"
    destroy-on-close
    show-close
    @closed="onClosed"
  >
    <template #header>
      <div class="user-modal-header">短信通知设置</div>
    </template>
    <div class="user-modal-body is-form">
      <el-form label-position="top" class="sms-recipient-dialog__form">
        <el-form-item label="启用短信通知">
          <el-switch
            v-model="smsNotification.enabled"
            active-text="开"
            inactive-text="关"
            inline-prompt
          />
        </el-form-item>
        <el-form-item v-if="smsNotification.enabled" label="通知接收人" class="sms-recipient-dialog__item-recipients">
          <div class="sms-recipient-panel">
            <el-select
              v-model="recipientIds"
              multiple
              filterable
              placeholder="选择接收人（可多选）"
              class="sms-user-select-multi"
              :loading="loadingUsers"
              no-data-text="无匹配用户，请调整筛选条件或清空搜索"
              @change="onRecipientChange"
            >
              <el-option
                v-for="user in filteredSystemUsers"
                :key="user.id"
                :label="formatUserLabel(user)"
                :value="user.id"
              />
            </el-select>
          </div>
        </el-form-item>
        <div
          v-if="smsNotification.enabled && smsNotification.recipients.length === 0"
          class="sms-form__hint sms-recipient-dialog__hint"
        >
          <el-icon><WarningFilled /></el-icon>
          未选择接收人时，监控页不会发送任何通知。
        </div>
      </el-form>
    </div>
    <template #footer>
      <div class="user-modal-footer sms-recipient-dialog__footer">
        <div class="sms-recipient-dialog__footer-actions">
          <el-button @click="visible = false">取消</el-button>
          <el-button type="primary" :loading="saving" @click="handleSave">
            保存设置
          </el-button>
        </div>
      </div>
    </template>
  </el-dialog>
</template>

<script setup lang="ts">
import { ref, watch, computed } from 'vue'
import { ElMessage } from 'element-plus'
import { WarningFilled } from '@element-plus/icons-vue'
import { useSmsRecipientPanel } from '@/composables/useSmsRecipientPanel'

const props = defineProps<{
  modelValue: boolean
}>()

const emit = defineEmits<{
  (e: 'update:modelValue', value: boolean): void
}>()

const visible = ref(props.modelValue)
watch(() => props.modelValue, (val) => { visible.value = val })
watch(visible, (val) => { emit('update:modelValue', val) })

const saving = ref(false)

const {
  smsNotification,
  loadingUsers,
  recipientIds,
  filteredSystemUsers,
  formatUserLabel,
  fetchSystemUsers,
  onRecipientChange,
  resetSearch,
  persistSettings,
} = useSmsRecipientPanel()

const notificationCount = computed(() => smsNotification.value.history.length)

watch(visible, (open) => {
  if (open) {
    resetSearch()
    fetchSystemUsers()
  }
})

const onClosed = () => {
  resetSearch()
}

const handleSave = () => {
  saving.value = true
  try {
    persistSettings()
    ElMessage.success('设置已保存到本地浏览器')
    visible.value = false
  } finally {
    saving.value = false
  }
}

defineExpose({ notificationCount })
</script>

<style>
.sms-recipient-dialog__form .el-form-item {
  margin-bottom: 16px;
}
.sms-recipient-dialog__item-recipients .el-form-item__content {
  line-height: normal;
}
.sms-recipient-panel {
  width: 100%;
  padding: 12px 14px 12px;
  border-radius: 10px;
  background: var(--el-fill-color-light);
  border: 1px solid var(--el-border-color-lighter);
}
.sms-user-select-multi {
  width: 100%;
}
.sms-user-select-multi .el-select__wrapper {
  border-radius: 8px;
}
.sms-recipient-dialog__hint.sms-form__hint {
  display: flex;
  align-items: center;
  gap: 6px;
  margin-top: 4px;
  padding: 10px 12px;
  font-size: 12px;
  color: var(--el-color-warning-dark-2);
  background: var(--el-color-warning-light-9);
  border-radius: 8px;
}
.sms-recipient-dialog__footer {
  display: flex;
  align-items: center;
  justify-content: space-between;
  width: 100%;
  flex-wrap: wrap;
  gap: 8px;
}
.sms-recipient-dialog__footer-actions {
  display: flex;
  gap: 8px;
  margin-left: auto;
}
</style>
