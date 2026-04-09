<template>
  <div class="trend-chart">
    <div class="chart-inner" ref="chartContainer"></div>
    <div
      v-if="tooltip.visible"
      class="chart-tooltip"
      :class="{ dark: props.darkMode }"
      :style="{
        left: tooltip.x + 'px',
        top: tooltip.y + 'px',
        transform: 'translate(-50%, calc(-100% - 8px))'
      }"
    >
      <div class="tooltip-label">{{ tooltip.label }}</div>
      <div class="tooltip-value">检测次数: {{ tooltip.value }}</div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted, watch } from 'vue'

interface Props {
  data?: number[]
  labels?: string[]
  height?: string
  darkMode?: boolean
}

const props = withDefaults(defineProps<Props>(), {
  data: () => [120, 132, 101, 134, 90, 230, 210],
  labels: () => ['周一', '周二', '周三', '周四', '周五', '周六', '周日'],
  height: '200px',
  darkMode: false
})

const chartContainer = ref<HTMLElement>()
const tooltip = ref({
  visible: false,
  x: 0,
  y: 0,
  label: '',
  value: 0
})

// 显示/隐藏坐标信息
const showTooltip = (label: string, value: number, svgX: number, svgY: number) => {
  if (!chartContainer.value) return
  const rect = chartContainer.value.getBoundingClientRect()
  const scaleX = rect.width / 400
  const scaleY = rect.height / 200
  tooltip.value = {
    visible: true,
    x: svgX * scaleX,
    y: svgY * scaleY,
    label,
    value
  }
}
const hideTooltip = () => {
  tooltip.value.visible = false
}

// 创建简单的趋势图
const createChart = () => {
  if (!chartContainer.value) return

  const container = chartContainer.value
  container.innerHTML = ''

  // 创建SVG
  const svg = document.createElementNS('http://www.w3.org/2000/svg', 'svg')
  svg.setAttribute('width', '100%')
  svg.setAttribute('height', '100%')
  svg.setAttribute('viewBox', '0 0 400 200')
  
  // 背景
  const bg = document.createElementNS('http://www.w3.org/2000/svg', 'rect')
  bg.setAttribute('width', '100%')
  bg.setAttribute('height', '100%')
  bg.setAttribute('fill', props.darkMode ? 'rgba(255,255,255,0.05)' : 'rgba(0,0,0,0.05)')
  bg.setAttribute('rx', '8')
  svg.appendChild(bg)

  // 计算数据点
  const maxValue = Math.max(...props.data)
  const minValue = Math.min(...props.data)
  const range = maxValue - minValue || 1
  
  const xStep = Math.max(props.data.length - 1, 1)
  const points = props.data.map((value, index) => {
    const x = 50 + (index * 300) / xStep
    const y = 150 - ((value - minValue) / range) * 100
    return `${x},${y}`
  }).join(' ')

  // 创建渐变
  const defs = document.createElementNS('http://www.w3.org/2000/svg', 'defs')
  const gradient = document.createElementNS('http://www.w3.org/2000/svg', 'linearGradient')
  gradient.setAttribute('id', 'lineGradient')
  gradient.setAttribute('x1', '0%')
  gradient.setAttribute('x2', '100%')
  
  const stop1 = document.createElementNS('http://www.w3.org/2000/svg', 'stop')
  stop1.setAttribute('offset', '0%')
  stop1.setAttribute('stop-color', '#00d4aa')
  
  const stop2 = document.createElementNS('http://www.w3.org/2000/svg', 'stop')
  stop2.setAttribute('offset', '100%')
  stop2.setAttribute('stop-color', '#409eff')
  
  gradient.appendChild(stop1)
  gradient.appendChild(stop2)
  defs.appendChild(gradient)
  svg.appendChild(defs)

  // 创建线条
  const polyline = document.createElementNS('http://www.w3.org/2000/svg', 'polyline')
  polyline.setAttribute('points', points)
  polyline.setAttribute('fill', 'none')
  polyline.setAttribute('stroke', 'url(#lineGradient)')
  polyline.setAttribute('stroke-width', '3')
  polyline.setAttribute('stroke-linecap', 'round')
  polyline.setAttribute('stroke-linejoin', 'round')
  svg.appendChild(polyline)

  // 添加数据点
  props.data.forEach((value, index) => {
    const x = 50 + (index * 300) / xStep
    const y = 150 - ((value - minValue) / range) * 100
    
    const label = props.labels[index] ?? ''
    const circle = document.createElementNS('http://www.w3.org/2000/svg', 'circle')
    circle.setAttribute('cx', x.toString())
    circle.setAttribute('cy', y.toString())
    circle.setAttribute('r', '6')
    circle.setAttribute('fill', '#00d4aa')
    circle.setAttribute('stroke', props.darkMode ? '#1a2332' : '#ffffff')
    circle.setAttribute('stroke-width', '2')
    circle.style.cursor = 'pointer'
    
    // 悬停/点击显示坐标信息
    const showPointTooltip = () => {
      circle.setAttribute('r', '8')
      showTooltip(label, value, x, y)
    }
    const hidePointTooltip = () => {
      circle.setAttribute('r', '6')
      hideTooltip()
    }
    circle.addEventListener('mouseenter', showPointTooltip)
    circle.addEventListener('mouseleave', hidePointTooltip)
    circle.addEventListener('click', (e) => {
      e.stopPropagation()
      showPointTooltip()
    })
    
    svg.appendChild(circle)
  })

  // 添加网格线
  for (let i = 0; i <= 4; i++) {
    const y = 40 + i * 25
    const line = document.createElementNS('http://www.w3.org/2000/svg', 'line')
    line.setAttribute('x1', '50')
    line.setAttribute('y1', y.toString())
    line.setAttribute('x2', '350')
    line.setAttribute('y2', y.toString())
    line.setAttribute('stroke', props.darkMode ? 'rgba(255,255,255,0.1)' : 'rgba(0,0,0,0.1)')
    line.setAttribute('stroke-width', '1')
    svg.insertBefore(line, polyline)
  }

  // 添加横轴坐标
  const labelCount = Math.min(props.labels.length, props.data.length)
  if (labelCount > 0) {
    const step = props.data.length > 1 ? (props.data.length - 1) : 1
    props.labels.forEach((label, index) => {
      if (index >= labelCount) return
      const x = 50 + (index * 300) / step
      const text = document.createElementNS('http://www.w3.org/2000/svg', 'text')
      text.setAttribute('x', x.toString())
      text.setAttribute('y', '175')
      text.setAttribute('text-anchor', 'middle')
      text.setAttribute('font-size', '11')
      text.setAttribute('fill', props.darkMode ? 'rgba(255,255,255,0.6)' : 'rgba(0,0,0,0.6)')
      text.textContent = label
      svg.appendChild(text)
    })
  }

  container.appendChild(svg)
  container.removeEventListener('mouseleave', hideTooltip)
  container.addEventListener('mouseleave', hideTooltip)
}

// 监听数据变化
watch([() => props.data, () => props.labels, () => props.darkMode], () => {
  createChart()
}, { deep: true })

onMounted(() => {
  createChart()
})
</script>

<style scoped>
.trend-chart {
  position: relative;
  width: 100%;
  height: v-bind(height);
  border-radius: 8px;
  overflow: visible;
  background: rgba(255, 255, 255, 0.05);
}

.chart-inner {
  width: 100%;
  height: 100%;
  border-radius: 8px;
  overflow: hidden;
}

.chart-tooltip {
  position: absolute;
  z-index: 100;
  padding: 8px 12px;
  border-radius: 8px;
  font-size: 12px;
  line-height: 1.5;
  white-space: nowrap;
  pointer-events: none;
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.15);
}

.chart-tooltip:not(.dark) {
  background: #fff;
  color: #333;
  border: 1px solid #e4e7ed;
}

.chart-tooltip.dark {
  background: rgba(12, 20, 38, 0.95);
  color: #e8eaed;
  border: 1px solid rgba(0, 212, 170, 0.3);
}

.chart-tooltip .tooltip-label {
  font-weight: 600;
  color: #00d4aa;
  margin-bottom: 4px;
}

.chart-tooltip .tooltip-value {
  font-size: 11px;
  opacity: 0.9;
}
</style>