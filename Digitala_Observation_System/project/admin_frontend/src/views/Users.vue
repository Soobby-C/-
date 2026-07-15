<template>
  <div>
    <div class="flex items-end justify-between mb-xl">
      <div>
        <h2 class="text-headline-lg text-on-surface">用户管理</h2>
        <p class="text-body-lg text-on-surface-variant mt-sm">管理系统用户账号、角色绑定与权限分配。</p>
      </div>
      <button class="bg-primary text-on-primary px-lg py-sm rounded-lg flex items-center gap-sm text-title-lg hover:shadow-lg transition-all active:scale-95">
        <span class="material-symbols-outlined">person_add</span>
        新增用户
      </button>
    </div>

    <!-- Stats -->
    <div class="grid grid-cols-1 md:grid-cols-3 gap-gutter mb-lg">
      <div class="bg-surface-container-lowest p-md rounded-xl border border-outline-variant shadow-sm flex items-center gap-md">
        <div class="w-12 h-12 rounded-lg bg-primary/10 flex items-center justify-center text-primary">
          <span class="material-symbols-outlined">group</span>
        </div>
        <div>
          <p class="text-label-md text-on-surface-variant">总用户数</p>
          <p class="text-headline-sm text-on-surface font-bold">1,284</p>
        </div>
      </div>
      <div class="bg-surface-container-lowest p-md rounded-xl border border-outline-variant shadow-sm flex items-center gap-md">
        <div class="w-12 h-12 rounded-lg bg-green-100 flex items-center justify-center text-green-700">
          <span class="material-symbols-outlined">check_circle</span>
        </div>
        <div>
          <p class="text-label-md text-on-surface-variant">活跃用户</p>
          <p class="text-headline-sm text-on-surface font-bold">892</p>
        </div>
      </div>
      <div class="bg-surface-container-lowest p-md rounded-xl border border-outline-variant shadow-sm flex items-center gap-md">
        <div class="w-12 h-12 rounded-lg bg-amber-100 flex items-center justify-center text-amber-700">
          <span class="material-symbols-outlined">admin_panel_settings</span>
        </div>
        <div>
          <p class="text-label-md text-on-surface-variant">管理员</p>
          <p class="text-headline-sm text-on-surface font-bold">24</p>
        </div>
      </div>
    </div>

    <!-- User Table -->
    <div class="bg-surface-container-lowest rounded-xl border border-outline-variant shadow-sm overflow-hidden">
      <div class="p-md border-b border-outline-variant flex flex-wrap items-center justify-between gap-md bg-surface-container-low">
        <div class="flex items-center gap-sm">
          <span class="text-title-lg mr-md">用户列表</span>
          <select class="border-outline-variant bg-surface-container-lowest rounded-lg text-body-md px-md py-sm">
            <option>全部角色</option>
            <option>超级管理员</option>
            <option>数据分析师</option>
            <option>普通用户</option>
          </select>
          <select class="border-outline-variant bg-surface-container-lowest rounded-lg text-body-md px-md py-sm">
            <option>全部状态</option>
            <option>活跃</option>
            <option>禁用</option>
          </select>
        </div>
        <div class="relative">
          <span class="absolute inset-y-0 left-0 pl-3 flex items-center text-outline">
            <span class="material-symbols-outlined">search</span>
          </span>
          <input class="pl-10 pr-4 py-sm border border-outline-variant rounded-full bg-surface-container-low text-body-md focus:outline-none focus:ring-2 focus:ring-primary w-64" placeholder="搜索用户..." type="text" />
        </div>
      </div>
      <div class="overflow-x-auto custom-scrollbar">
        <table class="w-full text-left border-collapse">
          <thead class="bg-surface-container-low">
            <tr>
              <th class="px-lg py-md text-label-md text-on-surface-variant uppercase border-b border-outline-variant">用户名</th>
              <th class="px-lg py-md text-label-md text-on-surface-variant uppercase border-b border-outline-variant">邮箱</th>
              <th class="px-lg py-md text-label-md text-on-surface-variant uppercase border-b border-outline-variant">角色</th>
              <th class="px-lg py-md text-label-md text-on-surface-variant uppercase border-b border-outline-variant">状态</th>
              <th class="px-lg py-md text-label-md text-on-surface-variant uppercase border-b border-outline-variant">最后登录</th>
              <th class="px-lg py-md text-label-md text-on-surface-variant uppercase border-b border-outline-variant text-right">操作</th>
            </tr>
          </thead>
          <tbody class="divide-y divide-outline-variant">
            <tr v-for="user in users" :key="user.id" class="hover:bg-surface-container-low transition-colors group">
              <td class="px-lg py-md">
                <div class="flex items-center gap-sm">
                  <div class="w-8 h-8 rounded-full bg-primary/10 flex items-center justify-center text-primary text-label-md font-bold">{{ user.name.charAt(0) }}</div>
                  <span class="text-body-lg font-medium text-on-surface">{{ user.name }}</span>
                </div>
              </td>
              <td class="px-lg py-md text-body-md text-on-surface-variant">{{ user.email }}</td>
              <td class="px-lg py-md">
                <span class="px-sm py-xs rounded text-label-md" :class="user.roleClass">{{ user.role }}</span>
              </td>
              <td class="px-lg py-md">
                <div class="flex items-center gap-xs" :class="user.active ? 'text-green-600' : 'text-on-surface-variant'">
                  <span class="w-2 h-2 rounded-full" :class="user.active ? 'bg-green-600' : 'bg-on-surface-variant'"></span>
                  <span class="text-body-md">{{ user.active ? '活跃' : '禁用' }}</span>
                </div>
              </td>
              <td class="px-lg py-md text-body-md text-on-surface-variant">{{ user.lastLogin }}</td>
              <td class="px-lg py-md text-right">
                <div class="flex items-center justify-end gap-sm opacity-60 group-hover:opacity-100 transition-opacity">
                  <button class="p-1 hover:text-primary transition-colors" title="编辑"><span class="material-symbols-outlined">edit</span></button>
                  <button class="p-1 hover:text-error transition-colors" title="删除"><span class="material-symbols-outlined">delete</span></button>
                </div>
              </td>
            </tr>
          </tbody>
        </table>
      </div>
      <!-- Pagination -->
      <div class="p-md border-t border-outline-variant flex items-center justify-between">
        <span class="text-label-md text-on-surface-variant">共 1,284 条记录</span>
        <div class="flex items-center gap-sm">
          <button class="px-sm py-xs border border-outline-variant rounded-lg text-label-md text-on-surface-variant hover:bg-surface-container-low">上一页</button>
          <button class="px-sm py-xs bg-primary text-on-primary rounded-lg text-label-md">1</button>
          <button class="px-sm py-xs border border-outline-variant rounded-lg text-label-md text-on-surface-variant hover:bg-surface-container-low">2</button>
          <button class="px-sm py-xs border border-outline-variant rounded-lg text-label-md text-on-surface-variant hover:bg-surface-container-low">3</button>
          <button class="px-sm py-xs border border-outline-variant rounded-lg text-label-md text-on-surface-variant hover:bg-surface-container-low">下一页</button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue'

const users = ref([
  { id: 1, name: '张明', email: 'zhangming@datawise.com', role: '超级管理员', roleClass: 'bg-primary/10 text-primary', active: true, lastLogin: '2023-11-20 14:30' },
  { id: 2, name: '李华', email: 'lihua@datawise.com', role: '数据分析师', roleClass: 'bg-green-100 text-green-700', active: true, lastLogin: '2023-11-20 10:15' },
  { id: 3, name: '王芳', email: 'wangfang@datawise.com', role: '普通用户', roleClass: 'bg-surface-container-high text-on-surface-variant', active: true, lastLogin: '2023-11-19 16:45' },
  { id: 4, name: '赵伟', email: 'zhaowei@datawise.com', role: '数据分析师', roleClass: 'bg-green-100 text-green-700', active: false, lastLogin: '2023-11-15 09:20' },
  { id: 5, name: '陈静', email: 'chenjing@datawise.com', role: '普通用户', roleClass: 'bg-surface-container-high text-on-surface-variant', active: true, lastLogin: '2023-11-20 11:00' },
])
</script>
