<template>
  <div>
    <div class="flex items-end justify-between mb-xl">
      <div>
        <h2 class="text-headline-lg text-on-surface">数据仓库管理</h2>
        <p class="text-body-lg text-on-surface-variant mt-sm">跨库查询支撑、数据列表与溯源管理。</p>
      </div>
      <div class="flex gap-sm">
        <button class="px-lg py-sm border border-outline-variant rounded-lg text-body-md text-on-surface-variant hover:bg-surface-container-low transition-colors">
          <span class="material-symbols-outlined text-[16px] align-middle mr-xs">download</span>导出数据
        </button>
      </div>
    </div>

    <!-- Tab切换 -->
    <div class="flex items-center gap-sm mb-lg border-b border-outline-variant">
      <button v-for="tab in tabs" :key="tab.value" @click="activeTab = tab.value"
        class="px-lg py-sm text-title-md font-medium transition-colors border-b-2 -mb-px"
        :class="activeTab === tab.value ? 'border-primary text-primary' : 'border-transparent text-on-surface-variant hover:text-on-surface'">
        {{ tab.label }}
        <span v-if="tab.count !== undefined" class="ml-xs px-xs py-xs rounded text-label-md" :class="activeTab === tab.value ? 'bg-primary/10 text-primary' : 'bg-surface-container-low text-on-surface-variant'">{{ tab.count }}</span>
      </button>
    </div>

    <!-- 采集数据 Tab -->
    <div v-if="activeTab === 'crawled'">
      <!-- 筛选 -->
      <div class="flex items-center gap-md mb-lg">
        <div class="flex-1 flex items-center bg-surface-container-lowest border border-outline-variant rounded-lg px-md py-xs">
          <span class="material-symbols-outlined text-on-surface-variant mr-sm">search</span>
          <input v-model="crawlSearch" type="text" placeholder="搜索标题或关键字..." class="flex-1 bg-transparent outline-none text-body-md text-on-surface placeholder:text-on-surface-variant" @keyup.enter="loadCrawledData" />
        </div>
        <select v-model="crawlStatusFilter" class="border border-outline-variant rounded-lg bg-surface-container-lowest text-body-md px-md py-xs outline-none">
          <option value="">全部状态</option>
          <option value="saved">已保存</option>
          <option value="pending">待处理</option>
          <option value="discarded">已丢弃</option>
        </select>
        <select v-model="crawlSourceFilter" class="border border-outline-variant rounded-lg bg-surface-container-lowest text-body-md px-md py-xs outline-none">
          <option value="">全部数据源</option>
          <option v-for="s in crawlSources" :key="s.id" :value="s.id">{{ s.name }}</option>
        </select>
        <button @click="loadCrawledData" class="px-md py-xs rounded-lg bg-primary text-on-primary text-label-md font-medium hover:shadow-lg transition-all">搜索</button>
      </div>

      <!-- 采集数据列表 -->
      <div class="bg-surface-container-lowest rounded-xl border border-outline-variant shadow-sm overflow-hidden">
        <table class="w-full">
          <thead>
            <tr class="border-b border-outline-variant bg-surface-container-low">
              <th class="text-left px-md py-sm text-label-md font-bold text-on-surface-variant">标题</th>
              <th class="text-left px-md py-sm text-label-md font-bold text-on-surface-variant">数据源</th>
              <th class="text-left px-md py-sm text-label-md font-bold text-on-surface-variant">关键字</th>
              <th class="text-left px-md py-sm text-label-md font-bold text-on-surface-variant">发布日期</th>
              <th class="text-left px-md py-sm text-label-md font-bold text-on-surface-variant">状态</th>
              <th class="text-left px-md py-sm text-label-md font-bold text-on-surface-variant">深度采集</th>
              <th class="text-left px-md py-sm text-label-md font-bold text-on-surface-variant">采集时间</th>
              <th class="text-right px-md py-sm text-label-md font-bold text-on-surface-variant">操作</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="item in crawledData" :key="item.id" class="border-b border-outline-variant/50 hover:bg-surface-container-low transition-colors">
              <td class="px-md py-sm">
                <a v-if="item.url" :href="item.url" target="_blank" class="text-body-md font-medium text-primary hover:underline block max-w-[300px] truncate">{{ item.title || '无标题' }}</a>
                <p v-else class="text-body-md font-medium text-on-surface max-w-[300px] truncate">{{ item.title || '无标题' }}</p>
                <p v-if="item.summary" class="text-label-md text-on-surface-variant truncate max-w-[300px]">{{ item.summary }}</p>
              </td>
              <td class="px-md py-sm text-body-md text-on-surface-variant">{{ item.source_name || '-' }}</td>
              <td class="px-md py-sm">
                <span v-if="item.keyword" class="px-sm py-xs bg-surface-container-low rounded text-label-md text-on-surface-variant">{{ item.keyword }}</span>
                <span v-else class="text-on-surface-variant/40">-</span>
              </td>
              <td class="px-md py-sm text-body-md text-on-surface-variant">{{ item.publish_date || '-' }}</td>
              <td class="px-md py-sm">
                <span class="px-sm py-xs rounded text-label-md" :class="getCrawlStatusClass(item.status)">{{ getCrawlStatusLabel(item.status) }}</span>
              </td>
              <td class="px-md py-sm">
                <span v-if="item.deep_status === 'completed'" class="px-sm py-xs rounded text-label-md bg-purple-100 text-purple-700 flex items-center gap-xs w-fit">
                  <span class="material-symbols-outlined text-[14px]">check_circle</span>已完成
                </span>
                <span v-else-if="item.deep_status === 'processing'" class="px-sm py-xs rounded text-label-md bg-blue-100 text-blue-700 flex items-center gap-xs w-fit">
                  <span class="material-symbols-outlined text-[14px] animate-spin">progress_activity</span>处理中
                </span>
                <span v-else-if="item.deep_status === 'failed'" class="px-sm py-xs rounded text-label-md bg-red-100 text-red-700 flex items-center gap-xs w-fit" :title="item.deep_error">
                  <span class="material-symbols-outlined text-[14px]">error</span>失败
                </span>
                <span v-else class="px-sm py-xs rounded text-label-md bg-gray-100 text-gray-500">未采集</span>
              </td>
              <td class="px-md py-sm text-body-md text-on-surface-variant">{{ formatDate(item.created_at) }}</td>
              <td class="px-md py-sm text-right">
                <div class="flex items-center justify-end gap-xs">
                  <button @click="viewDetail(item)" class="p-xs rounded hover:bg-surface-container-low transition-colors" title="查看详情">
                    <span class="material-symbols-outlined text-[18px] text-on-surface-variant">visibility</span>
                  </button>
                  <button @click="startDeepCrawl(item)" :disabled="!item.url || deepCrawlLoading[item.id]" class="p-xs rounded hover:bg-purple-50 transition-colors disabled:opacity-40 disabled:cursor-not-allowed" :title="!item.url ? '无URL无法深度采集' : (item.deep_status === 'completed' ? '重新深度采集' : '智能深度采集')">
                    <span v-if="deepCrawlLoading[item.id]" class="material-symbols-outlined text-[18px] text-purple-600 animate-spin">progress_activity</span>
                    <span v-else class="material-symbols-outlined text-[18px]" :class="item.deep_status === 'completed' ? 'text-purple-600' : 'text-purple-500'">auto_awesome</span>
                  </button>
                  <button v-if="item.status !== 'saved'" @click="saveItem(item)" class="p-xs rounded hover:bg-surface-container-low transition-colors" title="保存">
                    <span class="material-symbols-outlined text-[18px] text-green-600">save</span>
                  </button>
                  <button @click="deleteCrawlItem(item)" class="p-xs rounded hover:bg-error-container/20 transition-colors" title="删除">
                    <span class="material-symbols-outlined text-[18px] text-error">delete</span>
                  </button>
                </div>
              </td>
            </tr>
            <tr v-if="crawledData.length === 0">
              <td colspan="8" class="px-md py-xl text-center text-body-md text-on-surface-variant">暂无采集数据，请前往<a href="/data-collection" class="text-primary hover:underline">数据采集</a>页面进行采集</td>
            </tr>
          </tbody>
        </table>
      </div>
    </div>

    <!-- 数据库表 Tab -->
    <div v-else>
      <!-- Database Overview -->
      <div class="grid grid-cols-1 md:grid-cols-3 gap-gutter mb-lg">
        <div v-for="db in databases" :key="db.name" class="bg-surface-container-lowest rounded-xl border border-outline-variant shadow-sm p-md">
          <div class="flex items-center gap-sm mb-md">
            <div class="w-10 h-10 rounded-lg flex items-center justify-center" :class="db.bgClass">
              <span class="material-symbols-outlined" :class="db.iconClass">storage</span>
            </div>
            <div>
              <h3 class="text-title-lg text-on-surface">{{ db.name }}</h3>
              <p class="text-label-md text-on-surface-variant">{{ db.type }}</p>
            </div>
          </div>
          <div class="grid grid-cols-2 gap-sm mb-md">
            <div class="p-sm bg-surface-container-low rounded-lg">
              <p class="text-label-md text-on-surface-variant">数据表</p>
              <p class="text-headline-sm font-bold text-on-surface">{{ db.tables }}</p>
            </div>
            <div class="p-sm bg-surface-container-low rounded-lg">
              <p class="text-label-md text-on-surface-variant">总记录</p>
              <p class="text-headline-sm font-bold text-on-surface">{{ db.records }}</p>
            </div>
          </div>
          <div class="flex items-center justify-between pt-sm border-t border-outline-variant">
            <span class="text-label-md text-on-surface-variant">存储: {{ db.size }}</span>
            <button class="text-label-md text-primary hover:underline">查询</button>
          </div>
        </div>
      </div>

      <!-- Data Table List -->
      <div class="bg-surface-container-lowest rounded-xl border border-outline-variant shadow-sm overflow-hidden">
        <div class="p-md border-b border-outline-variant flex items-center justify-between bg-surface-container-low">
          <div class="flex items-center gap-sm">
            <span class="text-title-lg">数据表列表</span>
            <select class="border-outline-variant bg-surface-container-lowest rounded-lg text-body-md px-md py-sm">
              <option>全部数据库</option>
              <option>政务库</option>
              <option>企业库</option>
              <option>科研库</option>
            </select>
          </div>
        </div>
        <div class="overflow-x-auto custom-scrollbar">
          <table class="w-full text-left border-collapse">
            <thead class="bg-surface-container-low">
              <tr>
                <th class="px-lg py-md text-label-md text-on-surface-variant uppercase border-b border-outline-variant">表名</th>
                <th class="px-lg py-md text-label-md text-on-surface-variant uppercase border-b border-outline-variant">所属库</th>
                <th class="px-lg py-md text-label-md text-on-surface-variant uppercase border-b border-outline-variant">记录数</th>
                <th class="px-lg py-md text-label-md text-on-surface-variant uppercase border-b border-outline-variant">更新时间</th>
                <th class="px-lg py-md text-label-md text-on-surface-variant uppercase border-b border-outline-variant">溯源</th>
                <th class="px-lg py-md text-label-md text-on-surface-variant uppercase border-b border-outline-variant text-right">操作</th>
              </tr>
            </thead>
            <tbody class="divide-y divide-outline-variant">
              <tr v-for="table in tableList" :key="table.name" class="hover:bg-surface-container-low transition-colors group">
                <td class="px-lg py-md">
                  <div class="flex items-center gap-sm">
                    <span class="material-symbols-outlined text-primary text-[20px]">table_chart</span>
                    <span class="text-body-lg font-medium text-on-surface">{{ table.name }}</span>
                  </div>
                </td>
                <td class="px-lg py-md"><span class="px-sm py-xs rounded text-label-md" :class="table.dbClass">{{ table.db }}</span></td>
                <td class="px-lg py-md text-body-md text-on-surface">{{ table.records }}</td>
                <td class="px-lg py-md text-body-md text-on-surface-variant">{{ table.updated }}</td>
                <td class="px-lg py-md">
                  <div class="flex items-center gap-xs text-primary">
                    <span class="material-symbols-outlined text-[16px]">link</span>
                    <span class="text-label-md">{{ table.source }}</span>
                  </div>
                </td>
                <td class="px-lg py-md text-right">
                  <div class="flex items-center justify-end gap-sm opacity-60 group-hover:opacity-100 transition-opacity">
                    <button class="p-1 hover:text-primary transition-colors" title="查看"><span class="material-symbols-outlined">visibility</span></button>
                    <button class="p-1 hover:text-primary transition-colors" title="编辑"><span class="material-symbols-outlined">edit</span></button>
                    <button class="p-1 hover:text-primary transition-colors" title="溯源"><span class="material-symbols-outlined">history</span></button>
                  </div>
                </td>
              </tr>
            </tbody>
          </table>
        </div>
      </div>
    </div>

    <!-- 详情查看对话框 -->
    <div v-if="showDetailDialog" class="fixed inset-0 bg-black/50 flex items-center justify-center z-[100]" @click.self="showDetailDialog = false">
      <div class="bg-surface rounded-xl shadow-2xl w-[800px] max-h-[90vh] overflow-y-auto">
        <div class="p-md border-b border-outline-variant flex items-center justify-between sticky top-0 bg-surface z-10">
          <h3 class="text-title-lg text-on-surface">数据详情</h3>
          <div class="flex items-center gap-sm">
            <button v-if="detailItem && detailItem.url" @click="startDeepCrawl(detailItem)" :disabled="deepCrawlLoading[detailItem.id]" class="px-md py-xs rounded-lg bg-purple-600 text-white text-label-md font-medium hover:bg-purple-700 transition-colors disabled:opacity-50 flex items-center gap-xs">
              <span v-if="deepCrawlLoading[detailItem.id]" class="material-symbols-outlined text-[16px] animate-spin">progress_activity</span>
              <span v-else class="material-symbols-outlined text-[16px]">auto_awesome</span>
              {{ detailItem.deep_status === 'completed' ? '重新深度采集' : '智能深度采集' }}
            </button>
            <button @click="showDetailDialog = false" class="p-xs rounded hover:bg-surface-container-low transition-colors">
              <span class="material-symbols-outlined text-on-surface-variant">close</span>
            </button>
          </div>
        </div>
        <div class="p-md space-y-md" v-if="detailItem">
          <div>
            <p class="text-label-md text-on-surface-variant mb-xs">标题</p>
            <p class="text-body-lg font-medium text-on-surface">{{ detailItem.title }}</p>
          </div>
          <div v-if="detailItem.url">
            <p class="text-label-md text-on-surface-variant mb-xs">原始链接</p>
            <a :href="detailItem.url" target="_blank" class="text-primary hover:underline text-body-md break-all">{{ detailItem.url }}</a>
          </div>
          <div v-if="detailItem.summary">
            <p class="text-label-md text-on-surface-variant mb-xs">摘要</p>
            <div class="p-md bg-primary/5 rounded-lg text-body-md text-on-surface border-l-4 border-primary">{{ detailItem.summary }}</div>
          </div>
          <div v-if="detailItem.content && detailItem.content !== detailItem.summary">
            <p class="text-label-md text-on-surface-variant mb-xs">完整内容</p>
            <div class="p-md bg-surface-container-low rounded-lg text-body-md text-on-surface whitespace-pre-wrap max-h-[300px] overflow-y-auto">{{ detailItem.content }}</div>
          </div>
          <div v-if="!detailItem.content && !detailItem.summary" class="p-md bg-surface-container-low rounded-lg text-body-md text-on-surface-variant text-center">
            暂无详细内容
          </div>

          <!-- 智能深度采集结果 -->
          <div v-if="detailItem.deep_status === 'completed'" class="border-t border-outline-variant pt-md space-y-md">
            <div class="flex items-center gap-sm">
              <span class="material-symbols-outlined text-purple-600">auto_awesome</span>
              <h4 class="text-title-md font-medium text-on-surface">智能深度采集结果</h4>
              <span class="px-sm py-xs rounded text-label-md bg-purple-100 text-purple-700">已完成</span>
            </div>

            <!-- AI摘要 -->
            <div v-if="detailItem.ai_summary">
              <p class="text-label-md text-on-surface-variant mb-xs">AI内容摘要</p>
              <div class="p-md bg-purple-50 rounded-lg text-body-md text-on-surface border-l-4 border-purple-500">{{ detailItem.ai_summary }}</div>
            </div>

            <!-- 关键信息 -->
            <div v-if="detailItem.key_entities">
              <p class="text-label-md text-on-surface-variant mb-xs">关键信息提取</p>
              <div class="space-y-sm">
                <div v-if="detailItem.key_entities.keywords && detailItem.key_entities.keywords.length" class="flex items-start gap-sm">
                  <span class="text-label-md font-medium text-on-surface-variant min-w-[80px]">关键词</span>
                  <div class="flex flex-wrap gap-xs flex-1">
                    <span v-for="k in detailItem.key_entities.keywords" :key="k" class="px-sm py-xs bg-blue-100 text-blue-700 rounded text-label-md">{{ k }}</span>
                  </div>
                </div>
                <div v-if="detailItem.key_entities.locations && detailItem.key_entities.locations.length" class="flex items-start gap-sm">
                  <span class="text-label-md font-medium text-on-surface-variant min-w-[80px]">地名</span>
                  <div class="flex flex-wrap gap-xs flex-1">
                    <span v-for="k in detailItem.key_entities.locations" :key="k" class="px-sm py-xs bg-green-100 text-green-700 rounded text-label-md">{{ k }}</span>
                  </div>
                </div>
                <div v-if="detailItem.key_entities.persons && detailItem.key_entities.persons.length" class="flex items-start gap-sm">
                  <span class="text-label-md font-medium text-on-surface-variant min-w-[80px]">人名</span>
                  <div class="flex flex-wrap gap-xs flex-1">
                    <span v-for="k in detailItem.key_entities.persons" :key="k" class="px-sm py-xs bg-orange-100 text-orange-700 rounded text-label-md">{{ k }}</span>
                  </div>
                </div>
                <div v-if="detailItem.key_entities.organizations && detailItem.key_entities.organizations.length" class="flex items-start gap-sm">
                  <span class="text-label-md font-medium text-on-surface-variant min-w-[80px]">机构</span>
                  <div class="flex flex-wrap gap-xs flex-1">
                    <span v-for="k in detailItem.key_entities.organizations" :key="k" class="px-sm py-xs bg-purple-100 text-purple-700 rounded text-label-md">{{ k }}</span>
                  </div>
                </div>
                <div v-if="detailItem.key_entities.events && detailItem.key_entities.events.length" class="flex items-start gap-sm">
                  <span class="text-label-md font-medium text-on-surface-variant min-w-[80px]">事件</span>
                  <div class="flex flex-wrap gap-xs flex-1">
                    <span v-for="k in detailItem.key_entities.events" :key="k" class="px-sm py-xs bg-red-100 text-red-700 rounded text-label-md">{{ k }}</span>
                  </div>
                </div>
                <div v-if="detailItem.key_entities.dates && detailItem.key_entities.dates.length" class="flex items-start gap-sm">
                  <span class="text-label-md font-medium text-on-surface-variant min-w-[80px]">日期</span>
                  <div class="flex flex-wrap gap-xs flex-1">
                    <span v-for="k in detailItem.key_entities.dates" :key="k" class="px-sm py-xs bg-gray-100 text-gray-700 rounded text-label-md">{{ k }}</span>
                  </div>
                </div>
                <div v-if="detailItem.key_entities.topics && detailItem.key_entities.topics.length" class="flex items-start gap-sm">
                  <span class="text-label-md font-medium text-on-surface-variant min-w-[80px]">主题</span>
                  <div class="flex flex-wrap gap-xs flex-1">
                    <span v-for="k in detailItem.key_entities.topics" :key="k" class="px-sm py-xs bg-teal-100 text-teal-700 rounded text-label-md">{{ k }}</span>
                  </div>
                </div>
              </div>
            </div>

            <!-- 原始Markdown内容（可折叠） -->
            <div v-if="detailItem.deep_content">
              <details>
                <summary class="text-label-md font-medium text-on-surface-variant cursor-pointer hover:text-on-surface">查看原始Markdown内容</summary>
                <div class="mt-sm p-md bg-surface-container-low rounded-lg text-body-sm text-on-surface-variant whitespace-pre-wrap max-h-[300px] overflow-y-auto font-mono">{{ detailItem.deep_content }}</div>
              </details>
            </div>
          </div>

          <!-- 深度采集失败提示 -->
          <div v-else-if="detailItem.deep_status === 'failed'" class="border-t border-outline-variant pt-md">
            <div class="p-md bg-red-50 rounded-lg border border-red-200">
              <div class="flex items-center gap-sm mb-xs">
                <span class="material-symbols-outlined text-red-600">error</span>
                <span class="text-body-md font-medium text-red-700">深度采集失败</span>
              </div>
              <p class="text-body-sm text-red-600">{{ detailItem.deep_error }}</p>
            </div>
          </div>

          <!-- 深度采集未开始提示 -->
          <div v-else-if="detailItem.deep_status === 'none' || !detailItem.deep_status" class="border-t border-outline-variant pt-md">
            <div class="p-md bg-surface-container-low rounded-lg text-center">
              <span class="material-symbols-outlined text-[32px] text-on-surface-variant/40">auto_awesome</span>
              <p class="text-body-md text-on-surface-variant mt-xs">尚未进行智能深度采集</p>
              <p class="text-body-sm text-on-surface-variant/60 mt-xs">点击上方"智能深度采集"按钮，使用AI分析页面内容并提取关键信息</p>
            </div>
          </div>

          <div class="grid grid-cols-3 gap-sm border-t border-outline-variant pt-md">
            <div v-if="detailItem.source_name">
              <p class="text-label-md text-on-surface-variant mb-xs">数据源</p>
              <p class="text-body-md text-on-surface">{{ detailItem.source_name }}</p>
            </div>
            <div v-if="detailItem.keyword">
              <p class="text-label-md text-on-surface-variant mb-xs">关键字</p>
              <p class="text-body-md text-on-surface">{{ detailItem.keyword }}</p>
            </div>
            <div v-if="detailItem.publish_date">
              <p class="text-label-md text-on-surface-variant mb-xs">发布日期</p>
              <p class="text-body-md text-on-surface">{{ detailItem.publish_date }}</p>
            </div>
          </div>
        </div>
      </div>
    </div>

    <!-- Toast 提示 -->
    <div v-if="toast.show" class="fixed bottom-xl left-1/2 -translate-x-1/2 z-[200] px-lg py-sm rounded-lg shadow-lg flex items-center gap-sm text-body-md"
      :class="toast.type === 'success' ? 'bg-green-600 text-white' : (toast.type === 'error' ? 'bg-red-600 text-white' : 'bg-purple-600 text-white')">
      <span class="material-symbols-outlined text-[20px]">{{ toast.type === 'success' ? 'check_circle' : (toast.type === 'error' ? 'error' : 'auto_awesome') }}</span>
      {{ toast.message }}
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'

const API_BASE = 'http://localhost:8001/api/admin/crawl'
const token = () => sessionStorage.getItem('admin_token')
const headers = () => ({ 'Authorization': `Bearer ${token()}`, 'Content-Type': 'application/json' })

const activeTab = ref('crawled')
const tabs = computed(() => [
  { value: 'crawled', label: '采集数据', count: crawledData.value.length },
  { value: 'database', label: '数据库表' },
])

// 采集数据相关
const crawlSearch = ref('')
const crawlStatusFilter = ref('')
const crawlSourceFilter = ref('')
const crawledData = ref([])
const crawlSources = ref([])
const showDetailDialog = ref(false)
const detailItem = ref(null)
const deepCrawlLoading = ref({})
const toast = ref({ show: false, message: '', type: 'success' })

function showToast(message, type = 'success') {
  toast.value = { show: true, message, type }
  setTimeout(() => { toast.value.show = false }, 3000)
}

// 数据库表相关
const databases = ref([
  { name: '政务库', type: 'MySQL 8.0', tables: 24, records: '156万', size: '2.3GB', bgClass: 'bg-primary/10', iconClass: 'text-primary' },
  { name: '企业库', type: 'PostgreSQL 15', tables: 18, records: '89万', size: '1.8GB', bgClass: 'bg-green-100', iconClass: 'text-green-700' },
  { name: '科研库', type: 'MySQL 8.0', tables: 12, records: '45万', size: '0.9GB', bgClass: 'bg-amber-100', iconClass: 'text-amber-700' },
])

const tableList = ref([
  { name: 'gov_records', db: '政务库', dbClass: 'bg-primary/10 text-primary', records: '32,450', updated: '2023-11-20 02:00', source: '政务公开网' },
  { name: 'enterprise_data', db: '企业库', dbClass: 'bg-green-100 text-green-700', records: '1,280', updated: '2023-11-20 02:00', source: '企业数据API' },
  { name: 'research_projects', db: '科研库', dbClass: 'bg-amber-100 text-amber-700', records: '8,560', updated: '2023-11-20 06:00', source: '科研数据平台' },
  { name: 'social_media', db: '政务库', dbClass: 'bg-primary/10 text-primary', records: '4,200', updated: '2023-11-19 00:00', source: '社交媒体爬虫' },
  { name: 'iot_sensors', db: '企业库', dbClass: 'bg-green-100 text-green-700', records: '128,900', updated: '2023-11-20 14:30', source: 'IoT传感器' },
])

async function loadCrawledData() {
  try {
    const params = new URLSearchParams()
    if (crawlStatusFilter.value) params.set('status', crawlStatusFilter.value)
    if (crawlSourceFilter.value) params.set('source_id', crawlSourceFilter.value)
    if (crawlSearch.value) params.set('keyword', crawlSearch.value)
    params.set('limit', '100')

    const res = await fetch(`${API_BASE}/data?${params}`, { headers: headers() })
    const data = await res.json()
    if (data.code === 200) {
      crawledData.value = data.data.items || []
    }
  } catch (e) {
    console.error('加载采集数据失败', e)
  }
}

async function loadCrawlSources() {
  try {
    const res = await fetch(`${API_BASE}/sources`, { headers: headers() })
    const data = await res.json()
    if (data.code === 200) {
      crawlSources.value = data.data.items || []
    }
  } catch (e) {
    console.error('加载数据源失败', e)
  }
}

function viewDetail(item) {
  detailItem.value = item
  showDetailDialog.value = true
}

async function startDeepCrawl(item) {
  if (!item.url) {
    showToast('该数据没有URL，无法进行深度采集', 'error')
    return
  }
  // 设置loading状态
  deepCrawlLoading.value[item.id] = true
  // 立即更新本地状态为processing
  item.deep_status = 'processing'
  showToast('开始智能深度采集，请稍候（可能需要1-2分钟）...', 'info')

  try {
    const res = await fetch(`${API_BASE}/data/${item.id}/deep-crawl`, {
      method: 'POST',
      headers: headers(),
    })
    const data = await res.json()
    if (data.code === 200) {
      // 更新本地数据
      Object.assign(item, data.data)
      if (detailItem.value && detailItem.value.id === item.id) {
        Object.assign(detailItem.value, data.data)
      }
      showToast('智能深度采集完成！AI已提取关键信息和摘要', 'success')
      // 刷新列表
      await loadCrawledData()
    } else {
      item.deep_status = 'failed'
      item.deep_error = data.message
      showToast(data.message || '深度采集失败', 'error')
    }
  } catch (e) {
    item.deep_status = 'failed'
    item.deep_error = e.message
    showToast('深度采集失败: ' + e.message, 'error')
  } finally {
    deepCrawlLoading.value[item.id] = false
  }
}

async function saveItem(item) {
  try {
    await fetch(`${API_BASE}/data/${item.id}/status?status=saved`, { method: 'PUT', headers: headers() })
    await loadCrawledData()
  } catch (e) {
    alert('保存失败')
  }
}

async function deleteCrawlItem(item) {
  if (!confirm('确定删除这条数据吗？')) return
  try {
    await fetch(`${API_BASE}/data/${item.id}`, { method: 'DELETE', headers: headers() })
    await loadCrawledData()
  } catch (e) {
    alert('删除失败')
  }
}

function getCrawlStatusLabel(status) {
  const map = { pending: '待处理', saved: '已保存', discarded: '已丢弃' }
  return map[status] || status
}

function getCrawlStatusClass(status) {
  const map = { pending: 'bg-amber-100 text-amber-700', saved: 'bg-green-100 text-green-700', discarded: 'bg-gray-100 text-gray-500' }
  return map[status] || 'bg-gray-100 text-gray-500'
}

function formatDate(dateStr) {
  if (!dateStr) return '-'
  const d = new Date(dateStr)
  return `${d.getMonth() + 1}/${d.getDate()} ${d.getHours().toString().padStart(2, '0')}:${d.getMinutes().toString().padStart(2, '0')}`
}

onMounted(() => {
  loadCrawledData()
  loadCrawlSources()
})
</script>
