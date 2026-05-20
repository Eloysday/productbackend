<script setup lang="ts">
  const { t } = useI18n()
  const { isMobile } = useDevice()
  const sidebarOpen = ref(false)

  const menuItems = computed(() => [{ name: t('admin.overview'), path: '/admin', icon: '📊' }])

  const toggleSidebar = () => {
    sidebarOpen.value = !sidebarOpen.value
  }

  const closeSidebar = () => {
    if (isMobile.value) {
      sidebarOpen.value = false
    }
  }

  // 监听路由变化，自动关闭移动端侧边栏
  watch(
    () => useRoute().path,
    () => {
      closeSidebar()
    }
  )
</script>

<template>
  <div>
    <!-- 移动端菜单按钮 -->
    <button
      v-if="isMobile"
      class="sidebar-toggle"
      :aria-label="sidebarOpen ? '关闭菜单' : '打开菜单'"
      @click="toggleSidebar"
    >
      <span class="hamburger" :class="{ open: sidebarOpen }">
        <span></span>
        <span></span>
        <span></span>
      </span>
    </button>

    <!-- 遮罩层 -->
    <div v-if="isMobile && sidebarOpen" class="sidebar-overlay" @click="closeSidebar"></div>

    <!-- 侧边栏 -->
    <aside :class="['admin-sidebar', { open: sidebarOpen, mobile: isMobile }]">
      <div class="sidebar-header">
        <h2>{{ t('common.admin') }}</h2>
      </div>
      <nav class="sidebar-nav">
        <NuxtLink
          v-for="item in menuItems"
          :key="item.path"
          :to="item.path"
          class="nav-item"
          exact-active-class="active"
          @click="closeSidebar"
        >
          <span class="icon">{{ item.icon }}</span>
          <span class="name">{{ item.name }}</span>
        </NuxtLink>
      </nav>
    </aside>
  </div>
</template>

<style scoped>
  /* 移动端菜单按钮 */
  .sidebar-toggle {
    position: fixed;
    top: 1rem;
    left: 1rem;
    z-index: 1001;
    background: #2c3e50;
    border: none;
    border-radius: 8px;
    padding: 0.75rem;
    cursor: pointer;
    box-shadow: 0 2px 8px rgba(0, 0, 0, 0.2);
  }

  .hamburger {
    display: flex;
    flex-direction: column;
    gap: 5px;
    width: 24px;
  }

  .hamburger span {
    display: block;
    height: 3px;
    background-color: white;
    border-radius: 3px;
    transition: all 0.3s ease;
  }

  .hamburger.open span:nth-child(1) {
    transform: rotate(45deg) translate(7px, 7px);
  }

  .hamburger.open span:nth-child(2) {
    opacity: 0;
  }

  .hamburger.open span:nth-child(3) {
    transform: rotate(-45deg) translate(7px, -7px);
  }

  /* 遮罩层 */
  .sidebar-overlay {
    position: fixed;
    top: 0;
    left: 0;
    width: 100%;
    height: 100%;
    background-color: rgba(0, 0, 0, 0.5);
    z-index: 999;
    animation: fadeIn 0.3s ease;
  }

  @keyframes fadeIn {
    from {
      opacity: 0;
    }
    to {
      opacity: 1;
    }
  }

  /* 侧边栏 */
  .admin-sidebar {
    position: fixed;
    left: 0;
    top: 0;
    bottom: 0;
    width: 250px;
    background: #2c3e50;
    color: white;
    overflow-y: auto;
    z-index: 100;
    transition: transform 0.3s ease;
  }

  .admin-sidebar.mobile {
    z-index: 1000;
    transform: translateX(-100%);
    box-shadow: 2px 0 8px rgba(0, 0, 0, 0.3);
  }

  .admin-sidebar.mobile.open {
    transform: translateX(0);
  }

  .sidebar-header {
    padding: 1.5rem;
    border-bottom: 1px solid rgba(255, 255, 255, 0.1);
  }

  .sidebar-header h2 {
    font-size: 1.25rem;
    margin: 0;
    color: white;
  }

  .sidebar-nav {
    padding: 1rem 0;
  }

  .nav-item {
    display: flex;
    align-items: center;
    padding: 0.75rem 1.5rem;
    color: rgba(255, 255, 255, 0.7);
    text-decoration: none;
    transition: all 0.3s;
  }

  .nav-item:hover {
    background-color: rgba(255, 255, 255, 0.1);
    color: white;
  }

  .nav-item.active {
    background-color: #42b983;
    color: white;
  }

  .icon {
    margin-right: 0.75rem;
    font-size: 1.2rem;
  }

  .name {
    font-size: 0.95rem;
  }

  @media (min-width: 769px) {
    .sidebar-toggle {
      display: none;
    }

    .admin-sidebar {
      transform: translateX(0) !important;
    }
  }

  @media (max-width: 768px) {
    .admin-sidebar:not(.mobile) {
      display: none;
    }
  }
</style>
