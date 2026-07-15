<template>
  <div>
    <div class="flex items-end justify-between mb-xl">
      <div>
        <h2 class="text-headline-lg text-on-surface">数字员工管理</h2>
        <p class="text-body-lg text-on-surface-variant mt-sm">配置数字员工的模型、技能和系统提示词，打造专属AI助手。模型来源于模型管理中已启用的模型。</p>
      </div>
      <button @click="openCreateDialog" class="bg-primary text-on-primary px-lg py-sm rounded-lg flex items-center gap-sm text-title-lg hover:shadow-lg transition-all active:scale-95">
        <span class="material-symbols-outlined">add</span>
        创建数字员工
      </button>
    </div>

    <!-- 关联提示 -->
    <div class="mb-lg grid grid-cols-1 md:grid-cols-2 gap-gutter">
      <div class="p-md bg-primary/5 border border-primary/20 rounded-xl flex items-center gap-sm">
        <span class="material-symbols-outlined text-primary">psychology</span>
        <div>
          <p class="text-body-md text-on-surface">可用模型：<b class="text-primary">{{ activeModels.length }}</b> 个（来自模型管理）</p>
          <p v-if="activeModels.length === 0" class="text-label-md text-on-surface-variant">请先在模型管理中添加并启用模型</p>
        </div>
      </div>
      <div class="p-md bg-purple-50 border border-purple-200 rounded-xl flex items-center gap-sm">
        <span class="material-symbols-outlined text-purple-700">extension</span>
        <div>
          <p class="text-body-md text-on-surface">可用技能：<b class="text-purple-700">{{ availableSkills.length }}</b> 个（来自技能管理）</p>
          <p v-if="availableSkills.length === 0" class="text-label-md text-on-surface-variant">请先在技能管理中创建技能</p>
        </div>
      </div>
    </div>

    <!-- 数字员工卡片列表 -->
    <div class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-gutter mb-lg">
      <div v-for="agent in agents" :key="agent.id" class="bg-surface-container-lowest rounded-xl border border-outline-variant shadow-sm p-md hover:shadow-md transition-shadow">
        <div class="flex items-center justify-between mb-md">
          <div class="flex items-center gap-sm">
            <div class="w-10 h-10 rounded-lg flex items-center justify-center" :class="agent.bgClass">
              <span class="material-symbols-outlined" :class="agent.iconClass">{{ agent.icon }}</span>
            </div>
            <div>
              <h3 class="text-title-lg text-on-surface">{{ agent.name }}</h3>
              <div class="flex items-center gap-xs">
                <span class="material-symbols-outlined text-[14px]" :class="getModelProviderTextClass(agent.model_provider)">{{ getModelProviderIcon(agent.model_provider) }}</span>
                <p class="text-label-md text-on-surface-variant">{{ agent.model_name }}</p>
              </div>
            </div>
          </div>
          <div class="flex items-center gap-xs">
            <span class="w-2 h-2 rounded-full" :class="agent.active ? 'bg-green-600' : 'bg-on-surface-variant'"></span>
            <span class="text-label-md" :class="agent.active ? 'text-green-600' : 'text-on-surface-variant'">{{ agent.active ? '在线' : '离线' }}</span>
          </div>
        </div>
        <p class="text-body-md text-on-surface-variant mb-md line-clamp-2">{{ agent.systemPrompt }}</p>
        <div class="flex flex-wrap gap-xs mb-md">
          <span v-for="skill in agent.skills" :key="skill" class="px-sm py-xs bg-surface-container-low rounded-full text-label-md text-on-surface-variant">{{ skill }}</span>
          <span v-if="!agent.skills?.length" class="text-label-md text-on-surface-variant">未配置技能</span>
        </div>
        <div class="p-sm bg-surface-container-low rounded-lg mb-md">
          <p class="text-label-md text-on-surface-variant">调用次数</p>
          <p class="text-body-lg font-bold text-on-surface">{{ agent.calls }}</p>
        </div>
        <div class="flex items-center gap-sm pt-sm border-t border-outline-variant">
          <button @click="editAgent(agent)" class="flex-1 px-sm py-xs border border-outline-variant rounded-lg text-label-md text-on-surface-variant hover:bg-surface-container-low transition-colors">配置</button>
          <button @click="deleteAgent(agent)" class="flex-1 px-sm py-xs border border-error/30 rounded-lg text-label-md text-error hover:bg-error-container/10 transition-colors">删除</button>
        </div>
      </div>
    </div>

    <div v-if="!agents.length" class="text-center py-xl text-on-surface-variant">
      <span class="material-symbols-outlined text-[48px] text-outline-variant mb-md block">smart_toy</span>
      <p>暂无数字员工，点击右上角创建</p>
    </div>

    <!-- 创建/编辑数字员工对话框 -->
    <div v-if="showDialog" class="fixed inset-0 bg-black/50 flex items-center justify-center z-[100]" @click.self="showDialog = false">
      <div class="bg-surface rounded-xl shadow-2xl w-[720px] max-h-[90vh] overflow-y-auto">
        <div class="p-md border-b border-outline-variant flex items-center justify-between">
          <h3 class="text-title-lg text-on-surface">{{ isEditing ? '编辑数字员工' : '创建数字员工' }}</h3>
          <button @click="showDialog = false" class="p-xs rounded hover:bg-surface-container-low transition-colors">
            <span class="material-symbols-outlined text-on-surface-variant">close</span>
          </button>
        </div>
        <div class="p-md space-y-lg">
          <!-- 基本信息 -->
          <div class="space-y-md">
            <h4 class="text-title-md text-on-surface font-bold flex items-center gap-sm">
              <span class="material-symbols-outlined text-primary text-[20px]">badge</span>
              基本信息
            </h4>
            <div>
              <label class="block text-label-md font-medium text-on-surface mb-xs">员工名称 <span class="text-error">*</span></label>
              <input v-model="form.name" type="text" placeholder="例如: 数据查询助手" class="w-full px-md py-sm border border-outline-variant rounded-lg bg-surface-container-lowest text-body-md text-on-surface outline-none focus:border-primary transition-colors" />
            </div>
            <div>
              <label class="block text-label-md font-medium text-on-surface mb-xs">图标</label>
              <div class="flex items-center gap-sm">
                <button v-for="icon in iconOptions" :key="icon.value" @click="form.icon = icon.value"
                  class="w-10 h-10 rounded-lg flex items-center justify-center border-2 transition-all"
                  :class="form.icon === icon.value ? 'border-primary bg-primary/5' : 'border-outline-variant hover:border-primary/50'">
                  <span class="material-symbols-outlined" :class="form.icon === icon.value ? 'text-primary' : 'text-on-surface-variant'">{{ icon.value }}</span>
                </button>
              </div>
            </div>
          </div>

          <!-- 模型选择 -->
          <div class="space-y-md">
            <h4 class="text-title-md text-on-surface font-bold flex items-center gap-sm">
              <span class="material-symbols-outlined text-primary text-[20px]">psychology</span>
              模型选择
              <span class="text-label-md text-on-surface-variant font-normal">（来自模型管理中已启用的模型）</span>
            </h4>
            <div v-if="activeModels.length === 0" class="p-md bg-amber-50 border border-amber-200 rounded-lg text-body-md text-amber-700">
              暂无可用模型，请先在 <b>模型管理</b> 中添加并启用模型。
            </div>
            <div v-else class="grid grid-cols-1 gap-sm max-h-[240px] overflow-y-auto">
              <div v-for="model in activeModels" :key="model.id"
                @click="selectModel(model)"
                class="flex items-center gap-md p-sm rounded-lg border-2 cursor-pointer transition-all"
                :class="form.model_id === model.id ? 'border-primary bg-primary/5' : 'border-outline-variant hover:border-primary/50'">
                <div class="w-9 h-9 rounded-lg flex items-center justify-center" :class="getModelProviderBgClass(model.provider)">
                  <span class="material-symbols-outlined text-[20px]" :class="getModelProviderTextClass(model.provider)">{{ getModelProviderIcon(model.provider) }}</span>
                </div>
                <div class="flex-1 min-w-0">
                  <div class="flex items-center gap-xs">
                    <p class="text-body-md font-medium text-on-surface">{{ model.name }}</p>
                    <span v-if="model.is_default" class="px-xs py-[1px] bg-primary/10 text-primary rounded text-[10px]">默认</span>
                  </div>
                  <p class="text-label-md text-on-surface-variant">{{ model.model_id }} · {{ model.max_tokens }} tokens · T={{ model.temperature }}</p>
                </div>
                <span class="px-sm py-xs rounded-full text-label-md" :class="getModelProviderBadgeClass(model.provider)">{{ getModelProviderLabel(model.provider) }}</span>
                <div v-if="form.model_id === model.id" class="w-5 h-5 rounded-full bg-primary flex items-center justify-center">
                  <span class="material-symbols-outlined text-white text-[14px]">check</span>
                </div>
              </div>
            </div>
          </div>

          <!-- 技能选择 -->
          <div class="space-y-md">
            <h4 class="text-title-md text-on-surface font-bold flex items-center gap-sm">
              <span class="material-symbols-outlined text-primary text-[20px]">extension</span>
              技能选择
              <span class="text-label-md text-on-surface-variant font-normal">（来自技能管理）</span>
            </h4>
            <div v-if="availableSkills.length === 0" class="p-md bg-purple-50 border border-purple-200 rounded-lg text-body-md text-purple-700">
              暂无可用技能，请先在 <b>技能管理</b> 中创建技能。
            </div>
            <div v-else class="grid grid-cols-1 gap-xs max-h-[240px] overflow-y-auto">
              <div v-for="skill in availableSkills" :key="skill.id"
                @click="toggleSkill(skill.name)"
                class="flex items-center gap-md p-sm rounded-lg border-2 cursor-pointer transition-all"
                :class="form.skills.includes(skill.name) ? 'border-primary bg-primary/5' : 'border-outline-variant hover:border-primary/50'">
                <span class="material-symbols-outlined text-[20px]" :class="getSkillTypeIconClass(skill.type)">{{ getSkillTypeIcon(skill.type) }}</span>
                <div class="flex-1 min-w-0">
                  <p class="text-body-md font-medium text-on-surface">{{ skill.name }}</p>
                  <p class="text-label-md text-on-surface-variant truncate">{{ skill.description }}</p>
                </div>
                <span class="px-sm py-xs rounded text-label-md" :class="getSkillTypeBadgeClass(skill.type)">{{ getSkillTypeLabel(skill.type) }}</span>
                <div v-if="form.skills.includes(skill.name)" class="w-5 h-5 rounded-full bg-primary flex items-center justify-center">
                  <span class="material-symbols-outlined text-white text-[14px]">check</span>
                </div>
              </div>
            </div>
          </div>

          <!-- 系统提示词 -->
          <div class="space-y-md">
            <div class="flex items-center justify-between">
              <h4 class="text-title-md text-on-surface font-bold flex items-center gap-sm">
                <span class="material-symbols-outlined text-primary text-[20px]">chat</span>
                系统提示词
              </h4>
              <button @click="generateSystemPrompt" :disabled="!form.model_id || form.skills.length === 0 || promptGenerating"
                class="px-md py-xs rounded-lg text-label-md font-medium border border-primary text-primary hover:bg-primary/5 transition-colors disabled:opacity-50 disabled:cursor-not-allowed flex items-center gap-xs">
                <span v-if="promptGenerating" class="material-symbols-outlined animate-spin text-[16px]">progress_activity</span>
                <span v-else class="material-symbols-outlined text-[16px]">auto_awesome</span>
                AI 生成提示词
              </button>
            </div>
            <textarea v-model="form.systemPrompt" rows="6" placeholder="请输入系统提示词，或点击 AI 生成按钮根据选择的模型和技能自动生成..." class="w-full px-md py-sm border border-outline-variant rounded-lg bg-surface-container-lowest text-body-md text-on-surface outline-none focus:border-primary transition-colors resize-none"></textarea>
            <p class="text-label-md text-on-surface-variant">提示词将指导数字员工的行为和回复风格，选择模型和技能后可使用 AI 自动生成</p>
          </div>
        </div>
        <div class="p-md border-t border-outline-variant flex items-center justify-end gap-sm">
          <button @click="showDialog = false" class="px-lg py-sm rounded-lg text-title-md text-on-surface-variant hover:bg-surface-container-low transition-colors">取消</button>
          <button @click="saveAgent" class="px-lg py-sm rounded-lg bg-primary text-on-primary text-title-md hover:shadow-lg transition-all active:scale-95">{{ isEditing ? '保存修改' : '创建' }}</button>
        </div>
      </div>
    </div>

    <!-- 删除确认 -->
    <div v-if="showDeleteDialog" class="fixed inset-0 bg-black/50 flex items-center justify-center z-[100]" @click.self="showDeleteDialog = false">
      <div class="bg-surface rounded-xl shadow-2xl w-[420px]">
        <div class="p-md border-b border-outline-variant">
          <h3 class="text-title-lg text-on-surface">确认删除</h3>
        </div>
        <div class="p-md">
          <p class="text-body-md text-on-surface-variant">确定要删除数字员工 <b class="text-on-surface">{{ deletingAgent?.name }}</b> 吗？此操作不可撤销。</p>
        </div>
        <div class="p-md border-t border-outline-variant flex items-center justify-end gap-sm">
          <button @click="showDeleteDialog = false" class="px-lg py-sm rounded-lg text-title-md text-on-surface-variant hover:bg-surface-container-low transition-colors">取消</button>
          <button @click="confirmDeleteAgent" class="px-lg py-sm rounded-lg bg-error text-white text-title-md hover:shadow-lg transition-all active:scale-95">删除</button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'

const MODEL_API = 'http://localhost:8001/api/admin/models'
const SKILL_API = 'http://localhost:8001/api/admin/skills'
const EMPLOYEE_API = 'http://localhost:8001/api/admin/employees'
const token = () => sessionStorage.getItem('admin_token')
const headers = () => ({ 'Authorization': `Bearer ${token()}`, 'Content-Type': 'application/json' })

const iconOptions = [
  { value: 'search' }, { value: 'cleaning_services' }, { value: 'shield' },
  { value: 'smart_toy' }, { value: 'support_agent' }, { value: 'psychology' }
]

// 从模型管理API获取已启用的模型
const activeModels = ref([])

// 从技能管理API获取可用技能
const availableSkills = ref([])

// 数字员工列表（从后端加载）
const agents = ref([])
const loading = ref(false)

const showDialog = ref(false)
const isEditing = ref(false)
const editingId = ref(null)
const form = ref(getDefaultForm())
const saving = ref(false)
const promptGenerating = ref(false)

const showDeleteDialog = ref(false)
const deletingAgent = ref(null)

function getDefaultForm() {
  return { name: '', model_id: null, model_name: '', model_provider: '', icon: 'smart_toy', skills: [], systemPrompt: '' }
}

// 加载已启用的模型
async function loadActiveModels() {
  try {
    const res = await fetch(`${MODEL_API}?active_only=true`, { headers: headers() })
    const data = await res.json()
    if (data.code === 200) activeModels.value = data.data.items || data.data
  } catch (e) {
    console.error('加载模型失败', e)
  }
}

// 加载技能列表
async function loadAvailableSkills() {
  try {
    const res = await fetch(SKILL_API, { headers: headers() })
    const data = await res.json()
    if (data.code === 200) {
      availableSkills.value = (data.data.items || []).filter(s => s.enabled)
    }
  } catch (e) {
    console.error('加载技能列表失败', e)
  }
}

// 加载数字员工列表
async function loadEmployees() {
  loading.value = true
  try {
    const res = await fetch(EMPLOYEE_API, { headers: headers() })
    const data = await res.json()
    if (data.code === 200) {
      agents.value = (data.data.items || []).map(e => ({
        ...e,
        bgClass: getAgentBgClass(e.icon),
        iconClass: getAgentIconClass(e.icon),
      }))
    }
  } catch (e) {
    console.error('加载数字员工失败', e)
  } finally {
    loading.value = false
  }
}

function getAgentBgClass(icon) {
  const map = {
    'search': 'bg-primary/10', 'cleaning_services': 'bg-green-100',
    'shield': 'bg-amber-100', 'smart_toy': 'bg-purple-100',
    'support_agent': 'bg-blue-100', 'psychology': 'bg-rose-100'
  }
  return map[icon] || 'bg-primary/10'
}

function getAgentIconClass(icon) {
  const map = {
    'search': 'text-primary', 'cleaning_services': 'text-green-700',
    'shield': 'text-amber-700', 'smart_toy': 'text-purple-700',
    'support_agent': 'text-blue-700', 'psychology': 'text-rose-700'
  }
  return map[icon] || 'text-primary'
}

function selectModel(model) {
  form.value.model_id = model.id
  form.value.model_name = model.name
  form.value.model_provider = model.provider
}

function openCreateDialog() {
  isEditing.value = false
  editingId.value = null
  form.value = getDefaultForm()
  const defaultModel = activeModels.value.find(m => m.is_default)
  if (defaultModel) selectModel(defaultModel)
  showDialog.value = true
}

function editAgent(agent) {
  isEditing.value = true
  editingId.value = agent.id
  form.value = {
    name: agent.name,
    model_id: agent.model_id,
    model_name: agent.model_name,
    model_provider: agent.model_provider,
    icon: agent.icon,
    skills: [...(agent.skills || [])],
    systemPrompt: agent.systemPrompt
  }
  showDialog.value = true
}

function toggleSkill(skillName) {
  const idx = form.value.skills.indexOf(skillName)
  if (idx === -1) {
    form.value.skills.push(skillName)
  } else {
    form.value.skills.splice(idx, 1)
  }
}

async function generateSystemPrompt() {
  if (!form.value.model_id || form.value.skills.length === 0) return
  promptGenerating.value = true
  try {
    const res = await fetch(`${MODEL_API}/ai/generate-system-prompt`, {
      method: 'POST',
      headers: headers(),
      body: JSON.stringify({
        employee_name: form.value.name,
        model_id: form.value.model_id,
        skills: form.value.skills,
        skill_details: form.value.skills.map(s => {
          const skill = availableSkills.value.find(sk => sk.name === s)
          return skill ? { name: skill.name, type: skill.type, description: skill.description } : { name: s }
        })
      })
    })
    const data = await res.json()
    if (data.code === 200 && data.data?.system_prompt) {
      form.value.systemPrompt = data.data.system_prompt
    } else {
      // 降级：本地生成
      fallbackGeneratePrompt()
    }
  } catch (e) {
    fallbackGeneratePrompt()
  } finally {
    promptGenerating.value = false
  }
}

function fallbackGeneratePrompt() {
  const modelName = form.value.model_name || 'AI'
  const skillDescs = form.value.skills.map(s => {
    const skill = availableSkills.value.find(sk => sk.name === s)
    return skill ? `${skill.name}(${getSkillTypeLabel(skill.type)}): ${skill.description}` : s
  }).join('、')
  form.value.systemPrompt = `你是一个专业的AI助手，名称为"${form.value.name}"，使用${modelName}模型。\n\n你具备以下技能：${skillDescs}。\n\n请根据用户的需求，合理使用上述技能来帮助用户解决问题。回复时请保持专业、准确、友好的态度。如果用户的需求涉及你具备的技能，请主动调用对应技能来完成。`
}

async function saveAgent() {
  if (!form.value.name || !form.value.model_id) {
    alert('请填写员工名称并选择模型')
    return
  }
  saving.value = true
  try {
    const body = {
      name: form.value.name,
      model_id: form.value.model_id,
      model_name: form.value.model_name,
      model_provider: form.value.model_provider,
      icon: form.value.icon,
      system_prompt: form.value.systemPrompt,
      skills: form.value.skills.join(','),
      active: false,
    }
    let res
    if (isEditing.value) {
      res = await fetch(`${EMPLOYEE_API}/${editingId.value}`, { method: 'PUT', headers: headers(), body: JSON.stringify(body) })
    } else {
      res = await fetch(EMPLOYEE_API, { method: 'POST', headers: headers(), body: JSON.stringify(body) })
    }
    const data = await res.json()
    if (data.code === 200) {
      showDialog.value = false
      await loadEmployees()
    } else {
      alert('保存失败：' + (data.message || data.detail || '未知错误'))
    }
  } catch (e) {
    alert('保存失败，网络错误：' + e.message)
  } finally {
    saving.value = false
  }
}

function deleteAgent(agent) {
  deletingAgent.value = agent
  showDeleteDialog.value = true
}

async function confirmDeleteAgent() {
  if (deletingAgent.value) {
    try {
      const res = await fetch(`${EMPLOYEE_API}/${deletingAgent.value.id}`, { method: 'DELETE', headers: headers() })
      const data = await res.json()
      if (data.code === 200) {
        await loadEmployees()
      } else {
        alert('删除失败：' + (data.message || '未知错误'))
      }
    } catch (e) {
      alert('删除失败，网络错误：' + e.message)
    }
  }
  showDeleteDialog.value = false
  deletingAgent.value = null
}

// 技能类型工具函数
function getSkillTypeIcon(type) {
  const map = { function_call: 'code', mcp: 'api', skill: 'description' }
  return map[type] || 'extension'
}
function getSkillTypeIconClass(type) {
  const map = { function_call: 'text-primary', mcp: 'text-purple-700', skill: 'text-amber-700' }
  return map[type] || ''
}
function getSkillTypeBadgeClass(type) {
  const map = { function_call: 'bg-blue-100 text-blue-700', mcp: 'bg-purple-100 text-purple-700', skill: 'bg-amber-100 text-amber-700' }
  return map[type] || 'bg-surface-container-low text-on-surface-variant'
}
function getSkillTypeLabel(type) {
  const map = { function_call: 'Function Call', mcp: 'MCP', skill: 'Skill' }
  return map[type] || type
}

// 模型提供商工具函数
function getModelProviderIcon(provider) {
  return { openai: 'smart_toy', azure: 'cloud', deepseek: 'neurology', anthropic: 'psychology', qwen: 'language', zhipu: 'hub', moonshot: 'dark_mode', ollama: 'dns', custom: 'settings' }[provider] || 'smart_toy'
}
function getModelProviderLabel(provider) {
  return { openai: 'OpenAI', azure: 'Azure', deepseek: 'DeepSeek', anthropic: 'Anthropic', qwen: '通义千问', zhipu: '智谱AI', moonshot: 'Moonshot', ollama: 'Ollama', custom: '自定义' }[provider] || provider
}
function getModelProviderBgClass(provider) {
  return { openai: 'bg-green-100', azure: 'bg-blue-100', deepseek: 'bg-purple-100', anthropic: 'bg-orange-100', qwen: 'bg-cyan-100', zhipu: 'bg-indigo-100', moonshot: 'bg-slate-100', ollama: 'bg-gray-100', custom: 'bg-gray-100' }[provider] || 'bg-gray-100'
}
function getModelProviderTextClass(provider) {
  return { openai: 'text-green-700', azure: 'text-blue-700', deepseek: 'text-purple-700', anthropic: 'text-orange-700', qwen: 'text-cyan-700', zhipu: 'text-indigo-700', moonshot: 'text-slate-700', ollama: 'text-gray-700', custom: 'text-gray-700' }[provider] || 'text-gray-700'
}
function getModelProviderBadgeClass(provider) {
  return { openai: 'bg-green-100 text-green-700', azure: 'bg-blue-100 text-blue-700', deepseek: 'bg-purple-100 text-purple-700', anthropic: 'bg-orange-100 text-orange-700', qwen: 'bg-cyan-100 text-cyan-700', zhipu: 'bg-indigo-100 text-indigo-700', moonshot: 'bg-slate-100 text-slate-700', ollama: 'bg-gray-100 text-gray-700', custom: 'bg-gray-100 text-gray-700' }[provider] || 'bg-gray-100 text-gray-700'
}

onMounted(() => {
  loadActiveModels()
  loadAvailableSkills()
  loadEmployees()
})
</script>
