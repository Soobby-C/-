<template>
  <div>
    <div class="flex items-end justify-between mb-xl">
      <div>
        <h2 class="text-headline-lg text-on-surface">数据源管理</h2>
        <p class="text-body-lg text-on-surface-variant mt-sm">配置爬虫数据源，支持 {keyword} 占位符、自定义CSS/XPath选择器和爬取深度。</p>
      </div>
      <div class="flex items-center gap-sm">
        <button @click="showPresetDialog = true" class="px-lg py-sm rounded-lg flex items-center gap-sm text-title-lg border border-primary text-primary hover:bg-primary/5 transition-all active:scale-95">
          <span class="material-symbols-outlined">bookmark_add</span>
          从预设创建
        </button>
        <button @click="openCreateDialog" class="bg-primary text-on-primary px-lg py-sm rounded-lg flex items-center gap-sm text-title-lg hover:shadow-lg transition-all active:scale-95">
          <span class="material-symbols-outlined">add</span>
          新增数据源
        </button>
      </div>
    </div>

    <!-- 搜索 -->
    <div class="flex items-center gap-md mb-lg">
      <div class="flex-1 flex items-center bg-surface-container-lowest border border-outline-variant rounded-lg px-md py-xs">
        <span class="material-symbols-outlined text-on-surface-variant mr-sm">search</span>
        <input v-model="searchQuery" type="text" placeholder="搜索数据源名称..." class="flex-1 bg-transparent outline-none text-body-md text-on-surface placeholder:text-on-surface-variant" />
      </div>
    </div>

    <!-- 数据源列表 -->
    <div class="bg-surface-container-lowest rounded-xl border border-outline-variant shadow-sm overflow-hidden">
      <table class="w-full">
        <thead>
          <tr class="border-b border-outline-variant bg-surface-container-low">
            <th class="text-left px-md py-sm text-label-md font-bold text-on-surface-variant">名称</th>
            <th class="text-left px-md py-sm text-label-md font-bold text-on-surface-variant">类型</th>
            <th class="text-left px-md py-sm text-label-md font-bold text-on-surface-variant">URL模板</th>
            <th class="text-left px-md py-sm text-label-md font-bold text-on-surface-variant">选择器类型</th>
            <th class="text-left px-md py-sm text-label-md font-bold text-on-surface-variant">深度</th>
            <th class="text-left px-md py-sm text-label-md font-bold text-on-surface-variant">已采集</th>
            <th class="text-left px-md py-sm text-label-md font-bold text-on-surface-variant">状态</th>
            <th class="text-right px-md py-sm text-label-md font-bold text-on-surface-variant">操作</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="source in filteredSources" :key="source.id" class="border-b border-outline-variant/50 hover:bg-surface-container-low transition-colors">
            <td class="px-md py-sm">
              <div class="flex items-center gap-sm">
                <span class="material-symbols-outlined text-[20px] text-primary">{{ getSourceIcon(source.source_type) }}</span>
                <div>
                  <p class="text-body-md font-medium text-on-surface">{{ source.name }}</p>
                  <p class="text-label-md text-on-surface-variant truncate max-w-[200px]">{{ source.description || '无描述' }}</p>
                </div>
              </div>
            </td>
            <td class="px-md py-sm">
              <span class="px-sm py-xs rounded text-label-md" :class="getTypeBadgeClass(source.source_type)">{{ getTypeLabel(source.source_type) }}</span>
            </td>
            <td class="px-md py-sm text-body-md text-on-surface-variant max-w-[250px] truncate font-mono text-sm">{{ source.url_template }}</td>
            <td class="px-md py-sm">
              <span class="px-sm py-xs rounded text-label-md" :class="source.selector_type === 'xpath' ? 'bg-purple-100 text-purple-700' : 'bg-blue-100 text-blue-700'">{{ source.selector_type.toUpperCase() }}</span>
            </td>
            <td class="px-md py-sm text-body-md text-on-surface-variant">{{ source.crawl_depth }}</td>
            <td class="px-md py-sm text-body-md text-on-surface-variant">{{ source.total_crawled || 0 }}</td>
            <td class="px-md py-sm">
              <span class="flex items-center gap-xs">
                <span class="w-2 h-2 rounded-full" :class="source.enabled ? 'bg-green-600' : 'bg-on-surface-variant'"></span>
                <span class="text-label-md" :class="source.enabled ? 'text-green-600' : 'text-on-surface-variant'">{{ source.enabled ? '启用' : '禁用' }}</span>
              </span>
            </td>
            <td class="px-md py-sm text-right">
              <div class="flex items-center justify-end gap-xs">
                <button @click="editSource(source)" class="p-xs rounded hover:bg-surface-container-low transition-colors" title="编辑">
                  <span class="material-symbols-outlined text-[18px] text-on-surface-variant">edit</span>
                </button>
                <button @click="toggleEnabled(source)" class="p-xs rounded hover:bg-surface-container-low transition-colors" :title="source.enabled ? '禁用' : '启用'">
                  <span class="material-symbols-outlined text-[18px]" :class="source.enabled ? 'text-green-600' : 'text-on-surface-variant'">{{ source.enabled ? 'toggle_on' : 'toggle_off' }}</span>
                </button>
                <button @click="confirmDelete(source)" class="p-xs rounded hover:bg-error-container/20 transition-colors" title="删除">
                  <span class="material-symbols-outlined text-[18px] text-error">delete</span>
                </button>
              </div>
            </td>
          </tr>
          <tr v-if="filteredSources.length === 0">
            <td colspan="8" class="px-md py-xl text-center text-body-md text-on-surface-variant">暂无数据源，请点击"新增数据源"或"从预设创建"</td>
          </tr>
        </tbody>
      </table>
    </div>

    <!-- 创建/编辑对话框 -->
    <div v-if="showCreateDialog" class="fixed inset-0 bg-black/50 flex items-center justify-center z-[100]" @click.self="showCreateDialog = false">
      <div class="bg-surface rounded-xl shadow-2xl w-[720px] max-h-[90vh] overflow-y-auto">
        <div class="p-md border-b border-outline-variant flex items-center justify-between">
          <h3 class="text-title-lg text-on-surface">{{ isEditing ? '编辑数据源' : '新增数据源' }}</h3>
          <button @click="showCreateDialog = false" class="p-xs rounded hover:bg-surface-container-low transition-colors">
            <span class="material-symbols-outlined text-on-surface-variant">close</span>
          </button>
        </div>
        <div class="p-md space-y-md">
          <!-- 名称 -->
          <div>
            <label class="block text-label-md font-medium text-on-surface mb-xs">数据源名称 <span class="text-error">*</span></label>
            <input v-model="form.name" type="text" placeholder="例如: 新浪新闻" class="w-full px-md py-sm border border-outline-variant rounded-lg bg-surface-container-lowest text-body-md text-on-surface outline-none focus:border-primary transition-colors" />
          </div>

          <!-- 描述 -->
          <div>
            <label class="block text-label-md font-medium text-on-surface mb-xs">描述</label>
            <input v-model="form.description" type="text" placeholder="数据源描述" class="w-full px-md py-sm border border-outline-variant rounded-lg bg-surface-container-lowest text-body-md text-on-surface outline-none focus:border-primary transition-colors" />
          </div>

          <!-- URL模板 -->
          <div>
            <label class="block text-label-md font-medium text-on-surface mb-xs">URL模板 <span class="text-error">*</span></label>
            <input v-model="form.url_template" type="text" placeholder="https://search.sina.com.cn/?q={keyword}&c=news" class="w-full px-md py-sm border border-outline-variant rounded-lg bg-surface-container-lowest text-body-md text-on-surface outline-none focus:border-primary transition-colors font-mono text-sm" />
            <p class="text-label-md text-on-surface-variant mt-xs">使用 <code class="px-xs bg-surface-container-low rounded text-primary">{keyword}</code> 作为关键字占位符，采集时会自动替换</p>
          </div>

          <!-- 选择器类型 -->
          <div>
            <label class="block text-label-md font-medium text-on-surface mb-xs">选择器类型</label>
            <div class="flex gap-sm">
              <button v-for="st in selectorTypes" :key="st.value" @click="form.selector_type = st.value"
                class="px-md py-sm rounded-lg border-2 text-center transition-all flex-1"
                :class="form.selector_type === st.value ? 'border-primary bg-primary/5' : 'border-outline-variant hover:border-primary/50'">
                <span class="text-body-md font-medium" :class="form.selector_type === st.value ? 'text-primary' : 'text-on-surface-variant'">{{ st.label }}</span>
              </button>
            </div>
          </div>

          <!-- 爬取规则 -->
          <div class="border border-outline-variant rounded-lg p-md space-y-sm bg-surface-container-low/30">
            <p class="text-label-md font-medium text-on-surface mb-xs">爬取规则配置</p>
            <div>
              <label class="block text-label-md text-on-surface-variant mb-xs">列表项选择器 <span class="text-on-surface-variant/60">(每条新闻的容器)</span></label>
              <input v-model="form.item_selector" type="text" :placeholder="itemSelectorPlaceholder" class="w-full px-md py-xs border border-outline-variant rounded-lg bg-surface-container-lowest text-body-md text-on-surface outline-none focus:border-primary transition-colors font-mono text-sm" />
            </div>
            <div class="grid grid-cols-2 gap-sm">
              <div>
                <label class="block text-label-md text-on-surface-variant mb-xs">标题选择器</label>
                <input v-model="form.title_selector" type="text" placeholder="h2 a" class="w-full px-md py-xs border border-outline-variant rounded-lg bg-surface-container-lowest text-body-md text-on-surface outline-none focus:border-primary transition-colors font-mono text-sm" />
              </div>
              <div>
                <label class="block text-label-md text-on-surface-variant mb-xs">链接选择器</label>
                <input v-model="form.link_selector" type="text" placeholder="h2 a" class="w-full px-md py-xs border border-outline-variant rounded-lg bg-surface-container-lowest text-body-md text-on-surface outline-none focus:border-primary transition-colors font-mono text-sm" />
              </div>
              <div>
                <label class="block text-label-md text-on-surface-variant mb-xs">内容选择器</label>
                <input v-model="form.content_selector" type="text" placeholder="p.content" class="w-full px-md py-xs border border-outline-variant rounded-lg bg-surface-container-lowest text-body-md text-on-surface outline-none focus:border-primary transition-colors font-mono text-sm" />
              </div>
              <div>
                <label class="block text-label-md text-on-surface-variant mb-xs">日期选择器</label>
                <input v-model="form.date_selector" type="text" placeholder="span.date" class="w-full px-md py-xs border border-outline-variant rounded-lg bg-surface-container-lowest text-body-md text-on-surface outline-none focus:border-primary transition-colors font-mono text-sm" />
              </div>
            </div>
          </div>

          <!-- 爬取深度 -->
          <div>
            <label class="block text-label-md font-medium text-on-surface mb-xs">爬取深度</label>
            <div class="flex gap-sm">
              <button v-for="d in [1, 2]" :key="d" @click="form.crawl_depth = d"
                class="px-md py-sm rounded-lg border-2 text-center transition-all flex-1"
                :class="form.crawl_depth === d ? 'border-primary bg-primary/5' : 'border-outline-variant hover:border-primary/50'">
                <span class="text-body-md font-medium" :class="form.crawl_depth === d ? 'text-primary' : 'text-on-surface-variant'">深度 {{ d }}</span>
                <p class="text-label-md text-on-surface-variant mt-xs">{{ d === 1 ? '仅爬取列表页' : '爬取列表页+详情页' }}</p>
              </button>
            </div>
          </div>

          <!-- 自定义参数 -->
          <div>
            <label class="block text-label-md font-medium text-on-surface mb-xs">自定义参数 <span class="text-on-surface-variant/60">(JSON格式，可选)</span></label>
            <textarea v-model="form.custom_params" rows="2" placeholder='{"timeout": 30, "wait_for": "div.result"}' class="w-full px-md py-sm border border-outline-variant rounded-lg bg-surface-container-lowest text-body-md text-on-surface outline-none focus:border-primary transition-colors font-mono text-sm resize-none"></textarea>
          </div>

          <!-- 自定义请求头 -->
          <div>
            <label class="block text-label-md font-medium text-on-surface mb-xs">自定义请求头 <span class="text-on-surface-variant/60">(JSON格式，可选)</span></label>
            <textarea v-model="form.custom_headers" rows="2" placeholder='{"User-Agent": "Mozilla/5.0..."}' class="w-full px-md py-sm border border-outline-variant rounded-lg bg-surface-container-lowest text-body-md text-on-surface outline-none focus:border-primary transition-colors font-mono text-sm resize-none"></textarea>
          </div>

          <!-- 启用状态 -->
          <div class="flex items-center gap-sm">
            <button @click="form.enabled = !form.enabled" class="relative w-11 h-6 rounded-full transition-colors" :class="form.enabled ? 'bg-primary' : 'bg-on-surface-variant/30'">
              <span class="absolute top-0.5 left-0.5 w-5 h-5 rounded-full bg-white transition-transform" :class="form.enabled ? 'translate-x-5' : ''"></span>
            </button>
            <span class="text-body-md text-on-surface">{{ form.enabled ? '启用' : '禁用' }}</span>
          </div>
        </div>
        <div class="p-md border-t border-outline-variant flex items-center justify-end gap-sm">
          <button @click="showCreateDialog = false" class="px-lg py-sm rounded-lg text-title-md text-on-surface-variant hover:bg-surface-container-low transition-colors">取消</button>
          <button @click="saveSource" :disabled="saving" class="px-lg py-sm rounded-lg bg-primary text-on-primary text-title-md hover:shadow-lg transition-all active:scale-95 disabled:opacity-50">{{ saving ? '保存中...' : (isEditing ? '保存修改' : '创建数据源') }}</button>
        </div>
      </div>
    </div>

    <!-- 预设模板对话框 -->
    <div v-if="showPresetDialog" class="fixed inset-0 bg-black/50 flex items-center justify-center z-[100]" @click.self="showPresetDialog = false">
      <div class="bg-surface rounded-xl shadow-2xl w-[500px]">
        <div class="p-md border-b border-outline-variant flex items-center justify-between">
          <h3 class="text-title-lg text-on-surface">从预设创建数据源</h3>
          <button @click="showPresetDialog = false" class="p-xs rounded hover:bg-surface-container-low transition-colors">
            <span class="material-symbols-outlined text-on-surface-variant">close</span>
          </button>
        </div>
        <div class="p-md space-y-sm">
          <div v-for="(preset, key) in presets" :key="key" @click="createFromPreset(key)"
            class="p-md rounded-lg border-2 border-outline-variant hover:border-primary cursor-pointer transition-all flex items-center gap-md">
            <div class="w-10 h-10 rounded-lg bg-primary/10 flex items-center justify-center">
              <span class="material-symbols-outlined text-primary">{{ getSourceIcon(key) }}</span>
            </div>
            <div class="flex-1">
              <p class="text-body-md font-medium text-on-surface">{{ preset.name }}</p>
              <p class="text-label-md text-on-surface-variant">{{ preset.description }}</p>
            </div>
            <span class="material-symbols-outlined text-primary">add_circle</span>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'

const API_BASE = 'http://localhost:8001/api/admin/crawl'
const token = () => sessionStorage.getItem('admin_token')
const headers = () => ({ 'Authorization': `Bearer ${token()}`, 'Content-Type': 'application/json' })

const selectorTypes = [
  { value: 'css', label: 'CSS 选择器' },
  { value: 'xpath', label: 'XPath' },
]

const searchQuery = ref('')
const sources = ref([])
const loading = ref(false)
const saving = ref(false)
const showCreateDialog = ref(false)
const showPresetDialog = ref(false)
const isEditing = ref(false)
const editingId = ref(null)
const presets = ref({})

const form = ref(getDefaultForm())

function getDefaultForm() {
  return {
    name: '', description: '', url_template: '',
    selector_type: 'css',
    item_selector: '', title_selector: '', link_selector: '', content_selector: '', date_selector: '',
    crawl_depth: 1, custom_params: '', custom_headers: '',
    enabled: true, source_type: 'custom',
  }
}

const filteredSources = computed(() => {
  if (!searchQuery.value) return sources.value
  const kw = searchQuery.value.toLowerCase()
  return sources.value.filter(s => s.name.toLowerCase().includes(kw) || (s.description || '').toLowerCase().includes(kw))
})

const itemSelectorPlaceholder = computed(() => {
  return form.value.selector_type === 'css' ? 'div.box-result' : "//div[@class='box-result']"
})

async function loadSources() {
  loading.value = true
  try {
    const res = await fetch(`${API_BASE}/sources`, { headers: headers() })
    const data = await res.json()
    if (data.code === 200) {
      sources.value = data.data.items || []
    }
  } catch (e) {
    console.error('加载数据源失败', e)
  } finally {
    loading.value = false
  }
}

async function loadPresets() {
  try {
    const res = await fetch(`${API_BASE}/sources/presets/list`, { headers: headers() })
    const data = await res.json()
    if (data.code === 200) {
      presets.value = data.data.items || {}
    }
  } catch (e) {
    console.error('加载预设失败', e)
  }
}

function openCreateDialog() {
  isEditing.value = false
  editingId.value = null
  form.value = getDefaultForm()
  showCreateDialog.value = true
}

function editSource(source) {
  isEditing.value = true
  editingId.value = source.id
  form.value = {
    name: source.name, description: source.description || '',
    url_template: source.url_template,
    selector_type: source.selector_type || 'css',
    item_selector: source.item_selector || '',
    title_selector: source.title_selector || '',
    link_selector: source.link_selector || '',
    content_selector: source.content_selector || '',
    date_selector: source.date_selector || '',
    crawl_depth: source.crawl_depth || 1,
    custom_params: source.custom_params || '',
    custom_headers: source.custom_headers || '',
    enabled: source.enabled !== undefined ? source.enabled : true,
    source_type: source.source_type || 'custom',
  }
  showCreateDialog.value = true
}

async function saveSource() {
  if (!form.value.name || !form.value.url_template) {
    alert('请填写必填项：数据源名称、URL模板')
    return
  }
  saving.value = true
  try {
    const body = { ...form.value }
    let res
    if (isEditing.value) {
      res = await fetch(`${API_BASE}/sources/${editingId.value}`, { method: 'PUT', headers: headers(), body: JSON.stringify(body) })
    } else {
      res = await fetch(`${API_BASE}/sources`, { method: 'POST', headers: headers(), body: JSON.stringify(body) })
    }
    const data = await res.json()
    if (data.code === 200) {
      showCreateDialog.value = false
      await loadSources()
    } else {
      alert(data.message || '保存失败')
    }
  } catch (e) {
    alert('保存失败: ' + e.message)
  } finally {
    saving.value = false
  }
}

async function toggleEnabled(source) {
  try {
    await fetch(`${API_BASE}/sources/${source.id}`, {
      method: 'PUT', headers: headers(),
      body: JSON.stringify({ enabled: !source.enabled })
    })
    await loadSources()
  } catch (e) {
    alert('操作失败')
  }
}

async function confirmDelete(source) {
  if (!confirm(`确定删除数据源"${source.name}"吗？`)) return
  try {
    await fetch(`${API_BASE}/sources/${source.id}`, { method: 'DELETE', headers: headers() })
    await loadSources()
  } catch (e) {
    alert('删除失败')
  }
}

async function createFromPreset(key) {
  try {
    const res = await fetch(`${API_BASE}/sources/preset/${key}`, { method: 'POST', headers: headers() })
    const data = await res.json()
    if (data.code === 200) {
      showPresetDialog.value = false
      await loadSources()
    } else {
      alert(data.message || '创建失败')
    }
  } catch (e) {
    alert('创建失败: ' + e.message)
  }
}

function getSourceIcon(type) {
  const map = { sina: 'newspaper', baidu: 'search', custom: 'language' }
  return map[type] || 'language'
}

function getTypeLabel(type) {
  const map = { sina: '新浪', baidu: '百度', custom: '自定义' }
  return map[type] || '自定义'
}

function getTypeBadgeClass(type) {
  const map = { sina: 'bg-red-100 text-red-700', baidu: 'bg-blue-100 text-blue-700', custom: 'bg-gray-100 text-gray-700' }
  return map[type] || 'bg-gray-100 text-gray-700'
}

onMounted(() => {
  loadSources()
  loadPresets()
})
</script>
