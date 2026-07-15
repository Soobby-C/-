<template>
  <div>
    <div class="flex items-end justify-between mb-xl">
      <div>
        <h2 class="text-headline-lg text-on-surface">采集任务记录</h2>
        <p class="text-body-lg text-on-surface-variant mt-sm">查看所有新闻数据采集操作的执行记录，监控采集状态与数据效能。</p>
      </div>
      <button @click="loadTasks" class="bg-primary text-on-primary px-lg py-sm rounded-lg flex items-center gap-sm text-title-lg hover:shadow-lg transition-all active:scale-95">
        <span class="material-symbols-outlined">refresh</span>
        刷新
      </button>
    </div>

    <!-- Stats -->
    <div class="grid grid-cols-1 md:grid-cols-4 gap-gutter mb-lg">
      <div class="bg-surface-container-lowest p-md rounded-xl border border-outline-variant shadow-sm flex items-center gap-md">
        <div class="w-12 h-12 rounded-lg bg-primary/10 flex items-center justify-center text-primary"><span class="material-symbols-outlined">assignment</span></div>
        <div><p class="text-label-md text-on-surface-variant">全部任务</p><p class="text-headline-sm font-bold">{{ stats.total || 0 }}</p></div>
      </div>
      <div class="bg-surface-container-lowest p-md rounded-xl border border-outline-variant shadow-sm flex items-center gap-md">
        <div class="w-12 h-12 rounded-lg bg-green-100 flex items-center justify-center text-green-700"><span class="material-symbols-outlined">check_circle</span></div>
        <div><p class="text-label-md text-on-surface-variant">已完成</p><p class="text-headline-sm font-bold">{{ stats.success || 0 }}</p></div>
      </div>
      <div class="bg-surface-container-lowest p-md rounded-xl border border-outline-variant shadow-sm flex items-center gap-md">
        <div class="w-12 h-12 rounded-lg bg-amber-100 flex items-center justify-center text-amber-700"><span class="material-symbols-outlined">pending</span></div>
        <div><p class="text-label-md text-on-surface-variant">待处理</p><p class="text-headline-sm font-bold">{{ stats.pending || 0 }}</p></div>
      </div>
      <div class="bg-surface-container-lowest p-md rounded-xl border border-outline-variant shadow-sm flex items-center gap-md">
        <div class="w-12 h-12 rounded-lg bg-blue-100 flex items-center justify-center text-blue-700"><span class="material-symbols-outlined">storage</span></div>
        <div><p class="text-label-md text-on-surface-variant">总采集量</p><p class="text-headline-sm font-bold">{{ stats.totalData || 0 }}</p></div>
      </div>
    </div>

    <!-- Task Table -->
    <div class="bg-surface-container-lowest rounded-xl border border-outline-variant shadow-sm overflow-hidden flex flex-col">
      <div class="p-md border-b border-outline-variant flex flex-wrap items-center justify-between gap-md bg-surface-container-low">
        <div class="flex items-center gap-sm">
          <span class="text-title-lg mr-md">任务列表</span>
          <select v-model="filters.status" @change="loadTasks" class="border-outline-variant bg-surface-container-lowest rounded-lg text-body-md px-md py-sm">
            <option value="">全部状态</option>
            <option value="success">已完成</option>
            <option value="pending">待处理</option>
            <option value="partial">部分完成</option>
            <option value="discarded">已丢弃</option>
          </select>
          <select v-model="filters.sourceId" @change="loadTasks" class="border-outline-variant bg-surface-container-lowest rounded-lg text-body-md px-md py-sm">
            <option value="">全部数据源</option>
            <option v-for="s in sources" :key="s.id" :value="s.id">{{ s.name }}</option>
          </select>
          <div class="flex items-center bg-surface-container-lowest border border-outline-variant rounded-lg px-md py-sm">
            <span class="material-symbols-outlined text-on-surface-variant mr-sm">search</span>
            <input v-model="filters.keyword" @keyup.enter="loadTasks" type="text" placeholder="搜索关键字..." class="bg-transparent outline-none text-body-md w-40" />
          </div>
        </div>
        <div class="flex items-center gap-sm">
          <span class="text-label-md text-on-surface-variant">共 {{ pagination.total }} 条记录</span>
        </div>
      </div>

      <!-- Loading -->
      <div v-if="loading" class="p-xl text-center">
        <span class="material-symbols-outlined animate-spin text-primary text-[40px]">progress_activity</span>
        <p class="text-body-md text-on-surface-variant mt-sm">加载中...</p>
      </div>

      <!-- Empty -->
      <div v-else-if="tasks.length === 0" class="p-xl text-center">
        <span class="material-symbols-outlined text-[64px] text-on-surface-variant/30 mb-sm">inbox</span>
        <p class="text-body-lg text-on-surface-variant">暂无采集任务记录</p>
        <p class="text-body-md text-on-surface-variant/60 mt-xs">前往"数据采集"页面执行采集操作后，记录将显示在这里</p>
      </div>

      <!-- Table -->
      <div v-else class="overflow-x-auto custom-scrollbar">
        <table class="w-full text-left border-collapse">
          <thead class="bg-surface-container-low">
            <tr>
              <th class="px-lg py-md text-label-md text-on-surface-variant uppercase border-b border-outline-variant">任务ID</th>
              <th class="px-lg py-md text-label-md text-on-surface-variant uppercase border-b border-outline-variant">采集关键字</th>
              <th class="px-lg py-md text-label-md text-on-surface-variant uppercase border-b border-outline-variant">数据源</th>
              <th class="px-lg py-md text-label-md text-on-surface-variant uppercase border-b border-outline-variant">采集量</th>
              <th class="px-lg py-md text-label-md text-on-surface-variant uppercase border-b border-outline-variant">深度采集</th>
              <th class="px-lg py-md text-label-md text-on-surface-variant uppercase border-b border-outline-variant">状态</th>
              <th class="px-lg py-md text-label-md text-on-surface-variant uppercase border-b border-outline-variant">执行时间</th>
              <th class="px-lg py-md text-label-md text-on-surface-variant uppercase border-b border-outline-variant text-right">操作</th>
            </tr>
          </thead>
          <tbody class="divide-y divide-outline-variant">
            <tr v-for="task in tasks" :key="task.id + task.keyword" class="hover:bg-surface-container-low transition-colors group">
              <td class="px-lg py-md">
                <code class="bg-surface-container-high px-2 py-1 rounded text-body-md text-on-surface-variant">{{ task.id }}</code>
              </td>
              <td class="px-lg py-md">
                <span class="text-body-md font-medium text-on-surface">{{ task.keyword || '-' }}</span>
              </td>
              <td class="px-lg py-md">
                <span class="px-sm py-xs rounded text-label-md bg-blue-100 text-blue-700">{{ task.source_name }}</span>
              </td>
              <td class="px-lg py-md">
                <div class="flex flex-col gap-xs">
                  <span class="text-body-md font-medium text-on-surface">{{ task.total_count }} 条</span>
                  <div class="flex items-center gap-xs text-label-md">
                    <span class="text-green-600">已保存 {{ task.saved_count }}</span>
                    <span class="text-amber-600">待处理 {{ task.pending_count }}</span>
                    <span class="text-gray-500">丢弃 {{ task.discarded_count }}</span>
                  </div>
                </div>
              </td>
              <td class="px-lg py-md">
                <div class="flex flex-col gap-xs">
                  <span class="text-body-md text-on-surface">{{ task.deep_completed_count }}/{{ task.total_count }}</span>
                  <span v-if="task.deep_failed_count > 0" class="text-label-md text-error">失败 {{ task.deep_failed_count }}</span>
                </div>
              </td>
              <td class="px-lg py-md">
                <div class="flex items-center gap-xs" :class="getStatusClass(task.status)">
                  <span class="w-2 h-2 rounded-full" :class="getStatusDotClass(task.status)"></span>
                  <span class="text-body-md">{{ getStatusLabel(task.status) }}</span>
                </div>
              </td>
              <td class="px-lg py-md text-body-md text-on-surface-variant">
                {{ formatTime(task.started_at) }}
              </td>
              <td class="px-lg py-md text-right">
                <div class="flex items-center justify-end gap-sm opacity-60 group-hover:opacity-100 transition-opacity">
                  <button @click="viewTaskDetail(task)" class="p-1 hover:text-primary transition-colors" title="查看详情">
                    <span class="material-symbols-outlined">visibility</span>
                  </button>
                </div>
              </td>
            </tr>
          </tbody>
        </table>
      </div>

      <!-- Pagination -->
      <div v-if="tasks.length > 0" class="p-md border-t border-outline-variant flex items-center justify-between">
        <span class="text-label-md text-on-surface-variant">共 {{ pagination.total }} 条记录</span>
        <div class="flex items-center gap-sm">
          <button @click="changePage(-1)" :disabled="pagination.offset === 0" class="px-sm py-xs border border-outline-variant rounded-lg text-label-md text-on-surface-variant hover:bg-surface-container-low disabled:opacity-50 disabled:cursor-not-allowed">上一页</button>
          <span class="px-sm text-label-md text-on-surface">{{ currentPage }} / {{ totalPages }}</span>
          <button @click="changePage(1)" :disabled="pagination.offset + pagination.limit >= pagination.total" class="px-sm py-xs border border-outline-variant rounded-lg text-label-md text-on-surface-variant hover:bg-surface-container-low disabled:opacity-50 disabled:cursor-not-allowed">下一页</button>
        </div>
      </div>
    </div>

    <!-- Task Detail Modal -->
    <div v-if="detailModal.show" class="fixed inset-0 z-[100] flex items-center justify-center p-md" @click.self="detailModal.show = false">
      <div class="absolute inset-0 bg-black/50"></div>
      <div class="relative bg-surface-container-lowest rounded-xl shadow-2xl w-full max-w-4xl max-h-[80vh] flex flex-col">
        <div class="p-md border-b border-outline-variant flex items-center justify-between bg-surface-container-low rounded-t-xl">
          <div class="flex items-center gap-sm">
            <span class="material-symbols-outlined text-primary">description</span>
            <h3 class="text-title-lg text-on-surface">任务详情 - {{ detailModal.task?.keyword }}</h3>
          </div>
          <button @click="detailModal.show = false" class="p-1 hover:bg-surface-container-high rounded-lg transition-colors">
            <span class="material-symbols-outlined text-on-surface-variant">close</span>
          </button>
        </div>
        <div class="flex-1 overflow-y-auto custom-scrollbar p-md">
          <div v-if="detailModal.loading" class="text-center py-xl">
            <span class="material-symbols-outlined animate-spin text-primary text-[40px]">progress_activity</span>
            <p class="text-body-md text-on-surface-variant mt-sm">加载中...</p>
          </div>
          <div v-else-if="detailModal.items.length === 0" class="text-center py-xl">
            <p class="text-body-md text-on-surface-variant">暂无数据</p>
          </div>
          <div v-else class="space-y-sm">
            <div v-for="item in detailModal.items" :key="item.id" class="p-md border border-outline-variant rounded-lg hover:bg-surface-container-low transition-colors">
              <div class="flex items-start justify-between gap-sm mb-xs">
                <a v-if="item.url" :href="item.url" target="_blank" class="text-body-lg font-medium text-primary hover:underline flex-1">{{ item.title || '无标题' }}</a>
                <p v-else class="text-body-lg font-medium text-on-surface flex-1">{{ item.title || '无标题' }}</p>
                <span class="px-xs py-xs rounded text-label-md flex-shrink-0" :class="getDataStatusClass(item.status)">{{ getDataStatusLabel(item.status) }}</span>
              </div>
              <p v-if="item.summary || item.content" class="text-body-md text-on-surface-variant line-clamp-2 mb-xs">{{ item.summary || item.content.substring(0, 150) }}</p>
              <div class="flex items-center gap-md text-label-md text-on-surface-variant">
                <span v-if="item.publish_date" class="flex items-center gap-xs">
                  <span class="material-symbols-outlined text-[14px]">schedule</span>
                  {{ item.publish_date }}
                </span>
                <span v-if="item.deep_status === 'completed'" class="flex items-center gap-xs text-green-600">
                  <span class="material-symbols-outlined text-[14px]">verified</span>
                  深度采集完成
                </span>
                <span v-else-if="item.deep_status === 'failed'" class="flex items-center gap-xs text-error">
                  <span class="material-symbols-outlined text-[14px]">error</span>
                  深度采集失败
                </span>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>

    <!-- Toast -->
    <div v-if="toast.show" class="fixed bottom-xl left-1/2 -translate-x-1/2 z-[200] px-lg py-sm rounded-lg shadow-lg flex items-center gap-sm text-body-md"
      :class="toast.type === 'success' ? 'bg-green-600 text-white' : 'bg-red-600 text-white'">
      <span class="material-symbols-outlined text-[20px]">{{ toast.type === 'success' ? 'check_circle' : 'error' }}</span>
      {{ toast.message }}
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'

const API_BASE = 'http://localhost:8001/api/admin/crawl'
const token = () => sessionStorage.getItem('admin_token')
const headers = () => ({ 'Authorization': `Bearer ${token()}`, 'Content-Type': 'application/json' })

const tasks = ref([])
const sources = ref([])
const loading = ref(false)
const toast = ref({ show: false, message: '', type: 'success' })

const filters = ref({
  status: '',
  sourceId: '',
  keyword: '',
})

const pagination = ref({
  total: 0,
  limit: 20,
  offset: 0,
})

const stats = ref({
  total: 0,
  success: 0,
  pending: 0,
  totalData: 0,
})

const detailModal = ref({
  show: false,
  task: null,
  items: [],
  loading: false,
})

const currentPage = computed(() => Math.floor(pagination.value.offset / pagination.value.limit) + 1)
const totalPages = computed(() => Math.max(1, Math.ceil(pagination.value.total / pagination.value.limit)))

function showToast(message, type = 'success') {
  toast.value = { show: true, message, type }
  setTimeout(() => { toast.value.show = false }, 2500)
}

async function loadSources() {
  try {
    const res = await fetch(`${API_BASE}/sources`, { headers: headers() })
    const data = await res.json()
    if (data.code === 200) {
      sources.value = data.data.items || []
    }
  } catch (e) {
    console.error('加载数据源失败', e)
  }
}

async function loadTasks() {
  loading.value = true
  try {
    const params = new URLSearchParams()
    params.set('limit', pagination.value.limit)
    params.set('offset', pagination.value.offset)
    if (filters.value.status) params.set('status', filters.value.status)
    if (filters.value.sourceId) params.set('source_id', filters.value.sourceId)
    if (filters.value.keyword) params.set('keyword', filters.value.keyword)

    const res = await fetch(`${API_BASE}/tasks?${params}`, { headers: headers() })
    const data = await res.json()
    if (data.code === 200) {
      tasks.value = data.data.items || []
      pagination.value.total = data.data.total || 0
      // 计算统计
      stats.value.total = data.data.total_tasks || 0
      stats.value.success = tasks.value.filter(t => t.status === 'success').length
      stats.value.pending = tasks.value.filter(t => t.status === 'pending').length
      stats.value.totalData = tasks.value.reduce((sum, t) => sum + t.total_count, 0)
    } else {
      showToast(data.message || '加载失败', 'error')
    }
  } catch (e) {
    showToast('加载失败: ' + e.message, 'error')
  } finally {
    loading.value = false
  }
}

function changePage(delta) {
  const newOffset = pagination.value.offset + delta * pagination.value.limit
  if (newOffset < 0 || newOffset >= pagination.value.total) return
  pagination.value.offset = newOffset
  loadTasks()
}

async function viewTaskDetail(task) {
  detailModal.value = {
    show: true,
    task,
    items: [],
    loading: true,
  }
  try {
    const res = await fetch(`${API_BASE}/tasks/${task.id}/data`, { headers: headers() })
    const data = await res.json()
    if (data.code === 200) {
      detailModal.value.items = data.data.items || []
    } else {
      showToast(data.message || '加载详情失败', 'error')
    }
  } catch (e) {
    showToast('加载详情失败: ' + e.message, 'error')
  } finally {
    detailModal.value.loading = false
  }
}

function getStatusLabel(status) {
  const map = { success: '已完成', pending: '待处理', partial: '部分完成', discarded: '已丢弃' }
  return map[status] || status
}

function getStatusClass(status) {
  const map = {
    success: 'text-green-600',
    pending: 'text-amber-600',
    partial: 'text-blue-600',
    discarded: 'text-gray-500',
  }
  return map[status] || 'text-on-surface-variant'
}

function getStatusDotClass(status) {
  const map = {
    success: 'bg-green-600',
    pending: 'bg-amber-600 animate-pulse',
    partial: 'bg-blue-600',
    discarded: 'bg-gray-400',
  }
  return map[status] || 'bg-on-surface-variant'
}

function getDataStatusLabel(status) {
  const map = { pending: '待处理', saved: '已保存', discarded: '已丢弃' }
  return map[status] || status
}

function getDataStatusClass(status) {
  const map = { pending: 'bg-amber-100 text-amber-700', saved: 'bg-green-100 text-green-700', discarded: 'bg-gray-100 text-gray-500' }
  return map[status] || 'bg-gray-100 text-gray-500'
}

function formatTime(isoStr) {
  if (!isoStr) return '-'
  try {
    const d = new Date(isoStr)
    return d.toLocaleString('zh-CN', { hour12: false })
  } catch {
    return isoStr
  }
}

onMounted(() => {
  loadSources()
  loadTasks()
})
</script>
