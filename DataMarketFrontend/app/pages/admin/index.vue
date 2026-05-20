<script setup lang="ts">
  definePageMeta({
    middleware: 'admin-auth',
    layout: 'admin',
  })

  const { t } = useI18n()
</script>

<template>
  <div class="admin-dashboard">
    <h1>{{ t('admin.welcome') }}</h1>

    <section class="system-info">
      <h2>{{ t('admin.systemInfo') }}</h2>
      <div class="info-card">
        <div class="info-item">
          <span class="info-label">{{ t('admin.systemVersion') }}:</span>
          <span class="info-value">1.0.0</span>
        </div>
        <div class="info-item">
          <span class="info-label">{{ t('admin.database') }}:</span>
          <span class="info-value">SQLite</span>
        </div>
        <div class="info-item">
          <span class="info-label">{{ t('admin.framework') }}:</span>
          <span class="info-value">Nuxt 4</span>
        </div>
      </div>
    </section>
  </div>
</template>

<style scoped>
  .admin-dashboard {
    width: 100%;
  }

  h1 {
    font-size: 2rem;
    color: #2c3e50;
    margin-bottom: 2rem;
  }

  h2 {
    font-size: 1.5rem;
    color: #2c3e50;
    margin-bottom: 1.5rem;
  }

  .system-info {
    margin-bottom: 2rem;
  }

  .info-card {
    background: white;
    padding: 1.5rem;
    border-radius: 8px;
    box-shadow: 0 2px 4px rgba(0, 0, 0, 0.1);
  }

  .info-item {
    padding: 0.75rem 0;
    border-bottom: 1px solid #e0e0e0;
    display: flex;
    justify-content: space-between;
  }

  .info-item:last-child {
    border-bottom: none;
  }

  .info-label {
    color: #7f8c8d;
    font-weight: 500;
  }

  .info-value {
    color: #2c3e50;
  }

  @media (max-width: 768px) {
    h1 {
      font-size: 1.5rem;
    }
  }
</style>
