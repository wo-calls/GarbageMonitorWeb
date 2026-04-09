<!-- 仪表盘页面 -->
<template>
  <div class="dashboard">
    <div class="welcome-section">
      <div class="welcome-header">
        <div class="welcome-info">
          <div class="welcome-text">
            <h1 class="welcome-title">校园垃圾检测系统</h1>
            <p class="welcome-subtitle">
              欢迎回来，<strong>{{ userInfo?.realName || userInfo?.username }}</strong>
            </p>
            <p class="current-date">{{ currentDate }}</p>
          </div>
        </div>
        <div class="welcome-right">
          <div class="welcome-logo">
            <img src="@/assets/images/logo.png" alt="Logo">
          </div>
        </div>
      </div>
    </div>
    
    <!-- 安全保障 -->
    <div class="security-section">
      <el-card shadow="hover" class="security-card">
        <div class="security-content">
          <div class="security-header">
                         <el-icon :size="48" color="#00d4aa"><Setting /></el-icon>
            <div class="security-text">
              <h3>构建智慧垃圾分类指导，守护绿色家园</h3>
              <p>让AI技术成为环保的助手，通过智能识别和指导提升垃圾分类准确率，为每一个人创造清洁的居住环境</p>
            </div>
          </div>
          <div class="security-benefits">
            <div class="benefit-item">
              <strong>智能指导</strong>
              <span>通过屏幕实时显示分类指导，提升用户分类准确率</span>
            </div>
            <div class="benefit-item">
              <strong>数据驱动</strong>
              <span>基于检测数据支持销量预测和可视化分析</span>
            </div>
            <div class="benefit-item">
              <strong>减轻负担</strong>
              <span>降低人工监管压力，提升垃圾分类管理效率</span>
            </div>
            <div class="benefit-item">
              <strong>环保助力</strong>
              <span>通过技术手段推动垃圾分类普及和准确率提升</span>
            </div>
          </div>
        </div>
      </el-card>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted, computed } from 'vue'
import { useRouter } from 'vue-router'
import { useUserStore } from '@/stores/user'
import { Monitor, VideoCamera, Warning, User, InfoFilled, CircleCheckFilled, TrendCharts, Cpu, Clock, FolderOpened, Setting } from '@element-plus/icons-vue'

const router = useRouter()
const userStore = useUserStore()

// 用户信息
const userInfo = computed(() => userStore.userInfo)

// 当前日期
const currentDate = new Date().toLocaleDateString('zh-CN', {
  year: 'numeric',
  month: 'long',
  day: 'numeric',
  weekday: 'long'
})

// 导航函数
const navigateTo = (path: string) => {
  router.push(path)
}


</script>

<style scoped>
.dashboard {
  padding: 0px;
  background: #f8fafc;
  min-height: calc(100vh - 64px);
}

.welcome-section {
  margin-bottom: 32px;
}

.welcome-header {
  background: linear-gradient(135deg, #0f172a 0%, #1e293b 50%, #334155 100%);
  border-radius: 20px;
  padding: 40px;
  color: white;
  display: flex;
  justify-content: space-between;
  align-items: center;
  box-shadow: 0 12px 30px rgba(0, 212, 170, 0.2);
  position: relative;
  overflow: hidden;
}

.welcome-header::before {
  content: '';
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: linear-gradient(135deg, rgba(0, 212, 170, 0.1) 0%, rgba(59, 130, 246, 0.1) 100%);
  pointer-events: none;
}

.welcome-info {
  flex: 1;
  position: relative;
  z-index: 1;
}

.welcome-text {
  flex: 1;
}

.welcome-right {
  position: relative;
  z-index: 1;
  display: flex;
  align-items: center;
  justify-content: center;
}

.welcome-logo {
  width: 180px;
  height: 180px;
  display: flex;
  align-items: flex-start;
  justify-content: center;
  overflow: hidden;
}

.welcome-logo img {
  width: 100%;
  height: 100%;
  object-fit: cover;
  object-position: top;
}

.welcome-title {
  font-size: 28px;
  font-weight: 700;
  margin: 0 0 12px 0;
  background: linear-gradient(135deg, #00d4aa 0%, #3b82f6 100%);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  background-clip: text;
  text-shadow: none;
  opacity: 1;
}

.welcome-subtitle {
  font-size: 16px;
  margin: 0 0 8px 0;
  opacity: 0.9;
  color: #e2e8f0;
}

.current-date {
  font-size: 14px;
  margin: 0;
  opacity: 0.7;
  color: #cbd5e1;
}

.welcome-icon {
  opacity: 0.2;
  position: relative;
  z-index: 1;
  color: #00d4aa !important;
  filter: drop-shadow(0 4px 8px rgba(0, 212, 170, 0.3));
}

.quick-actions {
  margin-bottom: 50px;
  
  h3 {
    font-size: 20px;
    color: #1e293b;
    margin-bottom: 20px;
    font-weight: 600;
    position: relative;
    padding-left: 16px;
    
    &::before {
      content: '';
      position: absolute;
      left: 0;
      top: 50%;
      transform: translateY(-50%);
      width: 4px;
      height: 20px;
      background: linear-gradient(135deg, #00d4aa 0%, #3b82f6 100%);
      border-radius: 2px;
    }
  }
}

.action-card {
  height: 100%;
  transition: all 0.3s ease;
  border-radius: 16px;
  border: none;
  box-shadow: 0 4px 20px rgba(0, 0, 0, 0.08);
  cursor: pointer;
  background: linear-gradient(135deg, #ffffff 0%, #f8fafc 100%);
  position: relative;
  overflow: hidden;
  
  &:hover {
    transform: translateY(-6px);
    box-shadow: 0 16px 40px rgba(0, 212, 170, 0.2);
  }
}

.action-content {
  text-align: center;
  padding: 32px 24px;
  
  .el-icon {
    margin-bottom: 16px;
    filter: drop-shadow(0 2px 4px rgba(0, 0, 0, 0.1));
  }
  
  h4 {
    font-size: 18px;
    font-weight: 600;
    color: #1e293b;
    margin: 0 0 12px 0;
  }
  
  p {
    font-size: 14px;
    color: #64748b;
    line-height: 1.6;
    margin: 0;
  }
}

/* 系统介绍 */
.system-intro {
  margin-bottom: 50px;
}

.intro-card, .stats-card {
  border-radius: 16px;
  border: none;
  box-shadow: 0 4px 20px rgba(0, 0, 0, 0.08);
  transition: all 0.3s ease;
  background: linear-gradient(135deg, #ffffff 0%, #f8fafc 100%);
  position: relative;
  overflow: hidden;
  
  &:hover {
    transform: translateY(-2px);
    box-shadow: 0 8px 25px rgba(0, 212, 170, 0.15);
  }
}

.card-header {
  display: flex;
  align-items: center;
  gap: 12px;
  
  h3 {
    margin: 0;
    font-size: 18px;
    font-weight: 600;
    color: #1e293b;
  }
  
  .el-icon {
    color: #00d4aa;
    filter: drop-shadow(0 2px 4px rgba(0, 212, 170, 0.2));
  }
}

.intro-content {
  .intro-text {
    font-size: 15px;
    line-height: 1.8;
    color: #475569;
    margin-bottom: 24px;
  }
}

.intro-features {
  .feature-item {
    display: flex;
    align-items: center;
    gap: 12px;
    margin-bottom: 12px;
    font-size: 14px;
    color: #475569;
    
    &:last-child {
      margin-bottom: 0;
    }
    
    .el-icon {
      color: #00d4aa;
      filter: drop-shadow(0 1px 2px rgba(0, 212, 170, 0.2));
    }
  }
}

.stats-content {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 24px;
}

.stat-item {
  text-align: center;
  padding: 20px;
  background: linear-gradient(135deg, rgba(0, 212, 170, 0.08) 0%, rgba(59, 130, 246, 0.08) 100%);
  border-radius: 16px;
  border: 1px solid rgba(0, 212, 170, 0.15);
  transition: all 0.3s ease;
  position: relative;
  overflow: hidden;
  
  &:hover {
    transform: translateY(-2px);
    box-shadow: 0 8px 25px rgba(0, 212, 170, 0.2);
  }
  
  .stat-number {
    font-size: 28px;
    font-weight: 700;
    background: linear-gradient(135deg, #00d4aa 0%, #3b82f6 100%);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    background-clip: text;
    margin-bottom: 8px;
  }
  
  .stat-label {
    font-size: 13px;
    color: #64748b;
    font-weight: 500;
  }
}

/* 核心功能特色 */
.core-features {
  margin-bottom: 50px;
  
  h3 {
    font-size: 20px;
    color: #1e293b;
    margin-bottom: 20px;
    font-weight: 600;
    position: relative;
    padding-left: 16px;
    
    &::before {
      content: '';
      position: absolute;
      left: 0;
      top: 50%;
      transform: translateY(-50%);
      width: 4px;
      height: 20px;
      background: linear-gradient(135deg, #00d4aa 0%, #3b82f6 100%);
      border-radius: 2px;
    }
  }
}

.feature-card {
  height: 100%;
  transition: all 0.3s ease;
  border-radius: 16px;
  border: none;
  box-shadow: 0 4px 20px rgba(0, 0, 0, 0.08);
  background: linear-gradient(135deg, #ffffff 0%, #f8fafc 100%);
  position: relative;
  overflow: hidden;
  
  &:hover {
    transform: translateY(-6px);
    box-shadow: 0 16px 40px rgba(0, 212, 170, 0.2);
  }
}

.feature-content {
  text-align: center;
  padding: 32px 24px;
  
  .feature-icon {
    width: 90px;
    height: 90px;
    border-radius: 50%;
    display: flex;
    align-items: center;
    justify-content: center;
    margin: 0 auto 24px;
    box-shadow: 0 8px 25px rgba(0, 212, 170, 0.25);
    border: 3px solid rgba(255, 255, 255, 0.8);
    
    &.ai-icon {
      background: linear-gradient(135deg, #00d4aa 0%, #00e6b8 50%, #00f2c3 100%);
      color: white;
    }
    
    &.realtime-icon {
      background: linear-gradient(135deg, #3b82f6 0%, #60a5fa 50%, #93c5fd 100%);
      color: white;
    }
    
    &.evidence-icon {
      background: linear-gradient(135deg, #f59e0b 0%, #fbbf24 50%, #fcd34d 100%);
      color: white;
    }
  }
  
  h4 {
    font-size: 18px;
    font-weight: 600;
    color: #1e293b;
    margin: 0 0 12px 0;
  }
  
  p {
    font-size: 14px;
    color: #64748b;
    line-height: 1.6;
    margin: 0 0 16px 0;
  }
}

.feature-list {
  list-style: none;
  padding: 0;
  margin: 0;
  text-align: left;
  
  li {
    font-size: 13px;
    color: #475569;
    padding: 4px 0;
    position: relative;
    padding-left: 16px;
    
    &:before {
      content: '•';
      color: #00d4aa;
      font-weight: bold;
      position: absolute;
      left: 0;
    }
  }
}

/* 安全保障部分 */
.security-section {
  margin-bottom: 30px;
}

.security-card {
  background: linear-gradient(135deg, rgba(0, 212, 170, 0.08) 0%, rgba(59, 130, 246, 0.08) 100%);
  border: 1px solid rgba(0, 212, 170, 0.2);
  position: relative;
  overflow: hidden;
  
  :deep(.el-card__body) {
    padding: 30px;
  }
}

.security-content {
  .security-header {
    display: flex;
    align-items: center;
    gap: 20px;
    margin-bottom: 30px;
    
    .el-icon {
      color: #00d4aa;
      filter: drop-shadow(0 4px 8px rgba(0, 212, 170, 0.3));
    }
    
    .security-text {
      h3 {
        font-size: 24px;
        font-weight: 700;
        color: #1e293b;
        margin: 0 0 8px 0;
      }
      
      p {
        font-size: 16px;
        color: #64748b;
        margin: 0;
      }
    }
  }
}

.security-benefits {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
  gap: 24px;
}

.benefit-item {
  background: rgba(255, 255, 255, 0.9);
  padding: 24px;
  border-radius: 12px;
  text-align: center;
  border: 1px solid rgba(0, 212, 170, 0.2);
  transition: all 0.3s ease;
  position: relative;
  overflow: hidden;
  
  &:hover {
    transform: translateY(-2px);
    box-shadow: 0 8px 25px rgba(0, 212, 170, 0.2);
  }
  
  strong {
    display: block;
    font-size: 16px;
    color: #00d4aa;
    margin-bottom: 8px;
    font-weight: 600;
  }
  
  span {
    font-size: 14px;
    color: #64748b;
  }
}

/* 响应式设计 */
@media (max-width: 768px) {
  .stats-content {
    grid-template-columns: 1fr;
  }
  
  .security-header {
    flex-direction: column;
    text-align: center;
    gap: 15px !important;
  }
  
  .security-benefits {
    grid-template-columns: 1fr !important;
  }
  
  .feature-icon {
    width: 60px !important;
    height: 60px !important;
  }
}
</style> 