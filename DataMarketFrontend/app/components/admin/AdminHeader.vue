<script setup lang="ts">
  const { t } = useI18n()
  const { admin, logout } = useAuth()
  const router = useRouter()

  const handleLogout = async () => {
    await logout()
    router.push('/admin/login')
  }
</script>

<template>
  <header class="admin-header">
    <div class="header-content">
      <h1>{{ t('admin.contentManagement') }}</h1>
      <div class="header-right">
        <!-- <LanguageSwitcher /> -->
        <div v-if="admin" class="user-info">
          <span class="username">{{ admin.username }}</span>
          <button class="btn-logout" @click="handleLogout">{{ t('common.logout') }}</button>
        </div>
      </div>
    </div>
  </header>
</template>

<style scoped>
  .admin-header {
    background: white;
    border-bottom: 1px solid #e0e0e0;
    padding: 1rem 2rem;
  }

  .header-content {
    display: flex;
    justify-content: space-between;
    align-items: center;
  }

  h1 {
    font-size: 1.5rem;
    color: #2c3e50;
    margin: 0;
  }

  .header-right {
    display: flex;
    align-items: center;
    gap: 1rem;
  }

  .user-info {
    display: flex;
    align-items: center;
    gap: 1rem;
  }

  .username {
    color: #2c3e50;
    font-weight: 500;
  }

  .btn-logout {
    padding: 0.5rem 1rem;
    background-color: #e74c3c;
    color: white;
    border: none;
    border-radius: 4px;
    cursor: pointer;
    font-size: 0.9rem;
    transition: background-color 0.3s;
  }

  .btn-logout:hover {
    background-color: #c0392b;
  }

  @media (max-width: 768px) {
    .admin-header {
      padding: 1rem;
      padding-left: 4rem;
    }

    h1 {
      font-size: 1.2rem;
    }

    .username {
      display: none;
    }

    .btn-logout {
      padding: 0.5rem 0.75rem;
      font-size: 0.85rem;
    }
  }
</style>
