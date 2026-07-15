<template>
  <div>
    <div class="flex items-end justify-between mb-xl">
      <div>
        <h2 class="text-headline-lg text-on-surface">技能管理</h2>
        <p class="text-body-lg text-on-surface-variant mt-sm">管理 Function Call、MCP、Skill 三种类型的技能，支持手动创建和 AI 辅助创建。</p>
      </div>
      <div class="flex items-center gap-sm">
        <button @click="openAICreateDialog" class="px-lg py-sm rounded-lg flex items-center gap-sm text-title-lg border border-primary text-primary hover:bg-primary/5 transition-all active:scale-95">
          <span class="material-symbols-outlined">auto_awesome</span>
          AI 创建技能
        </button>
        <button @click="openCreateDialog" class="bg-primary text-on-primary px-lg py-sm rounded-lg flex items-center gap-sm text-title-lg hover:shadow-lg transition-all active:scale-95">
          <span class="material-symbols-outlined">add</span>
          添加技能
        </button>
      </div>
    </div>

    <!-- 搜索与筛选 -->
    <div class="flex items-center gap-md mb-lg">
      <div class="flex-1 flex items-center bg-surface-container-lowest border border-outline-variant rounded-lg px-md py-xs">
        <span class="material-symbols-outlined text-on-surface-variant mr-sm">search</span>
        <input v-model="searchQuery" type="text" placeholder="搜索技能名称或描述..." class="flex-1 bg-transparent outline-none text-body-md text-on-surface placeholder:text-on-surface-variant" />
      </div>
      <div class="flex items-center gap-sm">
        <button v-for="t in typeFilters" :key="t.value" @click="activeFilter = t.value"
          class="px-md py-xs rounded-lg text-label-md font-medium transition-colors"
          :class="activeFilter === t.value ? 'bg-primary text-on-primary' : 'bg-surface-container-low text-on-surface-variant hover:bg-surface-container-low/80'">
          {{ t.label }}
        </button>
      </div>
    </div>

    <!-- 技能列表 -->
    <div class="bg-surface-container-lowest rounded-xl border border-outline-variant shadow-sm overflow-hidden">
      <table class="w-full">
        <thead>
          <tr class="border-b border-outline-variant bg-surface-container-low">
            <th class="text-left px-md py-sm text-label-md font-bold text-on-surface-variant">技能名称</th>
            <th class="text-left px-md py-sm text-label-md font-bold text-on-surface-variant">类型</th>
            <th class="text-left px-md py-sm text-label-md font-bold text-on-surface-variant">描述</th>
            <th class="text-left px-md py-sm text-label-md font-bold text-on-surface-variant">调用次数</th>
            <th class="text-left px-md py-sm text-label-md font-bold text-on-surface-variant">延迟</th>
            <th class="text-left px-md py-sm text-label-md font-bold text-on-surface-variant">状态</th>
            <th class="text-right px-md py-sm text-label-md font-bold text-on-surface-variant">操作</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="skill in filteredSkills" :key="skill.id" class="border-b border-outline-variant/50 hover:bg-surface-container-low transition-colors">
            <td class="px-md py-sm">
              <div class="flex items-center gap-sm">
                <span class="material-symbols-outlined text-[20px]" :class="getTypeIconClass(skill.type)">{{ getTypeIcon(skill.type) }}</span>
                <span class="text-body-md font-medium text-on-surface">{{ skill.name }}</span>
              </div>
            </td>
            <td class="px-md py-sm">
              <span class="px-sm py-xs rounded text-label-md" :class="getTypeBadgeClass(skill.type)">{{ skill.type }}</span>
            </td>
            <td class="px-md py-sm text-body-md text-on-surface-variant max-w-[300px] truncate">{{ skill.description }}</td>
            <td class="px-md py-sm text-body-md text-on-surface-variant">{{ skill.invocations }}</td>
            <td class="px-md py-sm text-body-md text-on-surface-variant">{{ skill.latency }}</td>
            <td class="px-md py-sm">
              <span class="flex items-center gap-xs">
                <span class="w-2 h-2 rounded-full" :class="skill.enabled ? 'bg-green-600' : 'bg-on-surface-variant'"></span>
                <span class="text-label-md" :class="skill.enabled ? 'text-green-600' : 'text-on-surface-variant'">{{ skill.enabled ? '启用' : '禁用' }}</span>
              </span>
            </td>
            <td class="px-md py-sm text-right">
              <div class="flex items-center justify-end gap-xs">
                <button @click="viewSkill(skill)" class="p-xs rounded hover:bg-surface-container-low transition-colors" title="查看">
                  <span class="material-symbols-outlined text-[18px] text-on-surface-variant">visibility</span>
                </button>
                <button @click="editSkill(skill)" class="p-xs rounded hover:bg-surface-container-low transition-colors" title="编辑">
                  <span class="material-symbols-outlined text-[18px] text-on-surface-variant">edit</span>
                </button>
                <button @click="confirmDelete(skill)" class="p-xs rounded hover:bg-error-container/20 transition-colors" title="删除">
                  <span class="material-symbols-outlined text-[18px] text-error">delete</span>
                </button>
              </div>
            </td>
          </tr>
          <tr v-if="filteredSkills.length === 0">
            <td colspan="7" class="px-md py-xl text-center text-body-md text-on-surface-variant">暂无技能数据</td>
          </tr>
        </tbody>
      </table>
    </div>

    <!-- 手动创建/编辑技能对话框 -->
    <div v-if="showCreateDialog" class="fixed inset-0 bg-black/50 flex items-center justify-center z-[100]" @click.self="showCreateDialog = false">
      <div class="bg-surface rounded-xl shadow-2xl w-[680px] max-h-[90vh] overflow-y-auto">
        <div class="p-md border-b border-outline-variant flex items-center justify-between">
          <h3 class="text-title-lg text-on-surface">{{ isEditing ? '编辑技能' : '添加技能' }}</h3>
          <button @click="showCreateDialog = false" class="p-xs rounded hover:bg-surface-container-low transition-colors">
            <span class="material-symbols-outlined text-on-surface-variant">close</span>
          </button>
        </div>
        <div class="p-md space-y-md">
          <!-- 技能名称 -->
          <div>
            <label class="block text-label-md font-medium text-on-surface mb-xs">技能名称 <span class="text-error">*</span></label>
            <input v-model="form.name" type="text" placeholder="例如: execute_sql" class="w-full px-md py-sm border border-outline-variant rounded-lg bg-surface-container-lowest text-body-md text-on-surface outline-none focus:border-primary transition-colors" />
          </div>

          <!-- 技能类型 -->
          <div>
            <label class="block text-label-md font-medium text-on-surface mb-xs">技能类型 <span class="text-error">*</span></label>
            <div class="grid grid-cols-3 gap-sm">
              <button v-for="t in skillTypes" :key="t.value" @click="form.type = t.value"
                class="p-sm rounded-lg border-2 text-center transition-all"
                :class="form.type === t.value ? 'border-primary bg-primary/5' : 'border-outline-variant hover:border-primary/50'">
                <span class="material-symbols-outlined text-[28px] mb-xs" :class="form.type === t.value ? 'text-primary' : 'text-on-surface-variant'">{{ t.icon }}</span>
                <p class="text-label-md font-medium" :class="form.type === t.value ? 'text-primary' : 'text-on-surface-variant'">{{ t.label }}</p>
                <p class="text-[11px] text-on-surface-variant mt-xs">{{ t.desc }}</p>
              </button>
            </div>
          </div>

          <!-- 技能描述 -->
          <div>
            <div class="flex items-center justify-between mb-xs">
              <label class="block text-label-md font-medium text-on-surface">技能描述 <span class="text-error">*</span></label>
              <button @click="aiGenerateDescription" class="flex items-center gap-xs px-sm py-xs rounded text-label-md text-primary hover:bg-primary/5 transition-colors">
                <span class="material-symbols-outlined text-[16px]">auto_awesome</span>
                AI 生成描述
              </button>
            </div>
            <textarea v-model="form.description" rows="2" placeholder="描述该技能的功能和用途" class="w-full px-md py-sm border border-outline-variant rounded-lg bg-surface-container-lowest text-body-md text-on-surface outline-none focus:border-primary transition-colors resize-none"></textarea>
          </div>

          <!-- Function Call 参数 -->
          <template v-if="form.type === 'function_call'">
            <div>
              <label class="block text-label-md font-medium text-on-surface mb-xs">编程语言</label>
              <select v-model="form.language" class="w-full px-md py-sm border border-outline-variant rounded-lg bg-surface-container-lowest text-body-md text-on-surface outline-none focus:border-primary">
                <option value="python">Python</option>
              </select>
            </div>
            <div>
              <label class="block text-label-md font-medium text-on-surface mb-xs">函数代码 <span class="text-error">*</span></label>
              <textarea v-model="form.code" rows="8" placeholder="def execute_sql(query: str) -> dict:&#10;    # 在沙箱环境中运行的Python代码&#10;    pass" class="w-full px-md py-sm border border-outline-variant rounded-lg bg-surface-container-lowest text-body-md text-on-surface outline-none focus:border-primary transition-colors font-mono text-sm resize-none"></textarea>
              <p class="text-label-md text-on-surface-variant mt-xs">代码将在沙箱环境中安全运行</p>
            </div>
            <div>
              <label class="block text-label-md font-medium text-on-surface mb-xs">输入参数 (JSON Schema)</label>
              <textarea v-model="form.parameters" rows="4" placeholder='{ "type": "object", "properties": { "query": { "type": "string", "description": "SQL查询语句" } }, "required": ["query"] }' class="w-full px-md py-sm border border-outline-variant rounded-lg bg-surface-container-lowest text-body-md text-on-surface outline-none focus:border-primary transition-colors font-mono text-sm resize-none"></textarea>
            </div>
            <div>
              <label class="block text-label-md font-medium text-on-surface mb-xs">环境依赖</label>
              <textarea v-model="form.dependencies" rows="2" placeholder="每行一个依赖包，例如: pandas==2.0.0" class="w-full px-md py-sm border border-outline-variant rounded-lg bg-surface-container-lowest text-body-md text-on-surface outline-none focus:border-primary transition-colors font-mono text-sm resize-none"></textarea>
            </div>
          </template>

          <!-- MCP 参数 -->
          <template v-if="form.type === 'mcp'">
            <div>
              <label class="block text-label-md font-medium text-on-surface mb-xs">MCP 服务地址 <span class="text-error">*</span></label>
              <input v-model="form.mcpServerUrl" type="text" placeholder="例如: http://localhost:3000/mcp" class="w-full px-md py-sm border border-outline-variant rounded-lg bg-surface-container-lowest text-body-md text-on-surface outline-none focus:border-primary transition-colors" />
            </div>
            <div>
              <label class="block text-label-md font-medium text-on-surface mb-xs">MCP 工具名称 <span class="text-error">*</span></label>
              <input v-model="form.mcpToolName" type="text" placeholder="例如: data_source_query" class="w-full px-md py-sm border border-outline-variant rounded-lg bg-surface-container-lowest text-body-md text-on-surface outline-none focus:border-primary transition-colors" />
            </div>
            <div>
              <label class="block text-label-md font-medium text-on-surface mb-xs">传输方式</label>
              <select v-model="form.mcpTransport" class="w-full px-md py-sm border border-outline-variant rounded-lg bg-surface-container-lowest text-body-md text-on-surface outline-none focus:border-primary">
                <option value="stdio">Stdio</option>
                <option value="sse">SSE</option>
                <option value="streamable_http">Streamable HTTP</option>
              </select>
            </div>
            <div>
              <label class="block text-label-md font-medium text-on-surface mb-xs">认证信息 (可选)</label>
              <textarea v-model="form.mcpAuth" rows="2" placeholder='例如: { "api_key": "xxx" }' class="w-full px-md py-sm border border-outline-variant rounded-lg bg-surface-container-lowest text-body-md text-on-surface outline-none focus:border-primary transition-colors font-mono text-sm resize-none"></textarea>
            </div>
            <div>
              <label class="block text-label-md font-medium text-on-surface mb-xs">工具参数 (JSON Schema)</label>
              <textarea v-model="form.parameters" rows="4" placeholder='{ "type": "object", "properties": {} }' class="w-full px-md py-sm border border-outline-variant rounded-lg bg-surface-container-lowest text-body-md text-on-surface outline-none focus:border-primary transition-colors font-mono text-sm resize-none"></textarea>
            </div>
          </template>

          <!-- Skill 参数 -->
          <template v-if="form.type === 'skill'">
            <div>
              <label class="block text-label-md font-medium text-on-surface mb-xs">Skill 文件内容 (Markdown) <span class="text-error">*</span></label>
              <textarea v-model="form.skillMd" rows="10" placeholder="# 技能名称&#10;&#10;## 描述&#10;技能的详细描述...&#10;&#10;## 使用方式&#10;1. 步骤一&#10;2. 步骤二" class="w-full px-md py-sm border border-outline-variant rounded-lg bg-surface-container-lowest text-body-md text-on-surface outline-none focus:border-primary transition-colors font-mono text-sm resize-none"></textarea>
              <p class="text-label-md text-on-surface-variant mt-xs">对应 skill.md 文件的内容</p>
            </div>
          </template>
        </div>
        <div class="p-md border-t border-outline-variant flex items-center justify-end gap-sm">
          <button @click="showCreateDialog = false" class="px-lg py-sm rounded-lg text-title-md text-on-surface-variant hover:bg-surface-container-low transition-colors">取消</button>
          <button @click="saveSkill" class="px-lg py-sm rounded-lg bg-primary text-on-primary text-title-md hover:shadow-lg transition-all active:scale-95">{{ isEditing ? '保存修改' : '创建技能' }}</button>
        </div>
      </div>
    </div>

    <!-- AI 创建技能对话框 -->
    <div v-if="showAIDialog" class="fixed inset-0 bg-black/50 flex items-center justify-center z-[100]" @click.self="showAIDialog = false">
      <div class="bg-surface rounded-xl shadow-2xl w-[700px] max-h-[90vh] overflow-y-auto">
        <div class="p-md border-b border-outline-variant flex items-center justify-between">
          <div class="flex items-center gap-sm">
            <span class="material-symbols-outlined text-primary">auto_awesome</span>
            <h3 class="text-title-lg text-on-surface">AI 辅助创建技能</h3>
          </div>
          <button @click="showAIDialog = false" class="p-xs rounded hover:bg-surface-container-low transition-colors">
            <span class="material-symbols-outlined text-on-surface-variant">close</span>
          </button>
        </div>
        <div class="p-md space-y-md">
          <!-- 选择AI模型 -->
          <div>
            <label class="block text-label-md font-medium text-on-surface mb-xs">选择AI模型 <span class="text-error">*</span></label>
            <div v-if="aiModels.length === 0" class="p-sm bg-amber-50 border border-amber-200 rounded-lg text-body-md text-amber-700">
              暂无可用模型，请先在「模型管理」中配置并启用模型
            </div>
            <div v-else class="grid grid-cols-2 gap-sm">
              <div v-for="m in aiModels" :key="m.id" @click="aiForm.model_id = m.id"
                class="p-sm rounded-lg border-2 cursor-pointer transition-all"
                :class="aiForm.model_id === m.id ? 'border-primary bg-primary/5' : 'border-outline-variant hover:border-primary/50'">
                <div class="flex items-center gap-sm">
                  <span class="material-symbols-outlined text-[18px] text-primary">neurology</span>
                  <div>
                    <p class="text-body-md font-medium text-on-surface">{{ m.name }}</p>
                    <p class="text-label-md text-on-surface-variant">{{ m.model_id }}</p>
                  </div>
                  <span v-if="m.is_default" class="ml-auto px-xs py-xs bg-primary/10 text-primary rounded text-[10px] font-bold">默认</span>
                </div>
              </div>
            </div>
          </div>

          <!-- 技能类型 -->
          <div>
            <label class="block text-label-md font-medium text-on-surface mb-xs">技能类型 <span class="text-error">*</span></label>
            <div class="grid grid-cols-3 gap-sm">
              <button v-for="t in skillTypes" :key="t.value" @click="aiForm.type = t.value"
                class="p-sm rounded-lg border-2 text-center transition-all"
                :class="aiForm.type === t.value ? 'border-primary bg-primary/5' : 'border-outline-variant hover:border-primary/50'">
                <span class="material-symbols-outlined text-[24px] mb-xs" :class="aiForm.type === t.value ? 'text-primary' : 'text-on-surface-variant'">{{ t.icon }}</span>
                <p class="text-label-md font-medium" :class="aiForm.type === t.value ? 'text-primary' : 'text-on-surface-variant'">{{ t.label }}</p>
              </button>
            </div>
          </div>

          <!-- 自然语言描述 -->
          <div>
            <label class="block text-label-md font-medium text-on-surface mb-xs">用自然语言描述你想要的技能 <span class="text-error">*</span></label>
            <textarea v-model="aiForm.description" rows="4" placeholder="例如: 我需要一个可以查询MySQL数据库的技能，接收SQL语句作为参数，返回查询结果...&#10;&#10;或者描述你要调用的第三方API的功能，然后配合下方API文档让AI生成对应的Function Call代码" class="w-full px-md py-sm border border-outline-variant rounded-lg bg-surface-container-lowest text-body-md text-on-surface outline-none focus:border-primary transition-colors resize-none"></textarea>
          </div>

          <!-- API文档输入 -->
          <div>
            <label class="block text-label-md font-medium text-on-surface mb-xs">API文档内容 <span class="text-on-surface-variant">(可选，粘贴第三方API文档帮助AI生成更准确的Function Call代码)</span></label>
            <textarea v-model="aiForm.api_doc" rows="6" placeholder="粘贴API文档内容，例如：&#10;&#10;GET /api/weather&#10;参数：city (string, 必填) - 城市名称&#10;返回：{ temperature: number, humidity: number, description: string }&#10;&#10;AI将根据文档生成对应的Python函数代码和参数定义" class="w-full px-md py-sm border border-outline-variant rounded-lg bg-surface-container-lowest text-body-md text-on-surface outline-none focus:border-primary transition-colors resize-none font-mono text-sm"></textarea>
          </div>

          <!-- AI 生成结果 -->
          <div v-if="aiGenerating" class="flex flex-col items-center justify-center py-lg">
            <span class="material-symbols-outlined animate-spin text-primary text-[32px] mb-sm">progress_activity</span>
            <span class="text-body-md text-on-surface-variant">AI 正在生成技能参数，请稍候...</span>
            <span class="text-label-md text-on-surface-variant mt-xs">这可能需要 10-30 秒</span>
          </div>
          <div v-if="aiGenerated && !aiGenerating" class="bg-primary/5 border border-primary/20 rounded-lg p-md">
            <div class="flex items-center gap-sm mb-sm">
              <span class="material-symbols-outlined text-primary text-[18px]">check_circle</span>
              <span class="text-label-md font-bold text-primary">AI 已生成技能参数</span>
            </div>
            <p class="text-body-md text-on-surface-variant">点击下方按钮将跳转到手动创建界面，AI 生成的参数将自动填充到表单中，你可以进一步调整。</p>
          </div>
          <div v-if="aiError" class="bg-error/5 border border-error/20 rounded-lg p-md">
            <div class="flex items-center gap-sm mb-sm">
              <span class="material-symbols-outlined text-error text-[18px]">error</span>
              <span class="text-label-md font-bold text-error">生成失败</span>
            </div>
            <p class="text-body-md text-on-surface-variant">{{ aiError }}</p>
          </div>
        </div>
        <div class="p-md border-t border-outline-variant flex items-center justify-end gap-sm">
          <button @click="showAIDialog = false" class="px-lg py-sm rounded-lg text-title-md text-on-surface-variant hover:bg-surface-container-low transition-colors">取消</button>
          <button v-if="!aiGenerated" @click="generateWithAI" :disabled="aiGenerating || !aiForm.type || !aiForm.description || !aiForm.model_id" class="px-lg py-sm rounded-lg bg-primary text-on-primary text-title-md hover:shadow-lg transition-all active:scale-95 disabled:opacity-50 disabled:cursor-not-allowed">
            <span v-if="aiGenerating" class="flex items-center gap-sm"><span class="material-symbols-outlined animate-spin text-[18px]">progress_activity</span>生成中...</span>
            <span v-else class="flex items-center gap-sm"><span class="material-symbols-outlined text-[18px]">auto_awesome</span>AI 生成</span>
          </button>
          <button v-else @click="applyAIGenerated" class="px-lg py-sm rounded-lg bg-primary text-on-primary text-title-md hover:shadow-lg transition-all active:scale-95">填充到创建表单</button>
        </div>
      </div>
    </div>

    <!-- 查看技能详情对话框 -->
    <div v-if="showViewDialog" class="fixed inset-0 bg-black/50 flex items-center justify-center z-[100]" @click.self="showViewDialog = false">
      <div class="bg-surface rounded-xl shadow-2xl w-[680px] max-h-[90vh] overflow-y-auto">
        <div class="p-md border-b border-outline-variant flex items-center justify-between">
          <h3 class="text-title-lg text-on-surface">技能详情</h3>
          <button @click="showViewDialog = false" class="p-xs rounded hover:bg-surface-container-low transition-colors">
            <span class="material-symbols-outlined text-on-surface-variant">close</span>
          </button>
        </div>
        <div class="p-md space-y-md" v-if="viewingSkill">
          <div class="grid grid-cols-2 gap-md">
            <div>
              <p class="text-label-md text-on-surface-variant">技能名称</p>
              <p class="text-body-lg font-medium text-on-surface">{{ viewingSkill.name }}</p>
            </div>
            <div>
              <p class="text-label-md text-on-surface-variant">类型</p>
              <span class="px-sm py-xs rounded text-label-md" :class="getTypeBadgeClass(viewingSkill.type)">{{ viewingSkill.type }}</span>
            </div>
          </div>
          <div>
            <p class="text-label-md text-on-surface-variant">描述</p>
            <p class="text-body-md text-on-surface">{{ viewingSkill.description }}</p>
          </div>
          <template v-if="viewingSkill.type === 'function_call'">
            <div>
              <p class="text-label-md text-on-surface-variant">编程语言</p>
              <p class="text-body-md text-on-surface">{{ viewingSkill.language || 'Python' }}</p>
            </div>
            <div>
              <p class="text-label-md text-on-surface-variant">函数代码</p>
              <pre class="bg-surface-container-low p-md rounded-lg text-sm text-on-surface overflow-x-auto">{{ viewingSkill.code }}</pre>
            </div>
            <div v-if="viewingSkill.parameters">
              <p class="text-label-md text-on-surface-variant">输入参数</p>
              <pre class="bg-surface-container-low p-md rounded-lg text-sm text-on-surface overflow-x-auto">{{ viewingSkill.parameters }}</pre>
            </div>
            <div v-if="viewingSkill.dependencies">
              <p class="text-label-md text-on-surface-variant">环境依赖</p>
              <pre class="bg-surface-container-low p-md rounded-lg text-sm text-on-surface overflow-x-auto">{{ viewingSkill.dependencies }}</pre>
            </div>
          </template>
          <template v-if="viewingSkill.type === 'mcp'">
            <div>
              <p class="text-label-md text-on-surface-variant">MCP 服务地址</p>
              <p class="text-body-md text-on-surface">{{ viewingSkill.mcpServerUrl }}</p>
            </div>
            <div>
              <p class="text-label-md text-on-surface-variant">MCP 工具名称</p>
              <p class="text-body-md text-on-surface">{{ viewingSkill.mcpToolName }}</p>
            </div>
            <div>
              <p class="text-label-md text-on-surface-variant">传输方式</p>
              <p class="text-body-md text-on-surface">{{ viewingSkill.mcpTransport }}</p>
            </div>
            <div v-if="viewingSkill.mcpAuth">
              <p class="text-label-md text-on-surface-variant">认证信息</p>
              <pre class="bg-surface-container-low p-md rounded-lg text-sm text-on-surface overflow-x-auto">{{ viewingSkill.mcpAuth }}</pre>
            </div>
            <div v-if="viewingSkill.parameters">
              <p class="text-label-md text-on-surface-variant">工具参数</p>
              <pre class="bg-surface-container-low p-md rounded-lg text-sm text-on-surface overflow-x-auto">{{ viewingSkill.parameters }}</pre>
            </div>
          </template>
          <template v-if="viewingSkill.type === 'skill'">
            <div>
              <p class="text-label-md text-on-surface-variant">Skill 文件内容</p>
              <pre class="bg-surface-container-low p-md rounded-lg text-sm text-on-surface overflow-x-auto whitespace-pre-wrap">{{ viewingSkill.skillMd }}</pre>
            </div>
          </template>
          <div class="grid grid-cols-3 gap-md">
            <div>
              <p class="text-label-md text-on-surface-variant">调用次数</p>
              <p class="text-body-lg font-bold text-on-surface">{{ viewingSkill.invocations }}</p>
            </div>
            <div>
              <p class="text-label-md text-on-surface-variant">延迟</p>
              <p class="text-body-lg font-bold text-on-surface">{{ viewingSkill.latency }}</p>
            </div>
            <div>
              <p class="text-label-md text-on-surface-variant">状态</p>
              <span class="flex items-center gap-xs">
                <span class="w-2 h-2 rounded-full" :class="viewingSkill.enabled ? 'bg-green-600' : 'bg-on-surface-variant'"></span>
                <span class="text-body-md" :class="viewingSkill.enabled ? 'text-green-600' : 'text-on-surface-variant'">{{ viewingSkill.enabled ? '启用' : '禁用' }}</span>
              </span>
            </div>
          </div>
        </div>
        <div class="p-md border-t border-outline-variant flex items-center justify-end">
          <button @click="showViewDialog = false" class="px-lg py-sm rounded-lg text-title-md text-on-surface-variant hover:bg-surface-container-low transition-colors">关闭</button>
        </div>
      </div>
    </div>

    <!-- 删除确认对话框 -->
    <div v-if="showDeleteDialog" class="fixed inset-0 bg-black/50 flex items-center justify-center z-[100]" @click.self="showDeleteDialog = false">
      <div class="bg-surface rounded-xl shadow-2xl w-[420px]">
        <div class="p-md border-b border-outline-variant">
          <h3 class="text-title-lg text-on-surface">确认删除</h3>
        </div>
        <div class="p-md">
          <p class="text-body-md text-on-surface-variant">确定要删除技能 <b class="text-on-surface">{{ deletingSkill?.name }}</b> 吗？此操作不可撤销。</p>
        </div>
        <div class="p-md border-t border-outline-variant flex items-center justify-end gap-sm">
          <button @click="showDeleteDialog = false" class="px-lg py-sm rounded-lg text-title-md text-on-surface-variant hover:bg-surface-container-low transition-colors">取消</button>
          <button @click="deleteSkill" class="px-lg py-sm rounded-lg bg-error text-white text-title-md hover:shadow-lg transition-all active:scale-95">删除</button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'

const SKILL_API = 'http://localhost:8001/api/admin/skills'
const MODEL_API = 'http://localhost:8001/api/admin/models'
const AI_API = 'http://localhost:8001/api/admin/models/ai'
const token = () => sessionStorage.getItem('admin_token')
const headers = () => ({ 'Authorization': `Bearer ${token()}`, 'Content-Type': 'application/json' })

const skillTypes = [
  { value: 'function_call', label: 'Function Call', icon: 'code', desc: 'Python沙箱运行' },
  { value: 'mcp', label: 'MCP', icon: 'api', desc: '调用MCP服务' },
  { value: 'skill', label: 'Skill', icon: 'description', desc: 'Skill.md文件' },
]

const typeFilters = [
  { value: 'all', label: '全部' },
  { value: 'function_call', label: 'Function Call' },
  { value: 'mcp', label: 'MCP' },
  { value: 'skill', label: 'Skill' },
]

const searchQuery = ref('')
const activeFilter = ref('all')
const skills = ref([])
const loading = ref(false)

const filteredSkills = computed(() => {
  return skills.value.filter(s => {
    const matchType = activeFilter.value === 'all' || s.type === activeFilter.value
    const matchSearch = !searchQuery.value || s.name.toLowerCase().includes(searchQuery.value.toLowerCase()) || (s.description || '').toLowerCase().includes(searchQuery.value.toLowerCase())
    return matchType && matchSearch
  })
})

// 加载技能列表
async function loadSkills() {
  loading.value = true
  try {
    const res = await fetch(SKILL_API, { headers: headers() })
    const data = await res.json()
    if (data.code === 200) {
      skills.value = data.data.items || []
    }
  } catch (e) {
    console.error('加载技能失败', e)
  } finally {
    loading.value = false
  }
}

// 手动创建/编辑
const showCreateDialog = ref(false)
const isEditing = ref(false)
const editingId = ref(null)
const form = ref(getDefaultForm())
const saving = ref(false)

function getDefaultForm() {
  return {
    name: '', type: 'function_call', description: '',
    language: 'python', code: '', parameters: '', dependencies: '',
    mcpServerUrl: '', mcpToolName: '', mcpTransport: 'sse', mcpAuth: '',
    skillMd: '', enabled: true,
  }
}

function openCreateDialog() {
  isEditing.value = false
  editingId.value = null
  form.value = getDefaultForm()
  showCreateDialog.value = true
}

function editSkill(skill) {
  isEditing.value = true
  editingId.value = skill.id
  form.value = {
    name: skill.name, type: skill.type, description: skill.description || '',
    language: skill.language || 'python', code: skill.code || '', parameters: skill.parameters || '', dependencies: skill.dependencies || '',
    mcpServerUrl: skill.mcpServerUrl || '', mcpToolName: skill.mcpToolName || '', mcpTransport: skill.mcpTransport || 'sse', mcpAuth: skill.mcpAuth || '',
    skillMd: skill.skillMd || '',
    enabled: skill.enabled !== undefined ? skill.enabled : true,
  }
  showCreateDialog.value = true
}

async function saveSkill() {
  if (!form.value.name || !form.value.type || !form.value.description) {
    alert('请填写必填项：技能名称、类型、描述')
    return
  }
  saving.value = true
  try {
    // 构建后端字段名
    const body = {
      name: form.value.name,
      type: form.value.type,
      description: form.value.description,
      enabled: form.value.enabled !== undefined ? form.value.enabled : true,
      language: form.value.language,
      code: form.value.code || null,
      parameters: form.value.parameters || null,
      dependencies: form.value.dependencies || null,
      mcp_server_url: form.value.mcpServerUrl || null,
      mcp_tool_name: form.value.mcpToolName || null,
      mcp_transport: form.value.mcpTransport || 'sse',
      mcp_auth: form.value.mcpAuth || null,
      skill_md: form.value.skillMd || null,
    }
    let res
    if (isEditing.value) {
      res = await fetch(`${SKILL_API}/${editingId.value}`, { method: 'PUT', headers: headers(), body: JSON.stringify(body) })
    } else {
      res = await fetch(SKILL_API, { method: 'POST', headers: headers(), body: JSON.stringify(body) })
    }
    const data = await res.json()
    if (data.code === 200) {
      showCreateDialog.value = false
      await loadSkills()
    } else {
      alert('保存失败：' + (data.message || data.detail || '未知错误'))
    }
  } catch (e) {
    alert('保存失败，网络错误：' + e.message)
  } finally {
    saving.value = false
  }
}

// 查看
const showViewDialog = ref(false)
const viewingSkill = ref(null)
function viewSkill(skill) {
  viewingSkill.value = skill
  showViewDialog.value = true
}

// 删除
const showDeleteDialog = ref(false)
const deletingSkill = ref(null)
function confirmDelete(skill) {
  deletingSkill.value = skill
  showDeleteDialog.value = true
}
async function deleteSkill() {
  if (deletingSkill.value) {
    try {
      const res = await fetch(`${SKILL_API}/${deletingSkill.value.id}`, { method: 'DELETE', headers: headers() })
      const data = await res.json()
      if (data.code === 200) {
        await loadSkills()
      } else {
        alert('删除失败：' + (data.message || '未知错误'))
      }
    } catch (e) {
      alert('删除失败，网络错误：' + e.message)
    }
  }
  showDeleteDialog.value = false
  deletingSkill.value = null
}

// AI 创建
const showAIDialog = ref(false)
const aiGenerating = ref(false)
const aiGenerated = ref(false)
const aiError = ref('')
const aiModels = ref([])
const aiGeneratedData = ref(null)
const aiForm = ref({ type: 'function_call', description: '', api_doc: '', model_id: null })

async function loadAIModels() {
  try {
    const res = await fetch(`${MODEL_API}?active_only=true`, { headers: headers() })
    const data = await res.json()
    if (data.code === 200) {
      aiModels.value = data.data.items || data.data
      const defaultModel = aiModels.value.find(m => m.is_default)
      if (defaultModel && !aiForm.value.model_id) {
        aiForm.value.model_id = defaultModel.id
      }
    }
  } catch (e) {
    console.error('加载AI模型失败', e)
  }
}

function openAICreateDialog() {
  aiForm.value = { type: 'function_call', description: '', api_doc: '', model_id: null }
  aiGenerating.value = false
  aiGenerated.value = false
  aiError.value = ''
  aiGeneratedData.value = null
  showAIDialog.value = true
  loadAIModels()
}

async function generateWithAI() {
  if (!aiForm.value.model_id) {
    aiError.value = '请先选择一个AI模型'
    return
  }
  aiGenerating.value = true
  aiGenerated.value = false
  aiError.value = ''
  aiGeneratedData.value = null

  try {
    const res = await fetch(`${AI_API}/generate-skill`, {
      method: 'POST',
      headers: headers(),
      body: JSON.stringify({
        skill_type: aiForm.value.type,
        description: aiForm.value.description,
        api_doc: aiForm.value.api_doc || null,
        model_id: aiForm.value.model_id
      })
    })
    const data = await res.json()
    if (data.code === 200) {
      aiGeneratedData.value = data.data
      aiGenerated.value = true
    } else {
      aiError.value = data.message || '生成失败，请重试'
    }
  } catch (e) {
    aiError.value = '网络错误，请检查后端服务是否正常运行：' + e.message
  } finally {
    aiGenerating.value = false
  }
}

function applyAIGenerated() {
  const generated = aiGeneratedData.value
  if (!generated) return

  form.value = getDefaultForm()
  form.value.type = aiForm.value.type

  if (generated.name) form.value.name = generated.name
  if (generated.description) form.value.description = generated.description

  if (aiForm.value.type === 'function_call') {
    if (generated.code) form.value.code = generated.code
    if (generated.parameters) {
      form.value.parameters = typeof generated.parameters === 'string'
        ? generated.parameters
        : JSON.stringify(generated.parameters, null, 2)
    }
    if (generated.dependencies) form.value.dependencies = generated.dependencies
  } else if (aiForm.value.type === 'mcp') {
    if (generated.mcpServerUrl) form.value.mcpServerUrl = generated.mcpServerUrl
    if (generated.mcpToolName) form.value.mcpToolName = generated.mcpToolName
    if (generated.mcpTransport) form.value.mcpTransport = generated.mcpTransport
    if (generated.mcpAuth) form.value.mcpAuth = generated.mcpAuth
    if (generated.parameters) {
      form.value.parameters = typeof generated.parameters === 'string'
        ? generated.parameters
        : JSON.stringify(generated.parameters, null, 2)
    }
  } else if (aiForm.value.type === 'skill') {
    if (generated.skillMd) form.value.skillMd = generated.skillMd
  }

  showAIDialog.value = false
  isEditing.value = false
  editingId.value = null
  showCreateDialog.value = true
}

// AI生成技能描述
async function aiGenerateDescription() {
  if (!form.value.name && !form.value.code && !form.value.skillMd) {
    alert('请先填写技能名称或相关内容')
    return
  }
  try {
    if (aiModels.value.length === 0) await loadAIModels()
    const defaultModel = aiModels.value.find(m => m.is_default)
    const modelId = defaultModel?.id || aiModels.value[0]?.id
    if (!modelId) {
      alert('暂无可用AI模型，请先在模型管理中配置')
      return
    }
    const res = await fetch(`${AI_API}/generate-description`, {
      method: 'POST',
      headers: headers(),
      body: JSON.stringify({
        skill_type: form.value.type,
        description: form.value.description || form.value.name || form.value.code?.substring(0, 200) || '',
        model_id: modelId
      })
    })
    const data = await res.json()
    if (data.code === 200 && data.data?.description) {
      form.value.description = data.data.description
    } else {
      alert('生成描述失败：' + (data.message || '未知错误'))
    }
  } catch (e) {
    alert('网络错误：' + e.message)
  }
}

onMounted(() => {
  loadSkills()
  loadAIModels()
})

// 工具函数
function getTypeIcon(type) {
  const map = { function_call: 'code', mcp: 'api', skill: 'description' }
  return map[type] || 'extension'
}
function getTypeIconClass(type) {
  const map = { function_call: 'text-primary', mcp: 'text-purple-700', skill: 'text-amber-700' }
  return map[type] || ''
}
function getTypeBadgeClass(type) {
  const map = {
    function_call: 'bg-blue-100 text-blue-700',
    mcp: 'bg-purple-100 text-purple-700',
    skill: 'bg-amber-100 text-amber-700'
  }
  return map[type] || 'bg-surface-container-low text-on-surface-variant'
}
</script>
