<script setup lang="ts">
  const { locale, locales, setLocale } = useI18n()

  const availableLocales = computed(() => {
    return locales.value.filter((l: any) => l.code !== locale.value)
  })

  const switchLanguage = (code: 'zh' | 'en') => {
    setLocale(code)
  }
</script>

<template>
  <div class="language-switcher">
    <button
      v-for="loc in availableLocales"
      :key="loc.code"
      class="lang-button"
      :title="loc.name"
      @click="switchLanguage(loc.code)"
    >
      {{ loc.code === 'zh' ? '中文' : 'EN' }}
    </button>
  </div>
</template>

<style scoped>
  .language-switcher {
    display: flex;
    gap: 0.5rem;
    align-items: center;
  }

  .lang-button {
    background: #ffffff;
    border: 1px solid #e2e8f0;
    border-radius: 8px;
    padding: 0.65rem 0.75rem;
    color: #1e293b;
    display: flex;
    align-items: center;
    cursor: pointer;
    transition: all 0.2s;
    position: relative;
  }

  .lang-button:hover {
    background: #f1f5f9;
    border-color: #cbd5e1;
  }

  @media (max-width: 768px) {
    .lang-button {
      padding: 0.4rem 0.6rem;
      font-size: 0.8rem;
    }
  }
</style>
