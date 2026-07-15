<template>
  <div class="globe-container">
    <div ref="globeChart" class="globe-chart"></div>
    <div v-if="points.length === 0" class="empty-tip">
      <span class="material-symbols-outlined text-[48px] text-on-surface-variant/30">public</span>
      <p class="text-body-md text-on-surface-variant mt-xs">暂无地理标记数据</p>
      <p class="text-body-sm text-on-surface-variant/60">请先进行智能深度采集</p>
    </div>
    <!-- 图例 -->
    <div class="globe-legend" v-if="points.length > 0">
      <div class="legend-item">
        <span class="legend-dot bg-red-500"></span>
        <span class="text-label-md text-on-surface-variant">高频地点</span>
      </div>
      <div class="legend-item">
        <span class="legend-dot bg-amber-500"></span>
        <span class="text-label-md text-on-surface-variant">中频地点</span>
      </div>
      <div class="legend-item">
        <span class="legend-dot bg-blue-500"></span>
        <span class="text-label-md text-on-surface-variant">低频地点</span>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, onUnmounted, watch, nextTick } from 'vue'
import * as echarts from 'echarts'
import 'echarts-gl'
import { resolveLocations } from '../utils/geoLocations'

const props = defineProps({
  locations: {
    type: Array,
    default: () => []
  }
})

const globeChart = ref(null)
let chart = null

const points = ref([])

// 根据数据更新点位
function updatePoints() {
  const resolved = resolveLocations(props.locations || [])
  points.value = resolved
  console.log('[Globe3D] updatePoints - input locations:', props.locations?.length, 'resolved:', resolved.length)
  if (resolved.length > 0) {
    console.log('[Globe3D] first point:', resolved[0])
  }

  if (!chart) {
    console.warn('[Globe3D] chart not initialized yet')
    return
  }

  if (resolved.length === 0) {
    chart.setOption({
      series: [{ id: 'scatter', data: [] }, { id: 'bar', data: [] }]
    }, true)
    return
  }

  // 按value计算大小和颜色
  const maxValue = Math.max(...resolved.map(p => p.value), 1)
  
  // 散点数据
  const scatterData = resolved.map(p => ({
    name: p.names.join(', '),
    value: [...p.coords, p.value]
  }))

  // 柱状数据（地点的柱条高度表示频次）
  const barData = resolved.map(p => ({
    name: p.names.join(', '),
    value: [...p.coords, p.value * 0.5]  // 柱条高度
  }))

  // 颜色函数
  const getColor = (value) => {
    const ratio = value / maxValue
    if (ratio > 0.66) return '#ef4444'  // red-500
    if (ratio > 0.33) return '#f59e0b'  // amber-500
    return '#3b82f6'  // blue-500
  }

  const scatterColors = resolved.map(p => getColor(p.value))

  chart.setOption({
    series: [
      {
        id: 'scatter',
        type: 'scatter3D',
        data: scatterData,
        symbolSize: function (val) {
          const ratio = val[2] / maxValue
          return 10 + ratio * 20
        },
        itemStyle: {
          color: function (params) {
            return scatterColors[params.dataIndex] || '#3b82f6'
          },
          opacity: 0.9,
          borderColor: '#ffffff',
          borderWidth: 1
        },
        label: {
          show: true,
          formatter: function (params) {
            return params.data.name
          },
          position: 'top',
          textStyle: {
            color: '#1d4ed8',
            fontSize: 11,
            backgroundColor: 'rgba(255,255,255,0.85)',
            padding: [2, 6],
            borderRadius: 4
          }
        }
      },
      {
        id: 'bar',
        type: 'bar3D',
        data: barData,
        barSize: 0.3,
        shading: 'lambert',
        label: { show: false },
        itemStyle: {
          color: function (params) {
            const v = resolved[params.dataIndex] ? resolved[params.dataIndex].value : 1
            return getColor(v)
          },
          opacity: 0.6
        }
      }
    ]
  })
}

function initChart() {
  if (!globeChart.value) {
    console.error('[Globe3D] globeChart ref is null')
    return
  }

  try {
    // 3D 地球必须使用 WebGL 渲染器
    chart = echarts.init(globeChart.value, null, { renderer: 'webgl' })
    console.log('[Globe3D] chart initialized, container size:', globeChart.value.clientWidth, 'x', globeChart.value.clientHeight)
  } catch (e) {
    console.error('[Globe3D] echarts.init failed:', e)
    return
  }

  // 先尝试加载本地世界地图GeoJSON，然后用geo3D渲染3D地图
  fetch('/world.json')
    .then(res => res.json())
    .then(geoJson => {
      echarts.registerMap('world', geoJson)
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
          label: {
            show: false
          },
          emphasis: {
            itemStyle: {
              color: '#2a5a8f'
            }
          },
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
            autoRotateAfterStill: 10,
            autoRotateSpeed: 8,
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
            data: [],
            symbolSize: 15,
            itemStyle: { color: '#3b82f6', opacity: 0.9 }
          },
          {
            id: 'bar',
            type: 'bar3D',
            coordinateSystem: 'geo3D',
            shading: 'lambert',
            data: [],
            barSize: 0.3,
            label: { show: false },
            itemStyle: { color: '#3b82f6', opacity: 0.6 }
          }
        ]
      }
      try {
        chart.setOption(option)
      } catch (e) {
        console.error('[Globe3D] setOption failed:', e)
      }
      updatePoints()
    })
    .catch(err => {
      console.error('[Globe3D] 加载world.json失败，回退到纯色地球:', err)
      // 回退方案：使用globe + 纹理
      const option = {
        backgroundColor: 'transparent',
        globe: {
          globeTexture: 'https://echarts-maps.github.io/echarts-gl-doc/assets/world.jpg',
          baseColor: '#1e3a5f',
          shading: 'realistic',
          realisticMaterial: { roughness: 0.6, metalness: 0 },
          atmosphere: {
            show: true,
            offset: 5,
            color: '#3b82f6',
            glowPower: 3,
            innerGlowPower: 2
          },
          light: {
            main: { intensity: 1.2, shadow: false },
            ambient: { intensity: 0.3 }
          },
          viewControl: {
            autoRotate: true,
            autoRotateAfterStill: 10,
            autoRotateSpeed: 8,
            distance: 180,
            targetCoord: [116.40, 39.90]
          }
        },
        series: [
          {
            id: 'scatter',
            type: 'scatter3D',
            coordinateSystem: 'globe',
            data: [],
            symbolSize: 15,
            itemStyle: { color: '#3b82f6', opacity: 0.9 }
          },
          {
            id: 'bar',
            type: 'bar3D',
            coordinateSystem: 'globe',
            shading: 'lambert',
            data: [],
            barSize: 0.3,
            label: { show: false },
            itemStyle: { color: '#3b82f6', opacity: 0.6 }
          }
        ]
      }
      try {
        chart.setOption(option)
      } catch (e) {
        console.error('[Globe3D] setOption fallback failed:', e)
      }
      updatePoints()
    })
  
  // 响应窗口大小变化
  window.addEventListener('resize', handleResize)
}

function handleResize() {
  if (chart) chart.resize()
}

watch(() => props.locations, (newVal) => {
  console.log('[Globe3D] watch triggered, locations:', newVal?.length)
  updatePoints()
}, { deep: true, immediate: false })

onMounted(() => {
  nextTick(() => {
    initChart()
  })
})

onUnmounted(() => {
  window.removeEventListener('resize', handleResize)
  if (chart) {
    chart.dispose()
    chart = null
  }
})
</script>

<style scoped>
.globe-container {
  position: relative;
  width: 100%;
  height: 100%;
}

.globe-chart {
  width: 100%;
  height: 100%;
  min-height: 400px;
  min-width: 400px;
}

.empty-tip {
  position: absolute;
  top: 50%;
  left: 50%;
  transform: translate(-50%, -50%);
  text-align: center;
  pointer-events: none;
}

.globe-legend {
  position: absolute;
  bottom: 16px;
  left: 16px;
  display: flex;
  gap: 12px;
  padding: 8px 12px;
  background: rgba(255, 255, 255, 0.9);
  border-radius: 8px;
  backdrop-filter: blur(8px);
  border: 1px solid rgba(0, 55, 176, 0.1);
  z-index: 10;
}

.legend-item {
  display: flex;
  align-items: center;
  gap: 4px;
}

.legend-dot {
  width: 8px;
  height: 8px;
  border-radius: 50%;
  display: inline-block;
}
</style>
