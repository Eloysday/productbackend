<script setup lang="ts"></script>

<template>
  <div class="app-layout">
    <LayoutHeader />
    <main class="main-content">
      <slot />
    </main>
    <LayoutFooter />
  </div>
</template>

<style scoped>
  .app-layout {
    min-height: 100vh;
    background-color: #1b1b1b;
    color: white;
    position: relative;
    display: flex;
    flex-direction: column;
  }

  .main-content {
    flex: 1;
    width: 100%;
    max-width: 1280px;
    margin: 0 auto;
    padding: 6rem 1.5rem 2rem; /* 顶部 header 高度 */
    position: relative;
    z-index: 1;
  }
</style>
