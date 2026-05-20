<script setup lang="ts"></script>

<template>
  <div class="admin-layout">
    <AdminSidebar />
    <div class="admin-main">
      <AdminHeader />
      <main class="admin-content">
        <slot />
      </main>
    </div>
  </div>
</template>

<style scoped>
  .admin-layout {
    display: flex;
    min-height: 100vh;
    background-color: #f5f5f5;
  }

  .admin-main {
    flex: 1;
    display: flex;
    flex-direction: column;
    margin-left: 250px;
  }

  .admin-content {
    flex: 1;
    padding: 2rem;
    max-width: 1400px;
    width: 100%;
    margin: 0 auto;
  }

  @media (max-width: 768px) {
    .admin-main {
      margin-left: 0;
    }

    .admin-content {
      padding: 1rem;
    }
  }
</style>
