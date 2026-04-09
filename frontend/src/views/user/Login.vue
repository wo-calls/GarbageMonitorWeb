<!-- 登录页面 -->
<template>
  <div class="login-container">
    <div class="login-root">
      <div class="login-bg">
        <div class="login-bg-overlay"></div>
      </div>
      <div class="login-panel">
        <div class="login-panel-inner">
          <div class="login-card-glow" aria-hidden="true" />
          <img src="@/assets/images/logo.png" alt="logo" class="login-logo" />
          <h2 class="login-title">校园垃圾检测系统</h2>
          <el-form
            ref="loginFormRef"
            :model="loginForm"
            :rules="loginRules"
            label-width="0"
            size="large"
            class="login-form"
          >
            <el-form-item prop="username">
              <el-input
                v-model="loginForm.username"
                placeholder="用户名"
                prefix-icon="User"
              />
            </el-form-item>
            <el-form-item prop="password">
              <el-input
                v-model="loginForm.password"
                type="password"
                placeholder="密码"
                prefix-icon="Lock"
                show-password
                @keyup.enter="handleLogin"
              />
            </el-form-item>
            <el-form-item>
              <el-button
                type="primary"
                :loading="loading"
                class="login-button"
                @click="handleLogin"
              >
                登录
              </el-button>
            </el-form-item>
            <div class="login-options">
              <router-link to="/register" class="register-link">
                还没有账号？立即注册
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
import { useRoute, useRouter } from 'vue-router'

const userStore = useUserStore()
const route = useRoute()
const router = useRouter()

// 登录表单
const loginForm = ref({
  username: '',
  password: ''
})

// 表单校验规则
const loginRules = {
  username: [
    { required: true, message: '请输入用户名', trigger: 'blur' },
    { min: 3, max: 20, message: '用户名长度应在3-20个字符之间', trigger: 'blur' }
  ],
  password: [
    { required: true, message: '请输入密码', trigger: 'blur' },
    { min: 6, max: 20, message: '密码长度应在6-20个字符之间', trigger: 'blur' }
  ]
}

const loading = ref(false)
const loginFormRef = ref<FormInstance>()

// 处理登录
const handleLogin = async () => {
  if (!loginFormRef.value) return

  try {
    await loginFormRef.value.validate()
    loading.value = true

    await userStore.login(loginForm.value.username, loginForm.value.password)

    // 如果有重定向地址，则跳转到重定向地址
    const redirect = route.query.redirect as string
    router.replace(redirect || '/')
  } catch (error) {
    console.error('登录失败:', error)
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
.login-container {
  position: fixed;
  top: 0;
  left: 0;
  width: 100%;
  height: 100%;
  overflow: hidden;
}

.login-root {
  position: relative;
  width: 100%;
  height: 100%;
  min-height: 100%;
  background: #0f172a;
}

.login-bg {
  position: absolute;
  inset: 0;
  z-index: 0;
  background: url('@/assets/images/login-bg.jpg') no-repeat center center;
  background-size: cover;
}

.login-bg-overlay {
  position: absolute;
  inset: 0;
  z-index: 1;
  background:
    linear-gradient(160deg, rgba(15, 23, 42, 0.55) 0%, rgba(15, 23, 42, 0.35) 45%, rgba(0, 180, 140, 0.2) 100%);
  pointer-events: none;
}

.login-panel {
  position: relative;
  z-index: 2;
  min-height: 100%;
  display: flex;
  align-items: center;
  justify-content: center;
  padding: clamp(20px, 5vw, 40px);
  box-sizing: border-box;
}

.login-panel-inner {
  position: relative;
  width: 100%;
  max-width: 400px;
  padding: 40px 36px 36px;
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
}

.login-card-glow {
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

.login-panel-inner > .login-logo,
.login-panel-inner > .login-title,
.login-panel-inner > .login-form {
  position: relative;
  z-index: 1;
}

.login-logo {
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

.login-title {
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

.login-form {
  width: 100%;
}

.login-form :deep(.el-form-item) {
  margin-bottom: 22px;
}

.login-form :deep(.el-form-item:last-child) {
  margin-bottom: 0;
}

.login-form :deep(.el-input__wrapper) {
  border-radius: 14px;
  box-shadow: 0 1px 2px rgba(0, 0, 0, 0.04);
  border: 1px solid rgba(226, 232, 240, 0.95);
  background: rgba(248, 250, 252, 0.9);
  transition: border-color 0.25s ease, box-shadow 0.25s ease, background 0.25s ease;
  padding: 12px 16px;
}

.login-form :deep(.el-input__wrapper):hover {
  border-color: #00d4aa;
  box-shadow: 0 4px 12px rgba(0, 212, 170, 0.15);
}

.login-form :deep(.el-input__wrapper.is-focus) {
  border-color: #00d4aa;
  box-shadow: 0 0 0 3px rgba(0, 212, 170, 0.1), 0 4px 12px rgba(0, 212, 170, 0.15);
}

.login-form :deep(.el-input__inner) {
  font-size: 16px;
  color: #1f2937;
}

.login-form :deep(.el-input__prefix) {
  color: #64748b;
}

.login-button {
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

.login-button:hover {
  transform: translateY(-2px);
  box-shadow: 0 10px 28px rgba(5, 150, 105, 0.4);
  filter: brightness(1.03);
}

.login-button:active {
  transform: translateY(0);
}

.login-options {
  margin: 18px 0 0 0;
  text-align: center;
}

.register-link {
  color: #00d4aa;
  text-decoration: none;
  font-weight: 500;
  transition: all 0.3s ease;
  padding: 8px 16px;
  border-radius: 8px;
  display: inline-block;
}

.register-link:hover {
  color: #00b894;
  background: rgba(0, 212, 170, 0.15);
  transform: translateY(-1px);
  box-shadow: 0 2px 8px rgba(0, 212, 170, 0.15);
}

@media (max-width: 480px) {
  .login-panel-inner {
    padding: 32px 24px 28px;
    border-radius: 20px;
  }

  .login-title {
    font-size: 1.35rem;
  }
}
</style> 