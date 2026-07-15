<template>
  <div>
    <div class="flex items-end justify-between mb-xl">
      <div>
        <h2 class="text-headline-lg text-on-surface">数字员工管理</h2>
        <p class="text-body-lg text-on-surface-variant mt-sm">模型配置、技能管理(Function Call/MCP)与Agent配置。</p>
      </div>
      <button class="bg-primary text-on-primary px-lg py-sm rounded-lg flex items-center gap-sm text-title-lg hover:shadow-lg transition-all active:scale-95">
        <span class="material-symbols-outlined">add</span>
        创建数字员工
      </button>
    </div>

    <!-- Agent Cards -->
    <div class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-gutter mb-lg">
      <div v-for="agent in agents" :key="agent.id" class="bg-surface-container-lowest rounded-xl border border-outline-variant shadow-sm p-md hover:shadow-md transition-shadow">
        <div class="flex items-center justify-between mb-md">
          <div class="flex items-center gap-sm">
            <div class="w-10 h-10 rounded-lg flex items-center justify-center" :class="agent.bgClass">
              <span class="material-symbols-outlined" :class="agent.iconClass">{{ agent.icon }}</span>
            </div>
            <div>
              <h3 class="text-title-lg text-on-surface">{{ agent.name }}</h3>
              <p class="text-label-md text-on-surface-variant">{{ agent.model }}</p>
            </div>
          </div>
          <div class="flex items-center gap-xs">
            <span class="w-2 h-2 rounded-full" :class="agent.active ? 'bg-green-600' : 'bg-on-surface-variant'"></span>
            <span class="text-label-md" :class="agent.active ? 'text-green-600' : 'text-on-surface-variant'">{{ agent.active ? '在线' : '离线' }}</span>
          </div>
        </div>
        <p class="text-body-md text-on-surface-variant mb-md">{{ agent.desc }}</p>
        <div class="flex flex-wrap gap-xs mb-md">
          <span v-for="skill in agent.skills" :key="skill" class="px-sm py-xs bg-surface-container-low rounded-full text-label-md text-on-surface-variant">{{ skill }}</span>
        </div>
        <div class="grid grid-cols-2 gap-sm mb-md">
          <div class="p-sm bg-surface-container-low rounded-lg">
            <p class="text-label-md text-on-surface-variant">调用次数</p>
            <p class="text-body-lg font-bold text-on-surface">{{ agent.calls }}</p>
          </div>
          <div class="p-sm bg-surface-container-low rounded-lg">
            <p class="text-label-md text-on-surface-variant">成功率</p>
            <p class="text-body-lg font-bold text-on-surface">{{ agent.successRate }}</p>
          </div>
        </div>
        <div class="flex items-center gap-sm pt-sm border-t border-outline-variant">
          <button class="flex-1 px-sm py-xs border border-outline-variant rounded-lg text-label-md text-on-surface-variant hover:bg-surface-container-low transition-colors">配置</button>
          <button class="flex-1 px-sm py-xs bg-primary text-on-primary rounded-lg text-label-md hover:opacity-90 transition-opacity">对话</button>
        </div>
      </div>
    </div>

    <!-- Skill & Function Call Management -->
    <div class="grid grid-cols-1 lg:grid-cols-2 gap-gutter">
      <!-- Model Config -->
      <div class="bg-surface-container-lowest rounded-xl border border-outline-variant shadow-sm">
        <div class="p-md border-b border-outline-variant">
          <h3 class="text-title-lg text-on-surface">模型配置</h3>
        </div>
        <div class="p-md space-y-md">
          <div v-for="model in models" :key="model.name" class="flex items-center justify-between p-sm rounded-lg border border-outline-variant/50">
            <div class="flex items-center gap-sm">
              <span class="material-symbols-outlined text-primary text-[20px]">psychology</span>
              <div>
                <p class="text-body-md font-medium text-on-surface">{{ model.name }}</p>
                <p class="text-label-md text-on-surface-variant">{{ model.provider }}</p>
              </div>
            </div>
            <div class="flex items-center gap-sm">
              <span class="text-label-md text-on-surface-variant">{{ model.tokens }}</span>
              <div class="w-8 h-4 rounded-full relative cursor-pointer" :class="model.enabled ? 'bg-primary' : 'bg-outline-variant'">
                <div class="absolute top-0.5 w-3 h-3 rounded-full bg-white transition-transform" :class="model.enabled ? 'translate-x-4' : 'translate-x-0.5'"></div>
              </div>
            </div>
          </div>
        </div>
      </div>

      <!-- Function Calls -->
      <div class="bg-surface-container-lowest rounded-xl border border-outline-variant shadow-sm">
        <div class="p-md border-b border-outline-variant flex items-center justify-between">
          <h3 class="text-title-lg text-on-surface">技能管理 (Function Call / MCP)</h3>
          <button class="text-label-md text-primary hover:underline">添加技能</button>
        </div>
        <div class="divide-y divide-outline-variant">
          <div v-for="skill in functionCalls" :key="skill.name" class="p-md hover:bg-surface-container-low transition-colors">
            <div class="flex items-center justify-between mb-xs">
              <div class="flex items-center gap-sm">
                <span class="material-symbols-outlined text-[20px]" :class="skill.iconClass">{{ skill.icon }}</span>
                <span class="text-body-md font-medium text-on-surface">{{ skill.name }}</span>
              </div>
              <span class="px-sm py-xs rounded text-label-md" :class="skill.typeClass">{{ skill.type }}</span>
            </div>
            <p class="text-label-md text-on-surface-variant mb-xs">{{ skill.desc }}</p>
            <div class="flex items-center gap-md">
              <span class="text-label-md text-on-surface-variant">调用: {{ skill.invocations }}次</span>
              <span class="text-label-md text-on-surface-variant">延迟: {{ skill.latency }}</span>
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue'

const agents = ref([
  { id: 1, name: '数据查询助手', model: 'GPT-4o', icon: 'search', bgClass: 'bg-primary/10', iconClass: 'text-primary', active: true, desc: '自然语言转SQL查询，支持跨库联查', skills: ['SQL生成', '数据可视化', '跨库查询'], calls: '12,840', successRate: '98.2%' },
  { id: 2, name: '清洗运维员', model: 'Claude-3.5', icon: 'cleaning_services', bgClass: 'bg-green-100', iconClass: 'text-green-700', active: true, desc: '自动执行数据清洗规则与异常检测', skills: ['格式修正', '缺失填充', '异常检测'], calls: '8,560', successRate: '96.8%' },
  { id: 3, name: '内容审核员', model: 'GPT-4o', icon: 'shield', bgClass: 'bg-amber-100', iconClass: 'text-amber-700', active: false, desc: '实时审核用户查询内容，判定风险等级', skills: ['敏感词检测', '风险评级', '自动拦截'], calls: '5,230', successRate: '99.1%' },
])

const models = ref([
  { name: 'GPT-4o', provider: 'OpenAI', tokens: '128K', enabled: true },
  { name: 'Claude-3.5 Sonnet', provider: 'Anthropic', tokens: '200K', enabled: true },
  { name: 'Qwen-Max', provider: 'Alibaba Cloud', tokens: '32K', enabled: false },
])

const functionCalls = ref([
  { name: 'execute_sql', icon: 'code', iconClass: 'text-primary', type: 'Function Call', typeClass: 'bg-blue-100 text-blue-700', desc: '执行生成的SQL查询并返回结果', invocations: 12840, latency: '230ms' },
  { name: 'generate_chart', icon: 'bar_chart', iconClass: 'text-green-700', type: 'Function Call', typeClass: 'bg-green-100 text-green-700', desc: '根据查询结果自动生成可视化图表', invocations: 3560, latency: '450ms' },
  { name: 'mcp_data_source', icon: 'api', iconClass: 'text-purple-700', type: 'MCP Server', typeClass: 'bg-purple-100 text-purple-700', desc: '连接外部数据源MCP服务', invocations: 890, latency: '120ms' },
])
</script>
