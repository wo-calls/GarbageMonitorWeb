<!-- 注册页面 -->
<template>
  <div class="register-container">
    <div class="register-root">
      <div class="register-bg">
        <div class="register-bg-overlay"></div>
      </div>
      <div class="register-panel">
        <div class="register-panel-inner">
          <div class="register-card-glow" aria-hidden="true" />
          <img src="@/assets/images/logo.png" alt="logo" class="register-logo" />
          <h2 class="register-title">用户注册</h2>
          <el-form
            ref="registerFormRef"
            :model="registerForm"
            :rules="registerRules"
            label-width="0"
            size="large"
            class="register-form"
          >
            <el-form-item prop="username">
              <el-input
                v-model="registerForm.username"
                placeholder="用户名"
                prefix-icon="User"
              />
            </el-form-item>
            <el-form-item prop="password">
              <el-input
                v-model="registerForm.password"
                type="password"
                placeholder="密码"
                prefix-icon="Lock"
                show-password
              />
            </el-form-item>
            <el-form-item prop="confirmPassword">
              <el-input
                v-model="registerForm.confirmPassword"
                type="password"
                placeholder="确认密码"
                prefix-icon="Lock"
                show-password
                @keyup.enter="handleRegister"
              />
            </el-form-item>
            <el-form-item>
              <el-button
                type="primary"
                :loading="loading"
                class="register-button"
                @click="handleRegister"
              >
                注册
              </el-button>
            </el-form-item>
            <div class="register-options">
              <router-link to="/login" class="login-link">
                已有账号？立即登录
              </router-link>
            </div>
          </el-form>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref } from 'vue'
import type { FormInstance } from 'element-plus'
import { useUserStore } from '@/stores/user'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'

const userStore = useUserStore()
const router = useRouter()

// 注册表单：用户名、密码、确认密码（提交时不传 confirmPassword）
const registerForm = ref({
  username: '',
  password: '',
  confirmPassword: ''
})

const validatePass2 = (_rule: unknown, value: string, callback: (e?: Error) => void) => {
  if (value === '') {
    callback(new Error('请再次输入密码'))
  } else if (value !== registerForm.value.password) {
    callback(new Error('两次输入密码不一致'))
  } else {
    callback()
  }
}

const registerRules = {
  username: [
    { required: true, message: '请输入用户名', trigger: 'blur' },
    { min: 3, max: 20, message: '用户名长度应在3-20个字符之间', trigger: 'blur' }
  ],
  password: [
    { required: true, message: '请输入密码', trigger: 'blur' },
    { min: 6, max: 20, message: '密码长度应在6-20个字符之间', trigger: 'blur' }
  ],
  confirmPassword: [
    { required: true, message: '请再次输入密码', trigger: 'blur' },
    { validator: validatePass2, trigger: 'blur' }
  ]
}

const loading = ref(false)
const registerFormRef = ref<FormInstance>()

// 处理注册
const handleRegister = async () => {
  if (!registerFormRef.value) return

  try {
    await registerFormRef.value.validate()
    loading.value = true

    await userStore.register({
      username: registerForm.value.username,
      password: registerForm.value.password
    })

    ElMessage.success('注册成功，请登录')
    router.push('/login')
  } catch (error) {
    console.error('注册失败:', error)
  } finally {
    loading.value = false
  }
}
</script>

<style>
/* 全局样式重置 */
html, body {
  margin: 0;
  padding: 0;
  width: 100%;
  height: 100%;
  overflow: hidden;
}
</style>

<style scoped>
.register-container {
  position: fixed;
  top: 0;
  left: 0;
  width: 100%;
  height: 100%;
  overflow: hidden;
}

.register-root {
  position: relative;
  width: 100%;
  height: 100%;
  min-height: 100%;
  background: #0f172a;
}

.register-bg {
  position: absolute;
  inset: 0;
  z-index: 0;
  background: url('@/assets/images/login-bg.jpg') no-repeat center center;
  background-size: cover;
}

.register-bg-overlay {
  position: absolute;
  inset: 0;
  z-index: 1;
  background:
    linear-gradient(160deg, rgba(15, 23, 42, 0.55) 0%, rgba(15, 23, 42, 0.35) 45%, rgba(0, 180, 140, 0.2) 100%);
  pointer-events: none;
}

.register-panel {
  position: relative;
  z-index: 2;
  min-height: 100%;
  display: flex;
  align-items: center;
  justify-content: center;
  padding: clamp(20px, 5vw, 40px);
  box-sizing: border-box;
  overflow-y: auto;
}

.register-panel-inner {
  position: relative;
  width: 100%;
  max-width: 400px;
  max-height: min(calc(100vh - 48px), 880px);
  padding: 36px 36px 32px;
  display: flex;
  flex-direction: column;
  align-items: center;
  box-sizing: border-box;
  border-radius: 24px;
  background: rgba(255, 255, 255, 0.88);
  border: 1px solid rgba(255, 255, 255, 0.65);
  box-shadow:
    0 4px 6px -1px rgba(0, 0, 0, 0.06),
    0 24px 48px -12px rgba(0, 100, 80, 0.22),
    0 0 0 1px rgba(255, 255, 255, 0.5) inset;
  backdrop-filter: blur(16px);
  -webkit-backdrop-filter: blur(16px);
  overflow-x: hidden;
  overflow-y: auto;
  -webkit-overflow-scrolling: touch;
}

.register-card-glow {
  position: absolute;
  top: -40%;
  left: 50%;
  width: 120%;
  height: 55%;
  transform: translateX(-50%);
  background: radial-gradient(
    ellipse at center,
    rgba(0, 212, 170, 0.28) 0%,
    rgba(0, 212, 170, 0) 65%
  );
  pointer-events: none;
  z-index: 0;
}

.register-panel-inner > .register-logo,
.register-panel-inner > .register-title,
.register-panel-inner > .register-form {
  position: relative;
  z-index: 1;
}

.register-logo {
  width: 76px;
  height: 76px;
  border-radius: 50%;
  margin-bottom: 20px;
  box-shadow:
    0 8px 24px rgba(0, 212, 170, 0.25),
    0 0 0 4px rgba(255, 255, 255, 0.9);
  border: 2px solid rgba(0, 212, 170, 0.35);
  object-fit: cover;
}

.register-title {
  font-size: 1.5rem;
  font-weight: 700;
  letter-spacing: 0.02em;
  line-height: 1.35;
  background: linear-gradient(135deg, #059669 0%, #00d4aa 50%, #00c9a7 100%);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  background-clip: text;
  margin: 0 0 28px 0;
  text-align: center;
}

.register-form {
  width: 100%;
}

.register-form :deep(.el-form-item) {
  margin-bottom: 18px;
}

.register-form :deep(.el-form-item:last-child) {
  margin-bottom: 0;
}

.register-form :deep(.el-input__wrapper) {
  border-radius: 14px;
  box-shadow: 0 1px 2px rgba(0, 0, 0, 0.04);
  border: 1px solid rgba(226, 232, 240, 0.95);
  background: rgba(248, 250, 252, 0.9);
  transition: border-color 0.25s ease, box-shadow 0.25s ease, background 0.25s ease;
  padding: 12px 16px;
}

.register-form :deep(.el-input__wrapper):hover {
  border-color: #00d4aa;
  box-shadow: 0 4px 12px rgba(0, 212, 170, 0.15);
}

.register-form :deep(.el-input__wrapper.is-focus) {
  border-color: #00d4aa;
  box-shadow: 0 0 0 3px rgba(0, 212, 170, 0.1), 0 4px 12px rgba(0, 212, 170, 0.15);
}

.register-form :deep(.el-input__inner) {
  font-size: 16px;
  color: #1f2937;
}

.register-form :deep(.el-input__prefix) {
  color: #64748b;
}

.register-button {
  width: 100%;
  height: 50px;
  border-radius: 14px;
  background: linear-gradient(135deg, #059669 0%, #00d4aa 48%, #00e6b8 100%);
  border: none;
  font-size: 16px;
  font-weight: 600;
  letter-spacing: 0.06em;
  transition: transform 0.2s ease, box-shadow 0.2s ease, filter 0.2s ease;
  box-shadow: 0 4px 14px rgba(5, 150, 105, 0.35);
}

.register-button:hover {
  transform: translateY(-2px);
  box-shadow: 0 10px 28px rgba(5, 150, 105, 0.4);
  filter: brightness(1.03);
}

.register-button:active {
  transform: translateY(0);
}

.register-options {
  margin: 18px 0 0 0;
  text-align: center;
}

.login-link {
  color: #00d4aa;
  text-decoration: none;
  font-weight: 500;
  transition: all 0.3s ease;
  padding: 8px 16px;
  border-radius: 8px;
  display: inline-block;
}

.login-link:hover {
  color: #00b894;
  background: rgba(0, 212, 170, 0.15);
  transform: translateY(-1px);
  box-shadow: 0 2px 8px rgba(0, 212, 170, 0.15);
}

@media (max-width: 480px) {
  .register-panel-inner {
    padding: 28px 24px 24px;
    border-radius: 20px;
    max-height: calc(100vh - 32px);
  }

  .register-title {
    font-size: 1.35rem;
  }
}
</style> 