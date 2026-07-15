<template>
  <div>
    <div class="flex items-end justify-between mb-xl">
      <div>
        <h2 class="text-headline-lg text-on-surface">角色与权限</h2>
        <p class="text-body-lg text-on-surface-variant mt-sm">配置系统角色、菜单权限与功能访问控制。</p>
      </div>
      <button class="bg-primary text-on-primary px-lg py-sm rounded-lg flex items-center gap-sm text-title-lg hover:shadow-lg transition-all active:scale-95">
        <span class="material-symbols-outlined">add</span>
        新建角色
      </button>
    </div>

    <!-- Role Cards -->
    <div class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-gutter mb-lg">
      <div v-for="role in roles" :key="role.id" class="bg-surface-container-lowest rounded-xl border border-outline-variant shadow-sm p-md hover:shadow-md transition-shadow">
        <div class="flex items-center justify-between mb-md">
          <div class="flex items-center gap-sm">
            <div class="w-10 h-10 rounded-lg flex items-center justify-center" :class="role.bgClass">
              <span class="material-symbols-outlined" :class="role.iconClass">{{ role.icon }}</span>
            </div>
            <div>
              <h3 class="text-title-lg text-on-surface">{{ role.name }}</h3>
              <p class="text-label-md text-on-surface-variant">{{ role.userCount }} 个用户</p>
            </div>
          </div>
          <button class="p-1 hover:bg-surface-container-low rounded-lg transition-colors">
            <span class="material-symbols-outlined text-on-surface-variant text-[20px]">more_vert</span>
          </button>
        </div>
        <p class="text-body-md text-on-surface-variant mb-md">{{ role.desc }}</p>
        <div class="flex flex-wrap gap-xs mb-md">
          <span v-for="perm in role.permissions" :key="perm" class="px-sm py-xs bg-surface-container-low rounded-full text-label-md text-on-surface-variant">{{ perm }}</span>
        </div>
        <div class="flex items-center justify-between pt-sm border-t border-outline-variant">
          <span class="text-label-md text-on-surface-variant">权限等级: L{{ role.level }}</span>
          <button class="text-label-md text-primary hover:underline">编辑权限</button>
        </div>
      </div>
    </div>

    <!-- Permission Matrix -->
    <div class="bg-surface-container-lowest rounded-xl border border-outline-variant shadow-sm overflow-hidden">
      <div class="p-md border-b border-outline-variant">
        <h3 class="text-title-lg text-on-surface">权限矩阵</h3>
      </div>
      <div class="overflow-x-auto custom-scrollbar">
        <table class="w-full text-left border-collapse">
          <thead class="bg-surface-container-low">
            <tr>
              <th class="px-lg py-md text-label-md text-on-surface-variant uppercase border-b border-outline-variant">功能模块</th>
              <th class="px-lg py-md text-label-md text-on-surface-variant uppercase border-b border-outline-variant text-center">超级管理员</th>
              <th class="px-lg py-md text-label-md text-on-surface-variant uppercase border-b border-outline-variant text-center">数据分析师</th>
              <th class="px-lg py-md text-label-md text-on-surface-variant uppercase border-b border-outline-variant text-center">普通用户</th>
            </tr>
          </thead>
          <tbody class="divide-y divide-outline-variant">
            <tr v-for="mod in permissionMatrix" :key="mod.name" class="hover:bg-surface-container-low transition-colors">
              <td class="px-lg py-md text-body-md font-medium text-on-surface">{{ mod.name }}</td>
              <td v-for="role in ['admin', 'analyst', 'user']" :key="role" class="px-lg py-md text-center">
                <span class="material-symbols-outlined" :class="mod[role] ? 'text-green-600' : 'text-outline-variant'">
                  {{ mod[role] ? 'check_circle' : 'cancel' }}
                </span>
              </td>
            </tr>
          </tbody>
        </table>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue'

const roles = ref([
  { id: 1, name: '超级管理员', userCount: 3, icon: 'admin_panel_settings', bgClass: 'bg-primary/10', iconClass: 'text-primary', desc: '拥有系统全部权限，可管理所有模块和用户', permissions: ['用户管理', '数据源', 'AI清洗', '智能问数', '内容审核'], level: 4 },
  { id: 2, name: '数据分析师', userCount: 18, icon: 'analytics', bgClass: 'bg-green-100', iconClass: 'text-green-700', desc: '可访问数据仓库和智能问数功能', permissions: ['数据仓库', '智能问数', '可视化'], level: 2 },
  { id: 3, name: '普通用户', userCount: 246, icon: 'person', bgClass: 'bg-surface-container-high', iconClass: 'text-on-surface-variant', desc: '基础查询权限，仅可使用智能问数', permissions: ['智能问数'], level: 1 },
])

const permissionMatrix = ref([
  { name: '用户管理', admin: true, analyst: false, user: false },
  { name: '数据源配置', admin: true, analyst: false, user: false },
  { name: '任务管理', admin: true, analyst: true, user: false },
  { name: 'AI清洗', admin: true, analyst: true, user: false },
  { name: '数据仓库', admin: true, analyst: true, user: false },
  { name: '智能问数', admin: true, analyst: true, user: true },
  { name: '数字员工', admin: true, analyst: false, user: false },
  { name: '内容审核', admin: true, analyst: false, user: false },
  { name: '可视化大屏', admin: true, analyst: true, user: true },
])
</script>
