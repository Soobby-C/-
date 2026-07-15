<template>
  <div class="p-md space-y-md">
    <!-- 标题 -->
    <div class="flex items-end justify-between">
      <div>
        <h2 class="text-headline-lg text-on-surface">内容审核管理</h2>
        <p class="text-body-lg text-on-surface-variant mt-sm">AI智能审计：聊天敏感度分析 & 采集内容情感分析</p>
      </div>
    </div>

    <!-- 统计卡片 -->
    <div class="grid grid-cols-2 md:grid-cols-4 gap-gutter">
      <div class="bg-surface-container-lowest p-md rounded-xl border border-outline-variant shadow-sm flex items-center gap-md">
        <div class="w-12 h-12 rounded-lg bg-primary/10 flex items-center justify-center text-primary"><span class="material-symbols-outlined">policy</span></div>
        <div><p class="text-label-md text-on-surface-variant">总审核量</p><p class="text-headline-sm font-bold">{{ stats.total || 0 }}</p></div>
      </div>
      <div class="bg-surface-container-lowest p-md rounded-xl border border-outline-variant shadow-sm flex items-center gap-md">
        <div class="w-12 h-12 rounded-lg bg-amber-100 flex items-center justify-center text-amber-700"><span class="material-symbols-outlined">pending</span></div>
        <div><p class="text-label-md text-on-surface-variant">待处理</p><p class="text-headline-sm font-bold">{{ stats.pending || 0 }}</p></div>
      </div>
      <div class="bg-surface-container-lowest p-md rounded-xl border border-outline-variant shadow-sm flex items-center gap-md">
        <div class="w-12 h-12 rounded-lg bg-blue-100 flex items-center justify-center text-blue-700"><span class="material-symbols-outlined">chat</span></div>
        <div><p class="text-label-md text-on-surface-variant">聊天审核</p><p class="text-headline-sm font-bold">{{ stats.chat?.total || 0 }}</p></div>
      </div>
      <div class="bg-surface-container-lowest p-md rounded-xl border border-outline-variant shadow-sm flex items-center gap-md">
        <div class="w-12 h-12 rounded-lg bg-purple-100 flex items-center justify-center text-purple-700"><span class="material-symbols-outlined">travel_explore</span></div>
        <div><p class="text-label-md text-on-surface-variant">采集审核</p><p class="text-headline-sm font-bold">{{ stats.crawl?.total || 0 }}</p></div>
      </div>
    </div>

    <!-- 分类统计 -->
    <div class="grid grid-cols-1 md:grid-cols-2 gap-gutter">
      <!-- 聊天审核统计 -->
      <div class="bg-surface-container-lowest p-md rounded-xl border border-outline-variant shadow-sm">
        <h3 class="text-title-md text-on-surface mb-md flex items-center gap-sm">
          <span class="material-symbols-outlined text-blue-600">chat</span>
          聊天审核统计
        </h3>
        <div class="grid grid-cols-3 gap-md">
          <div class="text-center p-sm bg-green-100/50 rounded-lg">
            <p class="text-headline-sm font-bold text-green-700">{{ stats.chat?.normal || 0 }}</p>
            <p class="text-label-md text-on-surface-variant">正常</p>
          </div>
          <div class="text-center p-sm bg-amber-100/50 rounded-lg">
            <p class="text-headline-sm font-bold text-amber-700">{{ stats.chat?.medium || 0 }}</p>
            <p class="text-label-md text-on-surface-variant">中级敏感</p>
          </div>
          <div class="text-center p-sm bg-red-100/50 rounded-lg">
            <p class="text-headline-sm font-bold text-red-700">{{ stats.chat?.high || 0 }}</p>
            <p class="text-label-md text-on-surface-variant">高级敏感</p>
          </div>
        </div>
      </div>
      <!-- 采集审核统计 -->
      <div class="bg-surface-container-lowest p-md rounded-xl border border-outline-variant shadow-sm">
        <h3 class="text-title-md text-on-surface mb-md flex items-center gap-sm">
          <span class="material-symbols-outlined text-purple-600">travel_explore</span>
          采集审核统计
        </h3>
        <div class="grid grid-cols-3 gap-md">
          <div class="text-center p-sm bg-green-100/50 rounded-lg">
            <p class="text-headline-sm font-bold text-green-700">{{ stats.crawl?.positive || 0 }}</p>
            <p class="text-label-md text-on-surface-variant">正面</p>
          </div>
          <div class="text-center p-sm bg-red-100/50 rounded-lg">
            <p class="text-headline-sm font-bold text-red-700">{{ stats.crawl?.negative || 0 }}</p>
            <p class="text-label-md text-on-surface-variant">负面</p>
          </div>
          <div class="text-center p-sm bg-gray-100/50 rounded-lg">
            <p class="text-headline-sm font-bold text-gray-700">{{ stats.crawl?.normal || 0 }}</p>
            <p class="text-label-md text-on-surface-variant">中性</p>
          </div>
        </div>
      </div>
    </div>

    <!-- 审核操作栏 -->
    <div class="bg-surface-container-lowest p-md rounded-xl border border-outline-variant shadow-sm">
      <h3 class="text-title-lg text-on-surface mb-md flex items-center gap-sm">
        <span class="material-symbols-outlined text-primary">smart_toy</span>
        AI智能审核
      </h3>
      <div class="flex flex-wrap gap-md items-end">
        <div>
          <label class="text-label-md text-on-surface-variant block mb-xs">审核类型</label>
          <select v-model="auditForm.audit_type" class="border border-outline-variant bg-surface-container-lowest rounded-lg px-md py-sm text-body-md min-w-[140px]">
            <option value="chat">聊天内容审核</option>
            <option value="crawl">采集内容审核</option>
          </select>
        </div>
        <div>
          <label class="text-label-md text-on-surface-variant block mb-xs">选择模型</label>
          <select v-model="auditForm.model_id" class="border border-outline-variant bg-surface-container-lowest rounded-lg px-md py-sm text-body-md min-w-[200px]">
            <option :value="null">默认模型{{ defaultModelName ? `（${defaultModelName}）` : '' }}</option>
            <option v-for="m in models" :key="m.id" :value="m.id">{{ m.name }}{{ m.is_default ? '（默认）' : '' }}</option>
          </select>
        </div>
        <div>
          <label class="text-label-md text-on-surface-variant block mb-xs">开始日期</label>
          <input type="date" v-model="auditForm.start_date" class="border border-outline-variant bg-surface-container-lowest rounded-lg px-md py-sm text-body-md" />
        </div>
        <div>
          <label class="text-label-md text-on-surface-variant block mb-xs">结束日期</label>
          <input type="date" v-model="auditForm.end_date" class="border border-outline-variant bg-surface-container-lowest rounded-lg px-md py-sm text-body-md" />
        </div>
        <div>
          <label class="text-label-md text-on-surface-variant block mb-xs">审核数量</label>
          <input type="number" v-model.number="auditForm.limit" min="1" max="100" class="border border-outline-variant bg-surface-container-lowest rounded-lg px-md py-sm text-body-md w-24" />
        </div>
        <button @click="runAudit" :disabled="auditing"
          class="bg-primary text-on-primary px-lg py-sm rounded-lg flex items-center gap-sm text-title-lg hover:shadow-lg transition-all active:scale-95 disabled:opacity-50">
          <span v-if="auditing" class="material-symbols-outlined animate-spin text-[20px]">progress_activity</span>
          <span v-else class="material-symbols-outlined">play_arrow</span>
          {{ auditing ? '审核中...' : '开始审核' }}
        </button>
      </div>

      <!-- 审核结果概览 -->
      <div v-if="auditResults.length > 0" class="mt-md p-md bg-surface-container-low rounded-lg">
        <p class="text-body-md text-on-surface mb-sm">本次审核结果（{{ auditResults.length }}条）：</p>
        <div class="flex flex-wrap gap-md">
          <span v-if="auditForm.audit_type === 'chat'" class="flex items-center gap-xs">
            <span class="px-sm py-xs bg-green-100 text-green-700 rounded text-label-md">正常: {{ auditResults.filter(r => r.level === 'normal').length }}</span>
            <span class="px-sm py-xs bg-amber-100 text-amber-700 rounded text-label-md">中级: {{ auditResults.filter(r => r.level === 'medium').length }}</span>
            <span class="px-sm py-xs bg-red-100 text-red-700 rounded text-label-md">高级: {{ auditResults.filter(r => r.level === 'high').length }}</span>
          </span>
          <span v-else class="flex items-center gap-xs">
            <span class="px-sm py-xs bg-green-100 text-green-700 rounded text-label-md">正面: {{ auditResults.filter(r => r.sentiment === 'positive').length }}</span>
            <span class="px-sm py-xs bg-red-100 text-red-700 rounded text-label-md">负面: {{ auditResults.filter(r => r.sentiment === 'negative').length }}</span>
            <span class="px-sm py-xs bg-gray-100 text-gray-700 rounded text-label-md">正常: {{ auditResults.filter(r => r.sentiment === 'normal').length }}</span>
          </span>
        </div>
      </div>
    </div>

    <!-- 内容列表（审核记录 + 全部内容） -->
    <div class="bg-surface-container-lowest rounded-xl border border-outline-variant shadow-sm">
      <div class="p-md border-b border-outline-variant flex items-center justify-between flex-wrap gap-sm">
        <div class="flex items-center gap-sm">
          <h3 class="text-title-lg text-on-surface flex items-center gap-sm">
            <span class="material-symbols-outlined text-primary">list_alt</span>
            {{ viewMode === 'audited' ? '审核记录' : '全部内容' }}
          </h3>
          <!-- 视图切换 -->
          <div class="flex bg-surface-container-low rounded-lg p-xs">
            <button @click="switchViewMode('audited')" :class="viewMode === 'audited' ? 'bg-primary text-on-primary' : 'text-on-surface-variant'" class="px-sm py-xs rounded text-label-md transition-colors">已审核记录</button>
            <button @click="switchViewMode('all')" :class="viewMode === 'all' ? 'bg-primary text-on-primary' : 'text-on-surface-variant'" class="px-sm py-xs rounded text-label-md transition-colors">全部内容</button>
          </div>
        </div>
        <div class="flex gap-sm">
          <select v-model="filterType" @change="viewMode === 'audited' ? loadLogs() : loadAllContent()" class="border border-outline-variant bg-surface-container-lowest rounded-lg px-md py-sm text-body-md">
            <option value="">全部类型</option>
            <option value="chat">聊天</option>
            <option value="crawl">采集</option>
          </select>
          <select v-if="viewMode === 'audited'" v-model="filterStatus" @change="loadLogs" class="border border-outline-variant bg-surface-container-lowest rounded-lg px-md py-sm text-body-md">
            <option value="">全部状态</option>
            <option value="pending">待处理</option>
            <option value="actioned">已处理</option>
          </select>
          <select v-if="viewMode === 'all'" v-model="filterAudited" @change="loadAllContent" class="border border-outline-variant bg-surface-container-lowest rounded-lg px-md py-sm text-body-md">
            <option value="">全部</option>
            <option value="yes">已审核</option>
            <option value="no">未审核</option>
          </select>
        </div>
      </div>

      <div class="max-h-[600px] overflow-y-auto custom-scrollbar">
        <!-- 已审核记录视图 -->
        <template v-if="viewMode === 'audited'">
          <div v-if="logs.length === 0" class="p-xl text-center text-body-md text-on-surface-variant">
            暂无审核记录，请先执行AI审核
          </div>
          <div v-for="log in logs" :key="log.id" class="p-md border-b border-outline-variant hover:bg-surface-container-low transition-colors">
            <div class="flex items-center justify-between mb-xs">
              <div class="flex items-center gap-sm">
                <!-- 类型标识 -->
                <span class="px-sm py-xs rounded text-label-md font-medium" :class="log.audit_type === 'chat' ? 'bg-blue-100 text-blue-700' : 'bg-purple-100 text-purple-700'">
                  {{ log.audit_type === 'chat' ? '聊天' : '采集' }}
                </span>
                <span class="text-label-md font-medium text-on-surface">{{ log.target_user || log.target_source || '未知' }}</span>
                <span class="px-sm py-xs rounded text-label-md" :class="getResultClass(log)">{{ getResultLabel(log) }}</span>
                <span class="text-label-md text-on-surface-variant">{{ formatDate(log.created_at) }}</span>
              </div>
              <span class="px-sm py-xs rounded text-label-md" :class="log.status === 'pending' ? 'bg-amber-100 text-amber-700' : 'bg-green-100 text-green-700'">
                {{ log.status === 'pending' ? '待处理' : '已处理' }}
              </span>
            </div>
            <p class="text-body-md text-on-surface mb-sm bg-surface-container-low p-sm rounded-lg">{{ log.target_content || '无内容' }}</p>
            <p class="text-body-sm text-on-surface-variant mb-sm">
              <span class="font-medium">AI判定：</span>{{ log.ai_reason || '无' }}
              <span class="ml-md text-on-surface-variant/60">模型: {{ log.ai_model_name || '默认' }}</span>
            </p>

            <!-- 操作按钮 -->
            <div v-if="log.status === 'pending'" class="flex gap-sm">
              <!-- 聊天审核操作 -->
              <template v-if="log.audit_type === 'chat'">
                <button @click="takeAction(log.id, 'pass')" class="px-sm py-xs bg-green-100 text-green-700 rounded-lg text-label-md font-medium hover:bg-green-200 transition-colors">通过</button>
                <button v-if="log.ai_result === 'chat-high'" @click="takeAction(log.id, 'ban_user')" class="px-sm py-xs bg-red-100 text-red-700 rounded-lg text-label-md font-medium hover:bg-red-200 transition-colors">封禁用户</button>
                <button v-if="log.ai_result === 'chat-high'" @click="takeAction(log.id, 'ban_group')" class="px-sm py-xs bg-orange-100 text-orange-700 rounded-lg text-label-md font-medium hover:bg-orange-200 transition-colors">封禁群聊</button>
                <button v-if="log.ai_result === 'chat-medium'" @click="takeAction(log.id, 'pass')" class="px-sm py-xs bg-amber-100 text-amber-700 rounded-lg text-label-md font-medium hover:bg-amber-200 transition-colors">黄色预警</button>
              </template>
              <!-- 采集审核操作 -->
              <template v-if="log.audit_type === 'crawl'">
                <button @click="takeAction(log.id, 'mark_positive')" class="px-sm py-xs bg-green-100 text-green-700 rounded-lg text-label-md font-medium hover:bg-green-200 transition-colors">标记正面</button>
                <button @click="takeAction(log.id, 'mark_negative')" class="px-sm py-xs bg-red-100 text-red-700 rounded-lg text-label-md font-medium hover:bg-red-200 transition-colors">标记负面</button>
                <button @click="takeAction(log.id, 'mark_normal')" class="px-sm py-xs bg-gray-100 text-gray-700 rounded-lg text-label-md font-medium hover:bg-gray-200 transition-colors">标记正常</button>
              </template>
            </div>
            <div v-else class="flex items-center gap-sm text-body-sm text-on-surface-variant">
              <span class="material-symbols-outlined text-[16px] text-green-600">check</span>
              操作: {{ getActionLabel(log.action) }} | 操作人: {{ log.action_by }}
            </div>
          </div>
        </template>

        <!-- 全部内容视图 -->
        <template v-if="viewMode === 'all'">
          <div v-if="allContent.length === 0" class="p-xl text-center text-body-md text-on-surface-variant">
            暂无内容
          </div>
          <div v-for="item in allContent" :key="`${item.content_type}-${item.id}`" class="p-md border-b border-outline-variant hover:bg-surface-container-low transition-colors">
            <div class="flex items-center justify-between mb-xs">
              <div class="flex items-center gap-sm">
                <!-- 类型标识 -->
                <span class="px-sm py-xs rounded text-label-md font-medium" :class="item.content_type === 'chat' ? 'bg-blue-100 text-blue-700' : 'bg-purple-100 text-purple-700'">
                  {{ item.content_type === 'chat' ? '聊天' : '采集' }}
                </span>
                <span class="text-label-md font-medium text-on-surface">{{ item.source || '未知' }}</span>
                <!-- 审核状态标识 -->
                <span v-if="item.is_audited" class="px-sm py-xs rounded text-label-md" :class="getResultClassByResult(item.ai_result)">{{ getResultLabelByResult(item.ai_result) }}</span>
                <span v-else class="px-sm py-xs rounded text-label-md bg-gray-100 text-gray-500">未审核</span>
                <span class="text-label-md text-on-surface-variant">{{ formatDate(item.created_at) }}</span>
              </div>
              <span v-if="item.is_audited" class="px-sm py-xs rounded text-label-md" :class="item.status === 'pending' ? 'bg-amber-100 text-amber-700' : 'bg-green-100 text-green-700'">
                {{ item.status === 'pending' ? '待处理' : '已处理' }}
              </span>
              <span v-else class="px-sm py-xs rounded text-label-md bg-surface-container-high text-on-surface-variant">待审核</span>
            </div>
            <p class="text-body-md text-on-surface mb-sm bg-surface-container-low p-sm rounded-lg">{{ item.content || '无内容' }}</p>
            <p v-if="item.is_audited" class="text-body-sm text-on-surface-variant mb-sm">
              <span class="font-medium">AI判定：</span>{{ item.ai_reason || '无' }}
              <span class="ml-md text-on-surface-variant/60">审核时间: {{ formatDate(item.audited_at) }}</span>
            </p>
          </div>
        </template>
      </div>

      <!-- 分页 -->
      <div v-if="(viewMode === 'audited' && logsTotal > 20) || (viewMode === 'all' && allContentTotal > 20)" class="p-md border-t border-outline-variant flex items-center justify-between">
        <span class="text-body-sm text-on-surface-variant">共 {{ viewMode === 'audited' ? logsTotal : allContentTotal }} 条</span>
        <div class="flex gap-sm">
          <button @click="changePage(-1)" :disabled="(viewMode === 'audited' ? page : allContentPage) <= 1" class="px-sm py-xs border border-outline-variant rounded text-body-sm disabled:opacity-30 hover:bg-surface-container-low">上一页</button>
          <span class="px-sm py-xs text-body-sm">{{ viewMode === 'audited' ? page : allContentPage }} / {{ Math.ceil((viewMode === 'audited' ? logsTotal : allContentTotal) / 20) }}</span>
          <button @click="changePage(1)" :disabled="(viewMode === 'audited' ? page : allContentPage) >= Math.ceil((viewMode === 'audited' ? logsTotal : allContentTotal) / 20)" class="px-sm py-xs border border-outline-variant rounded text-body-sm disabled:opacity-30 hover:bg-surface-container-low">下一页</button>
        </div>
      </div>
    </div>

    <!-- Toast -->
    <div v-if="toast.show" class="fixed bottom-xl left-1/2 -translate-x-1/2 z-[200] px-lg py-sm rounded-lg shadow-lg text-white"
      :class="toast.type === 'success' ? 'bg-green-600' : (toast.type === 'error' ? 'bg-red-600' : 'bg-primary')">
      {{ toast.message }}
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'

const API_BASE = 'http://localhost:8001/api/admin'
const token = () => sessionStorage.getItem('admin_token')
const headers = () => ({ 'Authorization': `Bearer ${token()}`, 'Content-Type': 'application/json' })

// 状态
const stats = ref({})
const models = ref([])
const logs = ref([])
const logsTotal = ref(0)
const page = ref(1)
const filterType = ref('')
const filterStatus = ref('')
const filterAudited = ref('')
const viewMode = ref('audited') // audited / all
const allContent = ref([])
const allContentTotal = ref(0)
const allContentPage = ref(1)
const auditing = ref(false)
const auditResults = ref([])
const toast = ref({ show: false, message: '', type: 'success' })

// 默认模型名称
const defaultModelName = computed(() => {
  const m = models.value.find(m => m.is_default)
  return m ? m.name : ''
})

const auditForm = ref({
  audit_type: 'chat',
  model_id: null,
  start_date: '',
  end_date: '',
  limit: 50,
})

function showToast(message, type = 'success') {
  toast.value = { show: true, message, type }
  setTimeout(() => { toast.value.show = false }, 3000)
}

function formatDate(dt) {
  if (!dt) return ''
  return new Date(dt).toLocaleString('zh-CN', { hour12: false })
}

function getResultLabel(log) {
  const map = {
    'chat-normal': '正常',
    'chat-medium': '中级敏感',
    'chat-high': '高级敏感',
    'crawl-positive': '正面',
    'crawl-negative': '负面',
    'crawl-normal': '正常',
  }
  return map[log.ai_result] || log.ai_result || '未知'
}

function getResultClass(log) {
  const map = {
    'chat-normal': 'bg-green-100 text-green-700',
    'chat-medium': 'bg-amber-100 text-amber-700',
    'chat-high': 'bg-red-100 text-red-700',
    'crawl-positive': 'bg-green-100 text-green-700',
    'crawl-negative': 'bg-red-100 text-red-700',
    'crawl-normal': 'bg-gray-100 text-gray-700',
  }
  return map[log.ai_result] || 'bg-gray-100 text-gray-700'
}

function getActionLabel(action) {
  const map = {
    'pass': '通过',
    'auto_pass': 'AI自动通过',
    'ban_user': '封禁用户',
    'ban_group': '封禁群聊',
    'mark_positive': '标记正面',
    'mark_negative': '标记负面',
    'mark_normal': '标记正常',
  }
  return map[action] || action || '无'
}

// 全部内容视图的结果标签和样式（直接用 ai_result 字符串）
function getResultLabelByResult(aiResult) {
  const map = {
    'chat-normal': '正常',
    'chat-medium': '中级敏感',
    'chat-high': '高级敏感',
    'crawl-positive': '正面',
    'crawl-negative': '负面',
    'crawl-normal': '正常',
  }
  return map[aiResult] || aiResult || '未知'
}

function getResultClassByResult(aiResult) {
  const map = {
    'chat-normal': 'bg-green-100 text-green-700',
    'chat-medium': 'bg-amber-100 text-amber-700',
    'chat-high': 'bg-red-100 text-red-700',
    'crawl-positive': 'bg-green-100 text-green-700',
    'crawl-negative': 'bg-red-100 text-red-700',
    'crawl-normal': 'bg-gray-100 text-gray-700',
  }
  return map[aiResult] || 'bg-gray-100 text-gray-700'
}

function switchViewMode(mode) {
  viewMode.value = mode
  if (mode === 'all') {
    allContentPage.value = 1
    loadAllContent()
  } else {
    page.value = 1
    loadLogs()
  }
}

async function loadStats() {
  try {
    const res = await fetch(`${API_BASE}/moderation/stats`, { headers: headers() })
    const data = await res.json()
    if (data.code === 200) stats.value = data.data
  } catch (e) { console.error(e) }
}

async function loadModels() {
  try {
    const res = await fetch(`${API_BASE}/models`, { headers: headers() })
    const data = await res.json()
    if (data.code === 200) {
      const items = data.data?.items || data.data || []
      models.value = items.filter(m => m.is_active)
    }
  } catch (e) { console.error(e) }
}

async function loadLogs() {
  try {
    const params = new URLSearchParams()
    if (filterType.value) params.set('audit_type', filterType.value)
    if (filterStatus.value) params.set('status', filterStatus.value)
    params.set('page', page.value)
    params.set('page_size', 20)
    const res = await fetch(`${API_BASE}/moderation/logs?${params}`, { headers: headers() })
    const data = await res.json()
    if (data.code === 200) {
      logs.value = data.data.items
      logsTotal.value = data.data.total
    }
  } catch (e) { console.error(e) }
}

function changePage(delta) {
  if (viewMode.value === 'all') {
    allContentPage.value += delta
    loadAllContent()
  } else {
    page.value += delta
    loadLogs()
  }
}

async function loadAllContent() {
  try {
    const params = new URLSearchParams()
    // 全部内容视图的content_type默认按筛选，无筛选时默认显示采集（因为采集内容更多）
    params.set('content_type', filterType.value || 'crawl')
    if (filterAudited.value) params.set('audited', filterAudited.value)
    params.set('page', allContentPage.value)
    params.set('page_size', 20)
    const res = await fetch(`${API_BASE}/moderation/all-content?${params}`, { headers: headers() })
    const data = await res.json()
    if (data.code === 200) {
      allContent.value = data.data.items
      allContentTotal.value = data.data.total
    }
  } catch (e) { console.error(e) }
}

async function runAudit() {
  auditing.value = true
  auditResults.value = []
  try {
    const res = await fetch(`${API_BASE}/moderation/audit`, {
      method: 'POST',
      headers: headers(),
      body: JSON.stringify(auditForm.value),
    })
    const data = await res.json()
    if (data.code === 200) {
      auditResults.value = data.data?.results || []
      showToast(data.message, 'success')
      // 审核后自动切换到对应类型的审核记录
      filterType.value = auditForm.value.audit_type
      loadStats()
      if (viewMode.value === 'all') {
        loadAllContent()
      } else {
        loadLogs()
      }
    } else {
      showToast(data.message || '审核失败', 'error')
    }
  } catch (e) {
    showToast('审核失败: ' + e.message, 'error')
  } finally {
    auditing.value = false
  }
}

async function takeAction(logId, action) {
  try {
    const res = await fetch(`${API_BASE}/moderation/${logId}/action`, {
      method: 'POST',
      headers: headers(),
      body: JSON.stringify({ action }),
    })
    const data = await res.json()
    if (data.code === 200) {
      showToast('操作成功', 'success')
      loadStats()
      loadLogs()
    } else {
      showToast(data.message || '操作失败', 'error')
    }
  } catch (e) {
    showToast('操作失败: ' + e.message, 'error')
  }
}

onMounted(() => {
  loadStats()
  loadModels()
  loadLogs()
})
</script>
