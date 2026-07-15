<template>
  <div>
    <div class="mb-xl">
      <h2 class="text-headline-lg text-on-surface">数据采集</h2>
      <p class="text-body-lg text-on-surface-variant mt-sm">输入关键字，选择数据源进行新闻采集。采集结果可选择保存到数据仓库。</p>
    </div>

    <!-- 统计卡片 -->
    <div class="grid grid-cols-1 md:grid-cols-4 gap-gutter mb-lg">
      <div class="bg-surface-container-lowest p-md rounded-xl border border-outline-variant shadow-sm flex items-center gap-md">
        <div class="w-12 h-12 rounded-lg bg-primary/10 flex items-center justify-center text-primary"><span class="material-symbols-outlined">travel_explore</span></div>
        <div><p class="text-label-md text-on-surface-variant">数据源数量</p><p class="text-headline-sm font-bold">{{ sources.length }}</p></div>
      </div>
      <div class="bg-surface-container-lowest p-md rounded-xl border border-outline-variant shadow-sm flex items-center gap-md">
        <div class="w-12 h-12 rounded-lg bg-amber-100 flex items-center justify-center text-amber-700"><span class="material-symbols-outlined">pending</span></div>
        <div><p class="text-label-md text-on-surface-variant">待处理</p><p class="text-headline-sm font-bold">{{ stats.pending || 0 }}</p></div>
      </div>
      <div class="bg-surface-container-lowest p-md rounded-xl border border-outline-variant shadow-sm flex items-center gap-md">
        <div class="w-12 h-12 rounded-lg bg-green-100 flex items-center justify-center text-green-700"><span class="material-symbols-outlined">save</span></div>
        <div><p class="text-label-md text-on-surface-variant">已保存</p><p class="text-headline-sm font-bold">{{ stats.saved || 0 }}</p></div>
      </div>
      <div class="bg-surface-container-lowest p-md rounded-xl border border-outline-variant shadow-sm flex items-center gap-md">
        <div class="w-12 h-12 rounded-lg bg-blue-100 flex items-center justify-center text-blue-700"><span class="material-symbols-outlined">storage</span></div>
        <div><p class="text-label-md text-on-surface-variant">总采集量</p><p class="text-headline-sm font-bold">{{ stats.total || 0 }}</p></div>
      </div>
    </div>

    <!-- 采集输入区 -->
    <div class="bg-surface-container-lowest rounded-xl border border-outline-variant shadow-sm p-md mb-lg">
      <div class="space-y-md">
        <!-- 关键字输入 -->
        <div>
          <label class="block text-label-md font-medium text-on-surface mb-xs">采集关键字 <span class="text-error">*</span></label>
          <div class="flex gap-sm">
            <div class="flex-1 flex items-center bg-surface-container-lowest border border-outline-variant rounded-lg px-md py-sm">
              <span class="material-symbols-outlined text-on-surface-variant mr-sm">search</span>
              <input v-model="keyword" type="text" placeholder="输入关键字，如：人工智能、教育改革..." class="flex-1 bg-transparent outline-none text-body-md text-on-surface placeholder:text-on-surface-variant" @keyup.enter="runCrawl" />
            </div>
            <button @click="runCrawl" :disabled="!keyword || crawling || !selectedSourceId" class="bg-primary text-on-primary px-xl py-sm rounded-lg flex items-center gap-sm text-title-lg hover:shadow-lg transition-all active:scale-95 disabled:opacity-50 disabled:cursor-not-allowed">
              <span v-if="crawling" class="material-symbols-outlined animate-spin">progress_activity</span>
              <span v-else class="material-symbols-outlined">travel_explore</span>
              {{ crawling ? '采集中...' : '开始采集' }}
            </button>
          </div>
        </div>

        <!-- 数据源选择 -->
        <div>
          <label class="block text-label-md font-medium text-on-surface mb-xs">选择数据源 <span class="text-error">*</span></label>
          <div class="grid grid-cols-2 md:grid-cols-4 gap-sm">
            <div v-for="source in enabledSources" :key="source.id" @click="selectedSourceId = source.id"
              class="p-sm rounded-lg border-2 cursor-pointer transition-all"
              :class="selectedSourceId === source.id ? 'border-primary bg-primary/5' : 'border-outline-variant hover:border-primary/50'">
              <div class="flex items-center gap-sm">
                <span class="material-symbols-outlined text-[20px]" :class="selectedSourceId === source.id ? 'text-primary' : 'text-on-surface-variant'">{{ getSourceIcon(source.source_type) }}</span>
                <div class="flex-1 min-w-0">
                  <p class="text-body-md font-medium truncate" :class="selectedSourceId === source.id ? 'text-primary' : 'text-on-surface'">{{ source.name }}</p>
                  <p class="text-label-md text-on-surface-variant truncate">深度{{ source.crawl_depth }} · {{ source.selector_type.toUpperCase() }}</p>
                </div>
              </div>
            </div>
            <div v-if="enabledSources.length === 0" class="col-span-4 p-md text-center text-body-md text-on-surface-variant">
              暂无可用数据源，请先在<a href="/crawl-sources" class="text-primary hover:underline">数据源管理</a>中配置
            </div>
          </div>
        </div>
      </div>
    </div>

    <!-- 采集结果 -->
    <div v-if="crawlResults.length > 0" class="bg-surface-container-lowest rounded-xl border border-outline-variant shadow-sm overflow-hidden">
      <div class="p-md border-b border-outline-variant flex items-center justify-between bg-surface-container-low">
        <div class="flex items-center gap-sm">
          <span class="material-symbols-outlined text-primary">article</span>
          <h3 class="text-title-lg text-on-surface">采集结果</h3>
          <span class="px-sm py-xs bg-primary/10 text-primary rounded text-label-md font-medium">{{ crawlResults.length }} 条</span>
        </div>
        <div class="flex items-center gap-sm">
          <button @click="batchSave" :disabled="selectedIds.size === 0 || saving" class="px-md py-xs rounded-lg bg-green-600 text-white text-label-md font-medium hover:bg-green-700 transition-colors disabled:opacity-50 disabled:cursor-not-allowed flex items-center gap-xs">
            <span v-if="saving" class="material-symbols-outlined text-[16px] animate-spin">progress_activity</span>
            <span v-else class="material-symbols-outlined text-[16px]">save</span>
            保存选中 ({{ selectedIds.size }})
          </button>
          <button @click="saveAll" :disabled="saving" class="px-md py-xs rounded-lg border border-outline-variant text-on-surface-variant text-label-md font-medium hover:bg-surface-container-low transition-colors disabled:opacity-50 disabled:cursor-not-allowed flex items-center gap-xs">
            <span class="material-symbols-outlined text-[16px]">save_all</span>
            全部保存
          </button>
          <button @click="clearResults" class="px-md py-xs rounded-lg text-error text-label-md font-medium hover:bg-error-container/10 transition-colors flex items-center gap-xs">
            <span class="material-symbols-outlined text-[16px]">delete_sweep</span>
            清空
          </button>
        </div>
      </div>

      <div class="divide-y divide-outline-variant/50 max-h-[600px] overflow-y-auto">
        <div v-for="item in crawlResults" :key="item.id" class="p-md hover:bg-surface-container-low transition-colors">
          <div class="flex items-start gap-sm">
            <input type="checkbox" v-model="selectedIdsSet" :value="item.id" class="mt-xs w-4 h-4 accent-primary" />
            <div class="flex-1 min-w-0">
              <div class="flex items-start justify-between gap-sm mb-xs">
                <a v-if="item.url" :href="item.url" target="_blank" class="text-body-lg font-medium text-primary hover:underline flex-1">{{ item.title || '无标题' }}</a>
                <p v-else class="text-body-lg font-medium text-on-surface flex-1">{{ item.title || '无标题' }}</p>
                <span class="px-xs py-xs rounded text-label-md flex-shrink-0" :class="getStatusBadgeClass(item.status)">{{ getStatusLabel(item.status) }}</span>
              </div>
              <p v-if="item.summary || item.content" class="text-body-md text-on-surface-variant line-clamp-2 mb-xs">{{ item.summary || item.content.substring(0, 150) }}</p>
              <div class="flex items-center gap-md text-label-md text-on-surface-variant">
                <span v-if="item.source_name" class="flex items-center gap-xs">
                  <span class="material-symbols-outlined text-[14px]">source</span>
                  {{ item.source_name }}
                </span>
                <span v-if="item.publish_date" class="flex items-center gap-xs">
                  <span class="material-symbols-outlined text-[14px]">schedule</span>
                  {{ item.publish_date }}
                </span>
                <span v-if="item.keyword" class="flex items-center gap-xs">
                  <span class="material-symbols-outlined text-[14px]">label</span>
                  {{ item.keyword }}
                </span>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>

    <!-- 空状态 -->
    <div v-else-if="!crawling" class="bg-surface-container-lowest rounded-xl border border-outline-variant shadow-sm p-xl text-center">
      <span class="material-symbols-outlined text-[64px] text-on-surface-variant/30 mb-sm">travel_explore</span>
      <p class="text-body-lg text-on-surface-variant">输入关键字并选择数据源开始采集</p>
      <p class="text-body-md text-on-surface-variant/60 mt-xs">采集结果将显示在这里，您可以选择性保存到数据仓库</p>
    </div>

    <!-- Toast 提示 -->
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

const keyword = ref('')
const selectedSourceId = ref(null)
const sources = ref([])
const crawlResults = ref([])
const crawling = ref(false)
const selectedIdsSet = ref([])
const saving = ref(false)
const toast = ref({ show: false, message: '', type: 'success' })

const stats = ref({ total: 0, saved: 0, pending: 0, discarded: 0, sources_count: 0 })

const enabledSources = computed(() => sources.value.filter(s => s.enabled))

const selectedIds = computed(() => new Set(selectedIdsSet.value))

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
      // 默认选中第一个
      if (enabledSources.value.length > 0 && !selectedSourceId.value) {
        selectedSourceId.value = enabledSources.value[0].id
      }
    }
  } catch (e) {
    console.error('加载数据源失败', e)
  }
}

async function loadStats() {
  try {
    const res = await fetch(`${API_BASE}/data/stats`, { headers: headers() })
    const data = await res.json()
    if (data.code === 200) {
      stats.value = data.data || {}
    }
  } catch (e) {
    console.error('加载统计失败', e)
  }
}

async function runCrawl() {
  if (!keyword.value || !selectedSourceId.value) return
  crawling.value = true
  crawlResults.value = []
  selectedIdsSet.value = []
  try {
    const res = await fetch(`${API_BASE}/run`, {
      method: 'POST',
      headers: headers(),
      body: JSON.stringify({
        source_id: selectedSourceId.value,
        keyword: keyword.value,
        max_pages: 1,
      })
    })
    const data = await res.json()
    if (data.code === 200) {
      crawlResults.value = data.data.items || []
      await loadStats()
      if (crawlResults.value.length === 0) {
        showToast('未采集到数据，请尝试更换关键字或数据源', 'error')
      } else {
        showToast(`采集完成，共获取 ${crawlResults.value.length} 条数据`)
      }
    } else {
      showToast(data.message || '采集失败', 'error')
    }
  } catch (e) {
    alert('采集失败: ' + e.message)
  } finally {
    crawling.value = false
  }
}

async function batchSave() {
  if (selectedIdsSet.value.length === 0) return
  saving.value = true
  try {
    const res = await fetch(`${API_BASE}/data/batch-status`, {
      method: 'POST',
      headers: headers(),
      body: JSON.stringify({ data_ids: selectedIdsSet.value, status: 'saved' })
    })
    const data = await res.json()
    if (data.code === 200) {
      // 更新本地状态
      crawlResults.value.forEach(item => {
        if (selectedIdsSet.value.includes(item.id)) {
          item.status = 'saved'
        }
      })
      showToast(`成功保存 ${selectedIdsSet.value.length} 条数据`)
      selectedIdsSet.value = []
      await loadStats()
    } else {
      showToast(data.message || '保存失败', 'error')
    }
  } catch (e) {
    showToast('保存失败: ' + e.message, 'error')
  } finally {
    saving.value = false
  }
}

async function saveAll() {
  const allIds = crawlResults.value.map(item => item.id)
  if (allIds.length === 0) return
  saving.value = true
  try {
    const res = await fetch(`${API_BASE}/data/batch-status`, {
      method: 'POST',
      headers: headers(),
      body: JSON.stringify({ data_ids: allIds, status: 'saved' })
    })
    const data = await res.json()
    if (data.code === 200) {
      crawlResults.value.forEach(item => { item.status = 'saved' })
      showToast(`成功保存全部 ${allIds.length} 条数据`)
      selectedIdsSet.value = []
      await loadStats()
    } else {
      showToast(data.message || '保存失败', 'error')
    }
  } catch (e) {
    showToast('保存失败: ' + e.message, 'error')
  } finally {
    saving.value = false
  }
}

function clearResults() {
  crawlResults.value = []
  selectedIdsSet.value = []
}

function getSourceIcon(type) {
  const map = { sina: 'newspaper', baidu: 'search', custom: 'language' }
  return map[type] || 'language'
}

function getStatusLabel(status) {
  const map = { pending: '待处理', saved: '已保存', discarded: '已丢弃' }
  return map[status] || status
}

function getStatusBadgeClass(status) {
  const map = { pending: 'bg-amber-100 text-amber-700', saved: 'bg-green-100 text-green-700', discarded: 'bg-gray-100 text-gray-500' }
  return map[status] || 'bg-gray-100 text-gray-500'
}

onMounted(() => {
  loadSources()
  loadStats()
})
</script>
