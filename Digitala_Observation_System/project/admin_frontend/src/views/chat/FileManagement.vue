<template>
  <div class="space-y-4">
    <!-- 页面标题 -->
    <div class="flex items-center justify-between">
      <div>
        <h1 class="text-headline-md font-bold text-on-surface">文件管理</h1>
        <p class="text-body-sm text-on-surface-variant mt-1">集中管理聊天收发的文件，基于哈希去重避免重复存储</p>
      </div>
      <button @click="loadData" class="px-4 py-2 bg-primary-container text-on-primary-container rounded-lg hover:opacity-80 transition flex items-center gap-2">
        <span class="material-symbols-outlined text-[20px]">refresh</span>
        刷新
      </button>
    </div>

    <!-- 统计卡片 -->
    <div class="grid grid-cols-2 md:grid-cols-4 gap-3">
      <div class="bg-surface-container-low p-4 rounded-xl">
        <p class="text-label-md text-on-surface-variant">文件总数</p>
        <p class="text-headline-md font-bold text-on-surface mt-1">{{ stats.total_files || 0 }}</p>
      </div>
      <div class="bg-surface-container-low p-4 rounded-xl">
        <p class="text-label-md text-on-surface-variant">总大小</p>
        <p class="text-headline-md font-bold text-blue-600 mt-1">{{ formatSize(stats.total_size) }}</p>
      </div>
      <div class="bg-surface-container-low p-4 rounded-xl">
        <p class="text-label-md text-on-surface-variant">总引用次数</p>
        <p class="text-headline-md font-bold text-purple-600 mt-1">{{ stats.total_ref || 0 }}</p>
      </div>
      <div class="bg-surface-container-low p-4 rounded-xl">
        <p class="text-label-md text-on-surface-variant">去重命中</p>
        <p class="text-headline-md font-bold text-green-600 mt-1">{{ stats.dedup_count || 0 }}</p>
        <p class="text-xs text-on-surface-variant mt-1">节省存储 {{ formatSize(savedSize) }}</p>
      </div>
    </div>

    <!-- 按类型统计 -->
    <div v-if="stats.ext_stats && stats.ext_stats.length" class="bg-surface-container-low p-4 rounded-xl">
      <h3 class="text-title-sm font-bold text-on-surface mb-3">按文件类型分布</h3>
      <div class="flex flex-wrap gap-2">
        <div v-for="ext in stats.ext_stats" :key="ext.ext" class="px-3 py-2 bg-surface rounded-lg border border-outline-variant">
          <span class="text-sm font-medium text-on-surface">{{ ext.ext }}</span>
          <span class="text-xs text-on-surface-variant ml-2">{{ ext.count }} 个 / {{ formatSize(ext.size) }}</span>
        </div>
      </div>
    </div>

    <!-- 筛选 -->
    <div class="bg-surface-container-low p-4 rounded-xl flex flex-wrap items-center gap-3">
      <input v-model="filters.keyword" placeholder="搜索文件名" class="px-3 py-2 border border-outline-variant rounded-lg text-sm focus:outline-none focus:ring-2 focus:ring-primary w-64" @keyup.enter="loadData" />
      <input v-model="filters.file_type" placeholder="文件类型（如 image/png）" class="px-3 py-2 border border-outline-variant rounded-lg text-sm focus:outline-none focus:ring-2 focus:ring-primary w-64" @keyup.enter="loadData" />
      <button @click="loadData" class="px-4 py-2 bg-primary text-white rounded-lg text-sm hover:opacity-90">查询</button>
      <button @click="resetFilters" class="px-4 py-2 border border-outline-variant rounded-lg text-sm hover:bg-surface-container">重置</button>
    </div>

    <!-- 文件列表 -->
    <div class="bg-surface-container-low rounded-xl overflow-hidden">
      <div class="overflow-x-auto">
        <table class="w-full">
          <thead class="bg-surface-container">
            <tr class="text-left text-label-md text-on-surface-variant">
              <th class="px-4 py-3">文件名</th>
              <th class="px-4 py-3">类型</th>
              <th class="px-4 py-3">大小</th>
              <th class="px-4 py-3">引用次数</th>
              <th class="px-4 py-3">哈希</th>
              <th class="px-4 py-3">上传者</th>
              <th class="px-4 py-3">上传时间</th>
              <th class="px-4 py-3 text-right">操作</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="f in files" :key="f.id" class="border-t border-outline-variant hover:bg-surface-container/50">
              <td class="px-4 py-3">
                <div class="flex items-center gap-2">
                  <span class="material-symbols-outlined text-[20px] text-primary">{{ fileIcon(f) }}</span>
                  <div>
                    <div class="font-medium text-on-surface text-sm">{{ f.file_name }}</div>
                    <div v-if="f.ref_count > 1" class="text-xs text-green-600">已去重</div>
                  </div>
                </div>
              </td>
              <td class="px-4 py-3 text-on-surface-variant text-sm">{{ f.file_ext || '-' }}</td>
              <td class="px-4 py-3 text-on-surface text-sm">{{ formatSize(f.file_size) }}</td>
              <td class="px-4 py-3">
                <span :class="f.ref_count > 1 ? 'bg-green-100 text-green-700' : 'bg-gray-100 text-gray-600'" class="px-2 py-0.5 rounded text-xs">{{ f.ref_count }}</span>
              </td>
              <td class="px-4 py-3 text-on-surface-variant text-xs font-mono">{{ f.file_hash.substring(0, 12) }}...</td>
              <td class="px-4 py-3 text-on-surface-variant text-sm">{{ f.uploader_name }}</td>
              <td class="px-4 py-3 text-on-surface-variant text-sm">{{ f.created_at }}</td>
              <td class="px-4 py-3 text-right space-x-1">
                <a :href="API_BASE + f.url" target="_blank" class="px-2 py-1 text-xs bg-blue-50 text-blue-600 rounded hover:bg-blue-100 inline-block">下载</a>
                <button @click="deleteFile(f)" class="px-2 py-1 text-xs bg-red-50 text-red-600 rounded hover:bg-red-100">删除</button>
              </td>
            </tr>
            <tr v-if="!files.length">
              <td colspan="8" class="px-4 py-12 text-center text-on-surface-variant">暂无文件数据</td>
            </tr>
          </tbody>
        </table>
      </div>
      <!-- 分页 -->
      <div class="flex items-center justify-between px-4 py-3 border-t border-outline-variant">
        <span class="text-sm text-on-surface-variant">共 {{ total }} 条</span>
        <div class="flex gap-2">
          <button :disabled="page <= 1" @click="page--; loadData()" class="px-3 py-1 border border-outline-variant rounded text-sm disabled:opacity-50">上一页</button>
          <span class="px-3 py-1 text-sm">{{ page }} / {{ Math.ceil(total / pageSize) || 1 }}</span>
          <button :disabled="page * pageSize >= total" @click="page++; loadData()" class="px-3 py-1 border border-outline-variant rounded text-sm disabled:opacity-50">下一页</button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, reactive, computed, onMounted } from 'vue'

const API_BASE = 'http://localhost:8001'

const files = ref([])
const total = ref(0)
const page = ref(1)
const pageSize = ref(20)
const stats = ref({})
const filters = reactive({ keyword: '', file_type: '' })

// 节省的存储空间 = (总引用次数 - 文件数) * 平均文件大小
const savedSize = computed(() => {
  if (!stats.value.total_files || !stats.value.total_size) return 0
  const avgSize = stats.value.total_size / stats.value.total_files
  return Math.max(0, (stats.value.total_ref - stats.value.total_files) * avgSize)
})

function getToken() {
  return sessionStorage.getItem('admin_token')
}

async function loadData() {
  const token = getToken()
  const params = new URLSearchParams({ page: page.value, page_size: pageSize.value })
  if (filters.keyword) params.set('keyword', filters.keyword)
  if (filters.file_type) params.set('file_type', filters.file_type)

  const res = await fetch(`${API_BASE}/api/admin/chat/files?${params}`, {
    headers: { 'Authorization': `Bearer ${token}` }
  })
  const data = await res.json()
  if (data.code === 200) {
    files.value = data.data.items
    total.value = data.data.total
  }
  loadStats()
}

async function loadStats() {
  const token = getToken()
  const res = await fetch(`${API_BASE}/api/admin/chat/files/stats/overview`, {
    headers: { 'Authorization': `Bearer ${token}` }
  })
  const data = await res.json()
  if (data.code === 200) stats.value = data.data
}

function resetFilters() {
  filters.keyword = ''
  filters.file_type = ''
  page.value = 1
  loadData()
}

async function deleteFile(f) {
  if (!confirm(`确认删除文件「${f.file_name}」？此操作不可恢复！`)) return
  const token = getToken()
  const res = await fetch(`${API_BASE}/api/admin/chat/files/${f.id}`, {
    method: 'DELETE',
    headers: { 'Authorization': `Bearer ${token}` }
  })
  const data = await res.json()
  if (data.code === 200) {
    loadData()
  } else {
    alert(data.message || '删除失败')
  }
}

function formatSize(bytes) {
  if (!bytes) return '0 B'
  const units = ['B', 'KB', 'MB', 'GB']
  let i = 0
  let size = bytes
  while (size >= 1024 && i < units.length - 1) {
    size /= 1024
    i++
  }
  return `${size.toFixed(i === 0 ? 0 : 1)} ${units[i]}`
}

function fileIcon(f) {
  const ext = (f.file_ext || '').toLowerCase()
  const type = f.file_type || ''
  if (type.startsWith('image/') || ['.jpg', '.jpeg', '.png', '.gif', '.webp', '.svg'].includes(ext)) return 'image'
  if (type.startsWith('video/') || ['.mp4', '.avi', '.mov', '.mkv'].includes(ext)) return 'movie'
  if (type.startsWith('audio/') || ['.mp3', '.wav', '.flac'].includes(ext)) return 'music_note'
  if (['.pdf'].includes(ext)) return 'picture_as_pdf'
  if (['.doc', '.docx'].includes(ext)) return 'description'
  if (['.xls', '.xlsx'].includes(ext)) return 'table_chart'
  if (['.ppt', '.pptx'].includes(ext)) return 'slideshow'
  if (['.zip', '.rar', '.7z', '.tar', '.gz'].includes(ext)) return 'folder_zip'
  if (['.py', '.js', '.ts', '.java', '.cpp', '.c', '.go', '.rs'].includes(ext)) return 'code'
  return 'draft'
}

onMounted(loadData)
</script>
