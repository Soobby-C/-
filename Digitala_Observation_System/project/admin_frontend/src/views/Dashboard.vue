<template>
  <div>
    <!-- Page Header -->
    <div class="flex items-end justify-between mb-xl">
      <div>
        <h2 class="text-headline-lg text-on-surface">管理概览</h2>
        <p class="text-body-lg text-on-surface-variant mt-sm">系统运行状态与核心数据简报</p>
      </div>
      <div class="flex items-center gap-sm">
        <button @click="loadAll" class="px-md py-sm bg-primary text-on-primary rounded-lg text-body-md font-medium hover:shadow-lg transition-all active:scale-95">
          <span class="material-symbols-outlined text-[16px] align-middle mr-xs">refresh</span>刷新数据
        </button>
      </div>
    </div>

    <!-- Stats Cards -->
    <div class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-gutter mb-lg">
      <div v-for="stat in stats" :key="stat.label" class="bg-surface-container-lowest p-md rounded-xl border border-outline-variant shadow-sm flex items-center gap-md">
        <div class="w-12 h-12 rounded-lg flex items-center justify-center" :class="stat.bgClass">
          <span class="material-symbols-outlined" :class="stat.iconClass">{{ stat.icon }}</span>
        </div>
        <div>
          <p class="text-label-md text-on-surface-variant">{{ stat.label }}</p>
          <p class="text-headline-sm text-on-surface font-bold">{{ stat.value }}</p>
        </div>
      </div>
    </div>

    <!-- Charts Row -->
    <div class="grid grid-cols-1 lg:grid-cols-3 gap-gutter mb-lg">
      <!-- Data Trend Chart -->
      <div class="lg:col-span-2 bg-surface-container-lowest rounded-xl border border-outline-variant shadow-sm p-md">
        <div class="flex items-center justify-between mb-md border-b border-outline-variant pb-sm">
          <h3 class="text-title-lg text-on-surface">数据采集趋势</h3>
          <div class="flex gap-sm">
            <button @click="trendRange = 7" :class="trendRange === 7 ? 'bg-primary text-on-primary' : 'bg-surface-container-high text-on-surface-variant'" class="px-sm py-xs text-label-md rounded">7天</button>
            <button @click="trendRange = 30" :class="trendRange === 30 ? 'bg-primary text-on-primary' : 'bg-surface-container-high text-on-surface-variant'" class="px-sm py-xs text-label-md rounded hover:bg-surface-container">30天</button>
          </div>
        </div>
        <div v-if="chartData.length" class="h-[240px] flex items-end gap-sm px-sm">
          <div v-for="(val, i) in chartData" :key="i" class="flex-1 flex flex-col items-center gap-xs">
            <div class="w-full bg-primary/20 rounded-t-sm relative" :style="{ height: Math.max(2, val * 1.5) + 'px' }">
              <div class="absolute bottom-0 w-full bg-primary rounded-t-sm" :style="{ height: Math.max(2, val) + 'px' }"></div>
            </div>
            <span class="text-label-md text-on-surface-variant">{{ chartLabels[i] }}</span>
          </div>
        </div>
        <div v-else class="h-[240px] flex items-center justify-center text-on-surface-variant">
          <span class="text-body-md">暂无采集数据</span>
        </div>
      </div>

      <!-- System Status -->
      <div class="bg-surface-container-lowest rounded-xl border border-outline-variant shadow-sm p-md">
        <h3 class="text-title-lg text-on-surface mb-md border-b border-outline-variant pb-sm">系统状态</h3>
        <div class="space-y-md">
          <div v-for="item in systemStatus" :key="item.label" class="flex items-center justify-between">
            <div class="flex items-center gap-sm">
              <span class="material-symbols-outlined text-[20px]" :class="item.iconClass">{{ item.icon }}</span>
              <span class="text-body-md text-on-surface">{{ item.label }}</span>
            </div>
            <span class="px-sm py-xs rounded-full text-label-md font-medium" :class="item.statusClass">{{ item.status }}</span>
          </div>
        </div>
      </div>
    </div>

    <!-- Recent Activities -->
    <div class="bg-surface-container-lowest rounded-xl border border-outline-variant shadow-sm">
      <div class="p-md border-b border-outline-variant flex items-center justify-between">
        <h3 class="text-title-lg text-on-surface">最近活动</h3>
      </div>
      <div class="divide-y divide-outline-variant">
        <div v-if="!recentActivities.length" class="px-lg py-xl text-center text-on-surface-variant text-body-md">
          暂无最近活动
        </div>
        <div v-for="activity in recentActivities" :key="activity.id" class="px-lg py-md flex items-center gap-md hover:bg-surface-container-low transition-colors">
          <div class="w-10 h-10 rounded-lg flex items-center justify-center" :class="activity.bgClass">
            <span class="material-symbols-outlined text-[20px]" :class="activity.iconClass">{{ activity.icon }}</span>
          </div>
          <div class="flex-1">
            <p class="text-body-md text-on-surface font-medium">{{ activity.title }}</p>
            <p class="text-label-md text-on-surface-variant">{{ activity.desc }}</p>
          </div>
          <span class="text-label-md text-on-surface-variant">{{ activity.time }}</span>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, watch } from 'vue'

const API_BASE = 'http://localhost:8001/api/admin'
const RBAC_API = 'http://localhost:8001/api/admin/rbac'
const CRAWL_API = 'http://localhost:8001/api/admin/crawl'
const token = () => sessionStorage.getItem('admin_token') || ''
const headers = () => ({ 'Authorization': `Bearer ${token()}` })

// 各模块统计数据
const userTotal = ref(0)
const crawlTotal = ref(0)
const crawlPending = ref(0)
const moderationPending = ref(0)
const modelCount = ref(0)
const employeeCount = ref(0)
const sourceCount = ref(0)
const roleCount = ref(0)
const permissionCount = ref(0)

// 趋势数据
const trendRange = ref(7)
const chartData = ref([])
const chartLabels = ref([])

// 最近采集记录（作为最近活动展示）
const recentCrawlTasks = ref([])

const stats = computed(() => [
  { label: '用户总数', value: userTotal.value, icon: 'group', bgClass: 'bg-primary/10', iconClass: 'text-primary' },
  { label: '采集数据量', value: crawlTotal.value, icon: 'database', bgClass: 'bg-green-100', iconClass: 'text-green-700' },
  { label: '待审核内容', value: moderationPending.value, icon: 'policy', bgClass: 'bg-amber-100', iconClass: 'text-amber-700' },
  { label: '数字员工', value: employeeCount.value, icon: 'smart_toy', bgClass: 'bg-purple-100', iconClass: 'text-purple-700' },
])

const systemStatus = computed(() => [
  { label: '数据采集引擎', status: '运行中', icon: 'circle', iconClass: 'text-green-600', statusClass: 'bg-green-100 text-green-700' },
  { label: '模型管理服务', status: modelCount.value > 0 ? '运行中' : '未配置', icon: 'circle', iconClass: modelCount.value > 0 ? 'text-green-600' : 'text-amber-600', statusClass: modelCount.value > 0 ? 'bg-green-100 text-green-700' : 'bg-amber-100 text-amber-700' },
  { label: '智能问数', status: modelCount.value > 0 ? '运行中' : '未配置', icon: 'circle', iconClass: modelCount.value > 0 ? 'text-green-600' : 'text-amber-600', statusClass: modelCount.value > 0 ? 'bg-green-100 text-green-700' : 'bg-amber-100 text-amber-700' },
  { label: '内容审核', status: '运行中', icon: 'circle', iconClass: 'text-green-600', statusClass: 'bg-green-100 text-green-700' },
])

const recentActivities = computed(() => {
  return recentCrawlTasks.value.slice(0, 6).map((t, i) => ({
    id: t.id || i,
    title: t.keyword ? `采集"${t.keyword}"` : '采集任务',
    desc: `数据源：${t.source_name || '-'}，状态：${t.status || '-'}，采集 ${t.total_count || 0} 条`,
    time: formatTime(t.started_at || t.finished_at),
    icon: 'assignment',
    bgClass: 'bg-green-100',
    iconClass: 'text-green-700',
  }))
})

function formatTime(t) {
  if (!t) return '-'
  try {
    const d = new Date(t)
    const now = new Date()
    const diff = (now - d) / 1000
    if (diff < 60) return '刚刚'
    if (diff < 3600) return `${Math.floor(diff / 60)}分钟前`
    if (diff < 86400) return `${Math.floor(diff / 3600)}小时前`
    return `${Math.floor(diff / 86400)}天前`
  } catch { return '-' }
}

async function loadUsers() {
  try {
    const res = await fetch(`${RBAC_API}/users?page=1&page_size=1`, { headers: headers() })
    const data = await res.json()
    if (data.code === 200) userTotal.value = data.data.total || 0
  } catch {}
}

async function loadRolesPermissions() {
  try {
    const [rRes, pRes] = await Promise.all([
      fetch(`${RBAC_API}/roles`, { headers: headers() }),
      fetch(`${RBAC_API}/permissions`, { headers: headers() })
    ])
    const rData = await rRes.json()
    const pData = await pRes.json()
    if (rData.code === 200) {
      const items = rData.data.items || rData.data || []
      roleCount.value = items.length
    }
    if (pData.code === 200) {
      const items = pData.data.items || pData.data || []
      permissionCount.value = items.length
    }
  } catch {}
}

async function loadCrawlStats() {
  try {
    const res = await fetch(`${CRAWL_API}/dashboard/stats`, { headers: headers() })
    const data = await res.json()
    if (data.code === 200) {
      crawlTotal.value = data.data.total || 0
      crawlPending.value = data.data.pending || 0
      sourceCount.value = data.data.sources_count || 0
    }
  } catch {}
}

async function loadModerationStats() {
  try {
    const res = await fetch(`${API_BASE}/moderation/stats`, { headers: headers() })
    const data = await res.json()
    if (data.code === 200) moderationPending.value = data.data.pending || 0
  } catch {}
}

async function loadModels() {
  try {
    const res = await fetch(`${API_BASE}/models`, { headers: headers() })
    const data = await res.json()
    if (data.code === 200) {
      const items = data.data.items || data.data || []
      modelCount.value = items.length
    }
  } catch {}
}

async function loadEmployees() {
  try {
    const res = await fetch(`${API_BASE}/employees`, { headers: headers() })
    const data = await res.json()
    if (data.code === 200) {
      const items = data.data.items || data.data || []
      employeeCount.value = items.length
    }
  } catch {}
}

async function loadRecentTasks() {
  try {
    const res = await fetch(`${CRAWL_API}/tasks?offset=0&limit=6`, { headers: headers() })
    const data = await res.json()
    if (data.code === 200) {
      recentCrawlTasks.value = data.data.items || []
    }
  } catch {}
}

async function loadTrend() {
  // 基于最近7天/30天的采集任务统计
  try {
    const days = trendRange.value
    const res = await fetch(`${CRAWL_API}/tasks?offset=0&limit=100`, { headers: headers() })
    const data = await res.json()
    if (data.code === 200) {
      const items = data.data.items || []
      const now = new Date()
      const buckets = {}
      const labels = []
      for (let i = days - 1; i >= 0; i--) {
        const d = new Date(now)
        d.setDate(d.getDate() - i)
        const key = `${d.getMonth() + 1}/${d.getDate()}`
        buckets[key] = 0
        labels.push(key)
      }
      items.forEach(t => {
        // 任务使用 started_at 字段
        const timeStr = t.started_at || t.finished_at
        if (!timeStr) return
        const d = new Date(timeStr)
        const key = `${d.getMonth() + 1}/${d.getDate()}`
        if (key in buckets) buckets[key] += (t.total_count || 0)
      })
      chartLabels.value = labels
      chartData.value = labels.map(l => buckets[l])
    }
  } catch {}
}

async function loadAll() {
  await Promise.all([
    loadUsers(),
    loadRolesPermissions(),
    loadCrawlStats(),
    loadModerationStats(),
    loadModels(),
    loadEmployees(),
    loadRecentTasks(),
    loadTrend(),
  ])
}

onMounted(() => {
  loadAll()
})

watch(trendRange, () => {
  loadTrend()
})
</script>
