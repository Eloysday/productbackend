<template>
  <div v-if="isSidebarOpen" class="sidebar-overlay" @click="closeSidebar"></div>

  <aside class="sidebar" :class="{ 'drawer-open': isSidebarOpen }">
    <div class="sidebar-header">
      <h2 class="sidebar-title">分类筛选</h2>
      <button class="close-sidebar-btn" @click="closeSidebar">✕</button>
      <span
        class="view-all"
        :class="{ active: selectedCategory === null }"
        @click="handleSelect(null)"
      >
        查看所有 &gt;
      </span>
    </div>

    <div class="category-tree">
      <div v-for="l1 in categories" :key="l1.id" class="l1-group">
        <div class="l1-header" @click="toggleL1(l1.id)">
          <div class="l1-header-left">
            <span class="l1-icon">
              <img :src="getL1Icon(l1.name)" :alt="l1.name" class="l1-icon-img" />
            </span>
            <span class="l1-name">{{ l1.name }}</span>
          </div>
          <span class="l1-arrow" :class="{ 'is-open': !collapsedL1.includes(l1.id) }">
            <img src="/images/data-market/general/arrow_down.svg" alt="" />
          </span>
        </div>

        <ul v-show="!collapsedL1.includes(l1.id)" class="l2-list">
          <li
            v-for="l2 in l1.children"
            :key="l2.id"
            :class="['l2-item', { active: selectedCategory === l2.id }]"
            @click="handleSelect(l2.id)"
          >
            <span class="l2-name">{{ l2.name }}</span>
            <span v-if="selectedCategory === l2.id" class="l2-badge">{{ currentCount }}</span>
          </li>
        </ul>
      </div>
    </div>
  </aside>
</template>

<script setup lang="ts">
  import { ref } from 'vue'

  const props = defineProps<{
    categories: any[]
    selectedCategory: string | null
    isSidebarOpen: boolean
    currentCount: number // 传入 filteredTasks.length
  }>()

  const emit = defineEmits(['update:selectedCategory', 'update:isSidebarOpen'])

  // 存放被“折叠”的一级菜单 ID
  const collapsedL1 = ref<string[]>([])

  const toggleL1 = (id: string) => {
    if (collapsedL1.value.includes(id)) {
      collapsedL1.value = collapsedL1.value.filter((i) => i !== id)
    } else {
      collapsedL1.value.push(id)
    }
  }

  // === 交互事件 ===
  const handleSelect = (id: string | null) => {
    // 如果点击的是已经选中的，则取消选中 (为 null)
    const newVal = props.selectedCategory === id ? null : id
    emit('update:selectedCategory', newVal)
    closeSidebar() // 点击后自动收起移动端抽屉
  }

  const closeSidebar = () => {
    emit('update:isSidebarOpen', false)
  }

  // === 图标映射 ===
  const categoryIconMap: Record<string, string> = {
    工业生产装配: 'industry',
    家庭生活: 'home',
    教育场景: 'education',
    酒店服务: 'hotel',
    商业零售与陈列: 'retail',
    食品与餐饮: 'food',
    医疗护理: 'medical',
    专业科研: 'research',
    特种作业: 'special',
    物流仓储: 'logistics',
  }

  const getL1Icon = (l1Name: string) => {
    const iconName = categoryIconMap[l1Name] || 'default-category'
    return `/images/data-market/general/${iconName}.svg`
  }
</script>

<style scoped>
  /* ================= 左侧边栏专用样式 ================= */
  .sidebar {
    width: 220px;
    flex-shrink: 0;
    position: sticky;
    top: calc(140px + 2rem);
    max-height: calc(100vh - 100px);
    overflow-y: auto;
    scrollbar-width: none;
  }
  .sidebar::-webkit-scrollbar {
    display: none;
  }

  .sidebar-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: 1.2rem;
    padding: 0 0.5rem;
  }
  .sidebar-title {
    font-size: 1.6rem;
    font-weight: 800;
    color: #1a1a1a;
    margin: 0;
  }
  .view-all {
    font-size: 0.85rem;
    color: #808080;
    cursor: pointer;
    transition: color 0.2s;
    align-self: end;
  }
  .view-all:hover,
  .view-all.active {
    color: #9fc131;
  }

  .l1-group {
    margin-bottom: 0.5rem;
  }
  .l1-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    padding: 0.8rem 1rem;
    cursor: pointer;
    border-radius: 16px;
    background-color: #f3f3f3;
    width: 220px;
    height: 53px;
    transition: all 0.2s;
  }
  .l1-header:hover {
    box-shadow: 0 2px 8px rgba(0, 0, 0, 0.04);
  }
  .l1-header-left {
    display: flex;
    align-items: center;
    gap: 0.8rem;
  }
  .l1-icon-img {
    object-fit: contain;
    transition: opacity 0.2s;
    padding-top: 6px;
    align-self: center;
  }
  .l1-header:hover .l1-icon-img {
    opacity: 1;
  }
  .l1-name {
    font-size: 0.95rem;
    font-weight: 600;
    color: #334155;
  }
  .l1-arrow {
    font-size: 12px;
    color: #94a3b8;
    transition: transform 0.3s;
  }
  .l1-arrow.is-open {
    transform: rotate(180deg);
  }

  .l2-list {
    list-style: none;
    padding: 0;
    margin: 0.2rem 0 0.8rem 1.6rem;
    position: relative;
  }
  .l2-item {
    display: flex;
    justify-content: space-between;
    align-items: center;
    padding: 0.6rem 1rem 0.6rem 1.2rem;
    margin-bottom: 0.2rem;
    cursor: pointer;
    font-size: 0.9rem;
    color: #64748b;
    border-radius: 0 8px 8px 0;
    transition: all 0.2s;
    position: relative;
    border-left: 3px solid transparent;
    margin-left: -1px;
  }
  .l2-item:hover {
    color: #1e293b;
    background: rgba(255, 255, 255, 0.5);
  }
  .l2-item.active {
    color: #9fc131;
    font-weight: 600;
  }
  .l2-item::before,
  .l2-item::after {
    content: '';
    position: absolute;
    left: 0;
    border-color: #cbd5e1;
    border-style: solid;
    border-width: 0;
    pointer-events: none;
  }
  .l2-item::before {
    top: -0.2rem;
    bottom: 0;
    border-left-width: 1.5px;
  }
  .l2-item:last-child::before {
    bottom: 50%;
    width: 0.8rem;
    border-bottom-width: 1.5px;
    border-bottom-left-radius: 6px;
  }
  .l2-item:not(:last-child)::after {
    top: 50%;
    width: 0.8rem;
    border-top-width: 1.5px;
  }

  .l2-badge {
    background: #9fc131;
    color: white;
    font-size: 0.75rem;
    width: 20px;
    height: 20px;
    display: flex;
    align-items: center;
    justify-content: center;
    border-radius: 50%;
    font-weight: 400;
    padding-left: 0.07rem;
  }
  /* 移动端专属 */
  .sidebar-overlay,
  .close-sidebar-btn,
  .mobile-filter-bar {
    display: none;
  }

  /* 移动端适配 */
  @media (max-width: 768px) {
    .sidebar-overlay {
      display: block;
      position: fixed;
      inset: 0;
      background: rgba(0, 0, 0, 0.5);
      z-index: 1000;
      backdrop-filter: blur(2px);
    }
    .close-sidebar-btn {
      display: block;
      background: none;
      border: none;
      font-size: 1.5rem;
      color: #94a3b8;
      cursor: pointer;
    }
    .sidebar {
      position: fixed;
      left: -110%;
      top: 70px;
      bottom: 0;
      width: 85%;
      max-width: 320px;
      background: #ffffff;
      z-index: 1001;
      padding: 1.5rem 1rem;
      margin: 0;
      transition: left 0.3s cubic-bezier(0.4, 0, 0.2, 1);
      box-shadow: 4px 0 20px rgba(0, 0, 0, 0.1);
      overflow-y: auto;
      max-height: 100%;
    }
    .sidebar.drawer-open {
      left: 0;
    }
    .view-all {
      display: none;
    }
  }
</style>
