<template>
  <div class="screen-root">
    <!-- 顶部标题栏 -->
    <header class="screen-header">
      <div class="flex items-center gap-md">
        <div class="header-logo">
          <span class="material-symbols-outlined text-white">analytics</span>
        </div>
        <div>
          <h1 class="screen-title">数智瞭望系统</h1>
          <p class="screen-subtitle">DATA INTELLIGENCE OVERVIEW</p>
        </div>
      </div>
      <div class="flex items-center gap-lg">
        <div class="header-stat">
          <span class="header-stat-label">累计采集</span>
          <span class="header-stat-value" style="color:#0891b2">{{ formatNumber(stats.total) }}</span>
        </div>
        <div class="header-divider"></div>
        <div class="header-stat">
          <span class="header-stat-label">深度采集</span>
          <span class="header-stat-value" style="color:#16a34a">{{ stats.deep_completed || 0 }}</span>
        </div>
        <div class="header-divider"></div>
        <div class="header-stat">
          <span class="header-stat-label">{{ currentTime }}</span>
        </div>
        <button @click="loadStats" :disabled="loading" class="header-btn">
          <span class="material-symbols-outlined text-[16px]" :class="{ 'animate-spin': loading }">refresh</span>
          {{ loading ? '加载中' : '刷新' }}
        </button>
        <button @click="toggleFullscreen" class="header-btn">
          <span class="material-symbols-outlined text-[16px]">fullscreen</span>
        </button>
      </div>
    </header>

    <!-- 主体内容 -->
    <div class="screen-body">
      <!-- 左侧面板 -->
      <aside class="side-panel">
        <!-- 核心指标 -->
        <div class="panel">
          <div class="panel-header">
            <span class="material-symbols-outlined">monitoring</span>
            <span>核心指标</span>
          </div>
          <div class="panel-body space-y-sm">
            <div class="metric-card">
              <div class="metric-icon icon-blue"><span class="material-symbols-outlined text-[20px]">inventory_2</span></div>
              <div class="flex-1">
                <p class="metric-label">累计入库</p>
                <p class="metric-value" style="color:#2563eb">{{ formatNumber(stats.total) }} <span class="metric-unit">条</span></p>
              </div>
            </div>
            <div class="metric-card">
              <div class="metric-icon icon-green"><span class="material-symbols-outlined text-[20px]">task_alt</span></div>
              <div class="flex-1">
                <p class="metric-label">已保存</p>
                <p class="metric-value" style="color:#16a34a">{{ formatNumber(stats.saved) }} <span class="metric-unit">条</span></p>
              </div>
            </div>
            <div class="metric-card">
              <div class="metric-icon icon-purple"><span class="material-symbols-outlined text-[20px]">auto_awesome</span></div>
              <div class="flex-1">
                <p class="metric-label">深度采集覆盖</p>
                <p class="metric-value" style="color:#9333ea">{{ deepCoverage }}<span class="metric-unit">%</span></p>
              </div>
            </div>
            <div class="metric-card">
              <div class="metric-icon icon-amber"><span class="material-symbols-outlined text-[20px]">location_on</span></div>
              <div class="flex-1">
                <p class="metric-label">涉及地点</p>
                <p class="metric-value" style="color:#d97706">{{ (stats.locations || []).length }} <span class="metric-unit">个</span></p>
              </div>
            </div>
          </div>
        </div>

        <!-- 7天趋势 -->
        <div class="panel">
          <div class="panel-header">
            <span class="material-symbols-outlined">trending_up</span>
            <span>7天采集趋势</span>
          </div>
          <div class="panel-body">
            <div class="trend-chart" v-if="stats.trend && stats.trend.length">
              <div v-for="(t, i) in stats.trend" :key="i" class="trend-bar-col">
                <div class="trend-bar" :style="{ height: Math.max(4, t.count * 3) + 'px' }" :title="`${t.date}: ${t.count}条`"></div>
                <span class="trend-label">{{ t.date.split('-')[1] }}</span>
              </div>
            </div>
            <div v-else class="empty-text">暂无趋势数据</div>
          </div>
        </div>

        <!-- 数据源分布 -->
        <div class="panel flex-1">
          <div class="panel-header">
            <span class="material-symbols-outlined">database</span>
            <span>数据来源分布</span>
          </div>
          <div class="panel-body space-y-sm">
            <div v-for="source in sourcesDistribution" :key="source.name">
              <div class="flex justify-between items-center mb-1">
                <span class="flex items-center gap-xs text-source-name">
                  <span class="w-2 h-2 rounded-full" :style="{ background: source.color }"></span>
                  {{ source.name }}
                </span>
                <span class="source-percent">{{ source.percent }}%</span>
              </div>
              <div class="progress-bar">
                <div class="progress-fill" :style="{ width: source.percent + '%', background: source.color }"></div>
              </div>
            </div>
            <div v-if="sourcesDistribution.length === 0" class="empty-text">暂无数据</div>
          </div>
        </div>
      </aside>

      <!-- 中央 3D 地球区域 -->
      <main class="globe-area">
        <div class="globe-panel">
          <div class="globe-title-bar">
            <div class="flex items-center gap-sm">
              <span class="material-symbols-outlined" style="color:#0891b2">public</span>
              <span class="globe-title-text">全球数据动态分布</span>
              <span class="badge">3D</span>
            </div>
            <div class="flex items-center gap-md legend-bar">
              <span class="flex items-center gap-xs"><span class="dot dot-red"></span>高频</span>
              <span class="flex items-center gap-xs"><span class="dot dot-amber"></span>中频</span>
              <span class="flex items-center gap-xs"><span class="dot dot-blue"></span>低频</span>
            </div>
          </div>
          <div class="globe-canvas-wrapper">
            <div ref="globeChart" class="globe-canvas"></div>
            <div v-if="!globeReady && !globeError" class="globe-loading">
              <span class="material-symbols-outlined text-[40px] globe-loading-icon">progress_activity</span>
              <p class="globe-loading-text">正在加载3D地球...</p>
            </div>
            <div v-if="globeError" class="globe-loading">
              <span class="material-symbols-outlined" style="color:#ef4444">error</span>
              <p class="globe-loading-text" style="color:#ef4444">{{ globeError }}</p>
            </div>
            <!-- 浮动信息卡 -->
            <div class="globe-info-card" v-if="globeReady">
              <div class="info-row">
                <span class="info-label"><span class="dot dot-green"></span>深度完成</span>
                <span class="info-value" style="color:#16a34a">{{ stats.deep_completed || 0 }}</span>
              </div>
              <div class="info-row">
                <span class="info-label"><span class="dot dot-amber"></span>待处理</span>
                <span class="info-value" style="color:#d97706">{{ stats.pending || 0 }}</span>
              </div>
              <div class="info-row">
                <span class="info-label"><span class="dot dot-cyan"></span>标记地点</span>
                <span class="info-value" style="color:#0891b2">{{ (stats.locations || []).length }}</span>
              </div>
            </div>
          </div>
        </div>
      </main>

      <!-- 右侧面板 -->
      <aside class="side-panel">
        <!-- 采集地点排行 -->
        <div class="panel">
          <div class="panel-header">
            <span class="material-symbols-outlined">location_on</span>
            <span>采集地点排行</span>
          </div>
          <div class="panel-body space-y-xs" style="max-height: 200px; overflow-y: auto;">
            <div v-for="(loc, i) in (stats.locations || []).slice(0, 15)" :key="loc.name" class="rank-row">
              <span class="rank-num" :class="{ 'rank-top': i < 3 }">{{ i + 1 }}</span>
              <span class="rank-name">{{ loc.name }}</span>
              <div class="rank-bar-wrap">
                <div class="rank-bar" :style="{ width: getLocationBarWidth(loc.value) + '%', background: getLocationColor(loc.value) }"></div>
              </div>
              <span class="rank-value">{{ loc.value }}</span>
            </div>
            <div v-if="(stats.locations || []).length === 0" class="empty-text">暂无地点数据</div>
          </div>
        </div>

        <!-- 主题分布 -->
        <div class="panel">
          <div class="panel-header">
            <span class="material-symbols-outlined">topic</span>
            <span>主题分布</span>
          </div>
          <div class="panel-body">
            <div class="tag-cloud">
              <span v-for="topic in stats.topics || []" :key="topic.name" class="topic-tag"
                :style="{ background: getTopicColor(topic.value) + '15', color: getTopicColor(topic.value), borderColor: getTopicColor(topic.value) + '30' }">
                {{ topic.name }} <b>{{ topic.value }}</b>
              </span>
            </div>
            <div v-if="(stats.topics || []).length === 0" class="empty-text">暂无主题数据</div>
          </div>
        </div>

        <!-- 文本热词 -->
        <div class="panel flex-1">
          <div class="panel-header">
            <span class="material-symbols-outlined">cloud</span>
            <span>实时文本热词</span>
          </div>
          <div class="panel-body word-cloud-area">
            <span v-for="word in hotWordsDisplay" :key="word.name"
              class="word-cloud-item"
              :class="getWordSizeClass(word.size)"
              :style="{ color: getWordColor(word.size) }"
              :title="`出现 ${word.value} 次`">
              {{ word.name }}
            </span>
            <div v-if="hotWordsDisplay.length === 0" class="empty-text">
              暂无热词数据<br><span class="text-xs opacity-60">请先进行智能深度采集</span>
            </div>
          </div>
        </div>

        <!-- 机构分布 -->
        <div class="panel">
          <div class="panel-header">
            <span class="material-symbols-outlined">corporate_fare</span>
            <span>机构分布</span>
          </div>
          <div class="panel-body space-y-xs" style="max-height: 120px; overflow-y: auto;">
            <div v-for="org in stats.organizations || []" :key="org.name" class="rank-row">
              <span class="rank-name truncate flex-1">{{ org.name }}</span>
              <div class="rank-bar-wrap">
                <div class="rank-bar" :style="{ width: getOrgBarWidth(org.value) + '%', background: '#9333ea' }"></div>
              </div>
              <span class="rank-value">{{ org.value }}</span>
            </div>
            <div v-if="(stats.organizations || []).length === 0" class="empty-text">暂无机构数据</div>
          </div>
        </div>
      </aside>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, onUnmounted, watch, nextTick } from 'vue'
import * as echarts from 'echarts'
import 'echarts-gl'
import { resolveLocations } from '../utils/geoLocations'

const API_BASE = 'http://localhost:8001/api/admin/crawl'
const token = () => sessionStorage.getItem('admin_token')
const headers = () => ({ 'Authorization': `Bearer ${token()}`, 'Content-Type': 'application/json' })

// ==================== 状态 ====================
const globeChart = ref(null)
const globeReady = ref(false)
const globeError = ref('')
let globeEcharts = null
let textureEcharts = null
let textureContainer = null
let worldMapLoaded = false

const currentTime = ref('--:--:--')
const loading = ref(false)
let timer = null
let refreshTimer = null

const stats = ref({
  total: 0, saved: 0, pending: 0, deep_completed: 0, sources_count: 0,
  hot_words: [], locations: [], topics: [], organizations: [],
  sources_distribution: [], trend: [],
})

// ==================== 计算属性 ====================
const sourcesDistribution = computed(() => (stats.value.sources_distribution || []).slice(0, 5))
const hotWordsDisplay = computed(() => (stats.value.hot_words || []).slice(0, 20))
const deepCoverage = computed(() => stats.value.total ? ((stats.value.deep_completed / stats.value.total) * 100).toFixed(1) : 0)
const highFreqLocations = computed(() => (stats.value.locations || []).filter(l => l.value >= 2))

// ==================== 工具函数 ====================
function formatNumber(n) { return n ? n.toLocaleString() : '0' }
function getWordSizeClass(size) {
  return { 1: 'text-sm', 2: 'text-base font-medium', 3: 'text-lg font-semibold', 4: 'text-xl font-bold', 5: 'text-2xl font-extrabold' }[size] || 'text-sm'
}
function getWordColor(size) {
  return { 1: '#64748b', 2: '#475569', 3: '#0e7490', 4: '#0891b2', 5: '#06b6d4' }[size] || '#64748b'
}
function getOrgBarWidth(value) {
  const max = Math.max(...(stats.value.organizations || []).map(o => o.value), 1)
  return (value / max) * 100
}
function getLocationBarWidth(value) {
  const max = Math.max(...(stats.value.locations || []).map(l => l.value), 1)
  return (value / max) * 100
}
function getLocationColor(value) {
  const max = Math.max(...(stats.value.locations || []).map(l => l.value), 1)
  const r = value / max
  if (r > 0.66) return '#ef4444'
  if (r > 0.33) return '#f59e0b'
  return '#3b82f6'
}
function getTopicColor(value) {
  const colors = ['#0891b2', '#4f46e5', '#7c3aed', '#db2777', '#dc2626', '#ea580c', '#16a34a', '#0ea5e9']
  const max = Math.max(...(stats.value.topics || []).map(t => t.value), 1)
  return colors[Math.min(Math.floor((value / max) * colors.length), colors.length - 1)]
}

// ==================== 3D 地球 ====================
let worldGeoJson = null

async function loadWorldMap() {
  if (worldMapLoaded) return true
  try {
    const res = await fetch('/world.json')
    if (!res.ok) throw new Error('地图加载失败: ' + res.status)
    worldGeoJson = await res.json()
    echarts.registerMap('world', worldGeoJson)
    worldMapLoaded = true
    return true
  } catch (e) {
    console.warn('[Globe] 无法加载世界地图:', e.message)
    return false
  }
}

// 直接用Canvas 2D API从GeoJSON绘制世界地图纹理（不依赖echarts隐藏实例）
function drawWorldTexture() {
  const W = 2048, H = 1024
  const canvas = document.createElement('canvas')
  canvas.width = W
  canvas.height = H
  const ctx = canvas.getContext('2d')

  // 海洋背景
  ctx.fillStyle = '#cfe0f5'
  ctx.fillRect(0, 0, W, H)

  if (!worldGeoJson || !worldGeoJson.features) return canvas

  // 经纬度 -> canvas坐标（等距圆柱投影）
  function lonToX(lon) { return ((lon + 180) / 360) * W }
  function latToY(lat) { return ((90 - lat) / 180) * H }

  function drawPolygon(coords) {
    ctx.beginPath()
    for (let i = 0; i < coords.length; i++) {
      const x = lonToX(coords[i][0])
      const y = latToY(coords[i][1])
      if (i === 0) ctx.moveTo(x, y)
      else ctx.lineTo(x, y)
    }
    ctx.closePath()
    ctx.fillStyle = '#8bb8e0'
    ctx.fill()
    ctx.strokeStyle = '#5a9fd4'
    ctx.lineWidth = 1
    ctx.stroke()
  }

  function drawGeometry(geom) {
    if (geom.type === 'Polygon') {
      for (const ring of geom.coordinates) {
        drawPolygon(ring)
      }
    } else if (geom.type === 'MultiPolygon') {
      for (const poly of geom.coordinates) {
        for (const ring of poly) {
          drawPolygon(ring)
        }
      }
    }
  }

  for (const feature of worldGeoJson.features) {
    if (feature.geometry) {
      drawGeometry(feature.geometry)
    }
  }

  return canvas
}

async function initGlobe() {
  if (!globeChart.value) return

  try {
    const hasMap = await loadWorldMap()

    globeEcharts = echarts.init(globeChart.value, null, { renderer: 'webgl' })

    // 使用 geo3D 直接渲染3D地图（不依赖 globe + baseTexture）
    const option = {
      backgroundColor: 'transparent',
      geo3D: {
        map: 'world',
        shading: 'realistic',
        realisticMaterial: {
          roughness: 0.5,
          metalness: 0
        },
        environment: '#001133',
        itemStyle: {
          color: '#1e3a5f',
          borderColor: '#4a90d9',
          borderWidth: 0.5,
          opacity: 0.95
        },
        emphasis: {
          itemStyle: { color: '#2a5a8f' },
          label: { show: false }
        },
        label: { show: false },
        light: {
          main: {
            intensity: 1.5,
            shadow: false,
            alpha: 30
          },
          ambient: {
            intensity: 0.6
          }
        },
        viewControl: {
          autoRotate: true,
          autoRotateAfterStill: 8,
          autoRotateSpeed: 6,
          distance: 120,
          alpha: 30,
          beta: 0
        }
      },
      series: [
        {
          id: 'scatter',
          type: 'scatter3D',
          coordinateSystem: 'geo3D',
          blendMode: 'lighter',
          data: [],
          symbolSize: 12,
          itemStyle: { color: '#06b6d4', opacity: 0.9, borderColor: '#fff', borderWidth: 1 }
        },
        {
          id: 'bar',
          type: 'bar3D',
          coordinateSystem: 'geo3D',
          shading: 'lambert',
          data: [],
          barSize: 0.4,
          label: { show: false },
          itemStyle: { color: '#06b6d4', opacity: 0.5 }
        }
      ]
    }

    globeEcharts.setOption(option)
    globeReady.value = true
    window.addEventListener('resize', handleGlobeResize)

    // 地球初始化完成后，如果数据已加载，立即更新标记点
    if (stats.value.locations && stats.value.locations.length > 0) {
      updateGlobePoints()
    }
  } catch (e) {
    console.error('[Globe] init failed:', e)
    globeError.value = '3D地球初始化失败: ' + e.message
  }
}

function updateGlobePoints() {
  if (!globeEcharts) return
  const resolved = resolveLocations(stats.value.locations || [])

  if (resolved.length === 0) {
    globeEcharts.setOption({
      series: [{ id: 'scatter', data: [] }, { id: 'bar', data: [] }]
    }, true)
    return
  }

  const maxValue = Math.max(...resolved.map(p => p.value), 1)
  const getColor = (value) => {
    const r = value / maxValue
    if (r > 0.66) return '#ef4444'
    if (r > 0.33) return '#f59e0b'
    return '#3b82f6'
  }

  const scatterData = resolved.map(p => ({
    name: p.names.join(', '),
    value: [...p.coords, p.value]
  }))
  const barData = resolved.map(p => ({
    name: p.names.join(', '),
    value: [...p.coords, p.value * 0.8]
  }))
  const colors = resolved.map(p => getColor(p.value))

  globeEcharts.setOption({
    series: [
      {
        id: 'scatter',
        data: scatterData,
        symbolSize: function (val) {
          return 8 + (val[2] / maxValue) * 18
        },
        itemStyle: {
          color: function (p) { return colors[p.dataIndex] || '#3b82f6' },
          opacity: 0.9,
          borderColor: '#ffffff',
          borderWidth: 1.5
        },
        label: {
          show: true,
          formatter: function (p) { return p.data.name },
          position: 'top',
          textStyle: {
            color: '#1e40af',
            fontSize: 11,
            backgroundColor: 'rgba(255, 255, 255, 0.9)',
            padding: [3, 8],
            borderRadius: 4,
            borderWidth: 0
          }
        }
      },
      {
        id: 'bar',
        data: barData,
        barSize: 0.4,
        itemStyle: {
          color: function (p) {
            const v = resolved[p.dataIndex] ? resolved[p.dataIndex].value : 1
            return getColor(v)
          },
          opacity: 0.5
        }
      }
    ]
  })
}

function handleGlobeResize() {
  if (globeEcharts) globeEcharts.resize()
}

// 监听 locations 变化
watch(() => stats.value.locations, () => {
  if (globeEcharts) updateGlobePoints()
}, { deep: true })

// ==================== 数据加载 ====================
async function loadStats() {
  loading.value = true
  try {
    const res = await fetch(`${API_BASE}/dashboard/stats`, { headers: headers() })
    const data = await res.json()
    if (data.code === 200) {
      stats.value = data.data
      nextTick(() => {
        if (globeEcharts) updateGlobePoints()
      })
    }
  } catch (e) {
    console.error('加载统计失败:', e)
  } finally {
    loading.value = false
  }
}

function toggleFullscreen() {
  if (!document.fullscreenElement) {
    document.documentElement.requestFullscreen?.()
  } else {
    document.exitFullscreen?.()
  }
}

// ==================== 生命周期 ====================
onMounted(() => {
  timer = setInterval(() => {
    currentTime.value = new Date().toLocaleString('zh-CN', { hour12: false })
  }, 1000)
  currentTime.value = new Date().toLocaleString('zh-CN', { hour12: false })

  nextTick(() => { initGlobe() })
  loadStats()
  refreshTimer = setInterval(loadStats, 5 * 60 * 1000)
})

onUnmounted(() => {
  clearInterval(timer)
  clearInterval(refreshTimer)
  window.removeEventListener('resize', handleGlobeResize)
  if (globeEcharts) { globeEcharts.dispose(); globeEcharts = null }
  if (textureEcharts) { textureEcharts.dispose(); textureEcharts = null }
  if (textureContainer && textureContainer.parentNode) {
    textureContainer.parentNode.removeChild(textureContainer)
  }
})
</script>

<style scoped>
.screen-root {
  display: flex;
  flex-direction: column;
  height: 100%;
  min-height: calc(100vh - 100px);
  background: #f0f4f8;
  border-radius: 16px;
  overflow: hidden;
  font-family: 'Inter', sans-serif;
}

/* ==================== 顶部标题栏 ==================== */
.screen-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 12px 24px;
  background: linear-gradient(135deg, #ffffff 0%, #f0f7ff 100%);
  border-bottom: 1px solid #dbe7f3;
  flex-shrink: 0;
}
.header-logo {
  width: 40px; height: 40px;
  border-radius: 10px;
  background: linear-gradient(135deg, #3b82f6, #06b6d4);
  display: flex; align-items: center; justify-content: center;
  box-shadow: 0 2px 12px rgba(59, 130, 246, 0.3);
}
.header-logo .material-symbols-outlined { color: white; font-size: 22px; }
.screen-title {
  font-size: 20px; font-weight: 800;
  color: #1e3a5f; letter-spacing: 1px;
  line-height: 1.2;
}
.screen-subtitle {
  font-size: 10px; color: #94a3b8;
  letter-spacing: 2px;
}
.header-stat {
  display: flex; flex-direction: column; align-items: flex-end;
}
.header-stat-label {
  font-size: 11px; color: #94a3b8;
}
.header-stat-value {
  font-size: 22px; font-weight: 700;
  font-family: 'Inter', monospace;
  line-height: 1.2;
}
.header-divider {
  width: 1px; height: 32px;
  background: #dbe7f3;
}
.header-btn {
  display: flex; align-items: center; gap: 4px;
  padding: 6px 12px;
  border-radius: 8px;
  background: #eff6ff;
  border: 1px solid #dbeafe;
  color: #2563eb;
  font-size: 13px; font-weight: 500;
  cursor: pointer;
  transition: all 0.2s;
}
.header-btn:hover {
  background: #dbeafe;
  border-color: #93c5fd;
}
.header-btn:disabled { opacity: 0.5; cursor: not-allowed; }

/* ==================== 主体布局 ==================== */
.screen-body {
  display: grid;
  grid-template-columns: 260px 1fr 260px;
  gap: 12px;
  padding: 12px;
  flex: 1;
  overflow: hidden;
  min-height: 0;
}

.side-panel {
  display: flex;
  flex-direction: column;
  gap: 12px;
  min-height: 0;
  overflow: hidden;
}

/* ==================== 面板通用样式 ==================== */
.panel {
  background: rgba(255, 255, 255, 0.95);
  border: 1px solid #e2e8f0;
  border-radius: 12px;
  overflow: hidden;
  display: flex;
  flex-direction: column;
  box-shadow: 0 1px 6px rgba(0, 0, 0, 0.04);
}
.panel-header {
  display: flex;
  align-items: center;
  gap: 6px;
  padding: 10px 14px;
  font-size: 13px;
  font-weight: 600;
  color: #475569;
  border-bottom: 1px solid #f1f5f9;
  background: #f8fafc;
}
.panel-header .material-symbols-outlined { font-size: 18px; color: #3b82f6; }
.panel-body {
  padding: 12px 14px;
  flex: 1;
  overflow: hidden;
}
.panel.flex-1 { flex: 1; min-height: 0; }

/* ==================== 指标卡片 ==================== */
.metric-card {
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 10px 12px;
  background: #f8fafc;
  border-radius: 8px;
  border: 1px solid #f1f5f9;
}
.metric-icon {
  width: 36px; height: 36px;
  border-radius: 8px;
  display: flex; align-items: center; justify-content: center;
}
.icon-blue { background: #dbeafe; }
.icon-green { background: #dcfce7; }
.icon-purple { background: #f3e8ff; }
.icon-amber { background: #fef3c7; }
.metric-icon .material-symbols-outlined { color: #64748b; }
.metric-label { font-size: 11px; color: #94a3b8; }
.metric-value { font-size: 22px; font-weight: 700; font-family: monospace; line-height: 1.2; }
.metric-unit { font-size: 12px; font-weight: 400; color: #94a3b8; }

/* ==================== 趋势图 ==================== */
.trend-chart {
  display: flex;
  align-items: flex-end;
  justify-content: space-between;
  height: 80px;
  gap: 4px;
}
.trend-bar-col {
  display: flex; flex-direction: column; align-items: center; gap: 4px;
  flex: 1;
}
.trend-bar {
  width: 100%;
  background: linear-gradient(180deg, #3b82f6, #0891b2);
  border-radius: 3px 3px 0 0;
  transition: height 0.5s ease;
}
.trend-label { font-size: 10px; color: #94a3b8; }

/* ==================== 进度条 ==================== */
.progress-bar {
  width: 100%; height: 4px;
  background: #f1f5f9;
  border-radius: 2px;
  overflow: hidden;
}
.progress-fill {
  height: 100%; border-radius: 2px;
  transition: width 0.7s ease;
}
.text-source-name { font-size: 13px; color: #334155; }
.source-percent { font-size: 13px; font-family: monospace; color: #64748b; }

/* ==================== 3D 地球区域 ==================== */
.globe-area {
  display: flex;
  flex-direction: column;
  min-height: 0;
}
.globe-panel {
  flex: 1;
  background: rgba(255, 255, 255, 0.95);
  border: 1px solid #e2e8f0;
  border-radius: 12px;
  overflow: hidden;
  display: flex;
  flex-direction: column;
  position: relative;
  box-shadow: 0 1px 6px rgba(0, 0, 0, 0.04);
}
.globe-title-bar {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 10px 16px;
  border-bottom: 1px solid #f1f5f9;
  background: #f8fafc;
}
.globe-title-text { font-size: 14px; font-weight: 600; color: #334155; }
.globe-canvas-wrapper {
  flex: 1;
  position: relative;
  min-height: 400px;
  background: linear-gradient(180deg, #f0f7ff 0%, #e8f0fe 100%);
}
.globe-canvas {
  width: 100%;
  height: 100%;
  min-height: 400px;
}
.globe-loading {
  position: absolute;
  inset: 0;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  pointer-events: none;
}
.globe-loading-icon { color: rgba(59, 130, 246, 0.3); animation: spin 1s linear infinite; }
@keyframes spin { to { transform: rotate(360deg); } }
.globe-loading-text { font-size: 13px; color: #94a3b8; margin-top: 8px; }
.badge {
  padding: 2px 8px;
  border-radius: 4px;
  background: #e0f2fe;
  color: #0284c7;
  font-size: 11px;
  font-weight: 600;
}
.legend-bar { font-size: 12px; color: #64748b; }
.dot {
  width: 6px; height: 6px;
  border-radius: 50%;
  display: inline-block;
}
.dot-red { background: #ef4444; }
.dot-amber { background: #f59e0b; }
.dot-blue { background: #3b82f6; }
.dot-green { background: #22c55e; }
.dot-cyan { background: #06b6d4; }

/* 浮动信息卡 */
.globe-info-card {
  position: absolute;
  top: 16px;
  right: 16px;
  background: rgba(255, 255, 255, 0.92);
  border: 1px solid #e2e8f0;
  border-radius: 10px;
  padding: 12px 16px;
  min-width: 160px;
  backdrop-filter: blur(8px);
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.06);
}
.info-row {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 4px 0;
  font-size: 13px;
}
.info-label {
  display: flex;
  align-items: center;
  gap: 6px;
  color: #64748b;
}
.info-value {
  font-family: monospace;
  font-weight: 700;
  font-size: 16px;
}

/* ==================== 排行列表 ==================== */
.rank-row {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 4px 0;
}
.rank-num {
  width: 20px; height: 20px;
  border-radius: 4px;
  display: flex; align-items: center; justify-content: center;
  font-size: 11px; font-weight: 700;
  background: #f1f5f9;
  color: #94a3b8;
  flex-shrink: 0;
}
.rank-top {
  background: #fef2f2;
  color: #ef4444;
}
.rank-name {
  font-size: 13px;
  color: #334155;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
  min-width: 0;
  flex-shrink: 1;
}
.rank-bar-wrap {
  flex: 1;
  height: 4px;
  background: #f1f5f9;
  border-radius: 2px;
  overflow: hidden;
  min-width: 40px;
}
.rank-bar {
  height: 100%;
  border-radius: 2px;
  transition: width 0.7s ease;
}
.rank-value {
  font-size: 12px;
  font-family: monospace;
  color: #94a3b8;
  width: 24px;
  text-align: right;
  flex-shrink: 0;
}

/* ==================== 主题标签 ==================== */
.tag-cloud {
  display: flex;
  flex-wrap: wrap;
  gap: 6px;
}
.topic-tag {
  padding: 4px 10px;
  border-radius: 6px;
  font-size: 12px;
  border: 1px solid;
  transition: transform 0.2s;
}
.topic-tag:hover { transform: scale(1.05); }
.topic-tag b { font-family: monospace; }

/* ==================== 词云 ==================== */
.word-cloud-area {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
  align-items: center;
  justify-content: center;
  align-content: center;
  overflow-y: auto;
}
.word-cloud-item {
  transition: all 0.3s;
  cursor: default;
  line-height: 1.4;
}
.word-cloud-item:hover {
  transform: scale(1.15);
  filter: drop-shadow(0 0 8px rgba(6, 182, 212, 0.3));
}

/* ==================== 空状态 ==================== */
.empty-text {
  text-align: center;
  color: #94a3b8;
  font-size: 13px;
  padding: 16px 0;
}
.space-y-sm > * + * { margin-top: 8px; }
.space-y-xs > * + * { margin-top: 4px; }
</style>
