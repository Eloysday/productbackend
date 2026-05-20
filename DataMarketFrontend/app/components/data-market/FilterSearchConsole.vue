<template>
  <div class="filter-search-wrapper">
    <div class="filter-search-console">
      <div class="l1-nav">
        <div class="l1-item" :class="{ active: selectedL1 === null }" @click="handleSelectL1(null)">
          {{ t('dataMarket.topConsole1') }}
        </div>
        <div
          v-for="cat in categories"
          :key="cat.id"
          class="l1-item"
          :class="{ active: selectedL1 === cat.id }"
          @click="handleSelectL1(cat.id)"
        >
          <span class="l1-icon">
            <div
              class="l1-icon-mask"
              :style="{
                '-webkit-mask-image': `url(${getL1Icon(cat.name)})`,
                'mask-image': `url(${getL1Icon(cat.name)})`,
              }"
            ></div>
          </span>
          <span class="l1-text">{{ cat.name }}</span>
        </div>
      </div>

      <div v-if="selectedL1 && currentL1Children.length > 0" class="l2-nav-wrapper">
        <span class="l2-label">{{ t('dataMarket.topConsole2') }}</span>
        <div class="l2-nav">
          <div
            class="l2-pill"
            :class="{ active: selectedL2 === null }"
            @click="$emit('update:selectedL2', null)"
          >
            {{ t('dataMarket.topConsole3') }}
          </div>
          <div
            v-for="child in currentL1Children"
            :key="child.id"
            class="l2-pill"
            :class="{ active: selectedL2 === child.id }"
            @click="$emit('update:selectedL2', child.id)"
          >
            {{ child.name }}
          </div>
        </div>
      </div>

      <div class="search-bar-row">
        <div class="search-input-wrapper">
          <span class="search-icon">
            <img src="/images/data-market/general/icon_search.png" alt="search" />
          </span>
          <input
            :value="searchQuery"
            type="text"
            :placeholder="dynamicSearchPlaceholder"
            class="search-input"
            @input="$emit('update:searchQuery', ($event.target as HTMLInputElement).value)"
          />
          <button
            v-if="searchQuery"
            class="clear-search-btn"
            @click="$emit('update:searchQuery', '')"
          >
            ✕
          </button>
        </div>
        <button class="btn-search-action">{{ t('dataMarket.topConsole4') }}</button>
      </div>
    </div>

    <div class="sort-tabs-container">
      <button
        v-for="tab in sortTabs"
        :key="tab"
        class="sort-tab"
        :class="{ active: selectedSort === tab }"
        @click="$emit('update:selectedSort', tab)"
      >
        {{ t(`dataMarket.${tab}`) }}
      </button>
    </div>
  </div>
</template>

<script setup lang="ts">
  import { computed } from 'vue'
  const { t } = useI18n()
  console.log(t)
  const props = defineProps<{
    categories: any[]
    selectedL1: string | null
    selectedL2: string | null
    searchQuery: string
    selectedSort: string
  }>()

  const emit = defineEmits([
    'update:selectedL1',
    'update:selectedL2',
    'update:searchQuery',
    'update:selectedSort',
  ])

  // 排序选项 (封装在组件内即可)
  // const sortTabs = ['综合排序', '热销推荐', '最新上架', '为您推荐', '最多播放']
  const sortTabs = ['topConsole5', 'topConsole6', 'topConsole7', 'topConsole8', 'topConsole9']

  // const sortTabs_en = [{{ t('dataMarket.topConsole1') }}]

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

  // 切换一级分类时，触发事件更新外部状态，同时清空二级分类
  const handleSelectL1 = (id: string | null) => {
    emit('update:selectedL1', id)
    emit('update:selectedL2', null)
  }

  // 内部计算：获取当前选中的一级分类下的所有二级分类
  const currentL1Children = computed(() => {
    if (!props.selectedL1) return []
    const l1 = props.categories.find((c: any) => c.id === props.selectedL1)
    return l1 ? l1.children : []
  })

  // 内部计算：智能联动的搜索占位符
  const dynamicSearchPlaceholder = computed(() => {
    if (props.selectedL1) {
      return `在 "${props.selectedL1}" 中搜索任务名称、ID或标签...`
    }
    return t('dataMarket.topConsole10')
  })
</script>

<style scoped>
  .filter-search-console {
    padding: 1.5rem;
    margin-bottom: 1rem;
    border-radius: 12px;
    background: #ffffff;
    box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
    border: 1px solid rgba(0, 0, 0, 0.01);
  }

  .l1-nav {
    display: flex;
    flex-wrap: wrap;
    gap: 1.6rem;
    border-bottom: 1px solid #f1f5f9;
    padding-bottom: 1rem;
    margin-bottom: 1rem;
  }

  .l1-item {
    font-size: 1rem;
    font-weight: 600;
    color: #64748b;
    cursor: pointer;
    padding-bottom: 0.2rem;
    position: relative;
    transition: all 0.2s;
    display: flex;
    align-items: center;
    gap: 6px;
  }

  .l1-item:hover {
    color: #9fc131;
  }
  .l1-item.active {
    color: #9fc131;
  }
  .l1-item.active::after {
    content: '';
    position: absolute;
    bottom: -1rem;
    left: 50%;
    transform: translateX(-50%);
    width: 60%;
    height: 3px;
    background-color: #9fc131;
    border-radius: 3px;
  }
  .l1-icon {
    display: flex;
    align-items: center;
    justify-content: center;
  }
  .l1-icon-mask {
    width: 18px;
    height: 18px;
    background-color: #64748b;
    -webkit-mask-size: contain;
    -webkit-mask-repeat: no-repeat;
    -webkit-mask-position: center;
    mask-size: contain;
    mask-repeat: no-repeat;
    mask-position: center;
    transition: background-color 0.2s;
  }
  .l1-item:hover .l1-icon-mask,
  .l1-item.active .l1-icon-mask {
    background-color: #9fc131;
  }

  .l2-nav-wrapper {
    display: flex;
    align-items: flex-start;
    gap: 1rem;
    margin-bottom: 1.5rem;
  }

  .l2-label {
    font-size: 0.9rem;
    color: #94a3b8;
    white-space: nowrap;
    padding-top: 0.4rem;
  }

  .l2-nav {
    display: flex;
    flex-wrap: wrap;
    gap: 0.5rem;
  }

  .l2-pill {
    font-size: 1rem;
    color: #475569;
    padding: 0.35rem 1rem;
    border-radius: 20px;
    cursor: pointer;
    background: transparent;
    transition: all 0.2s;
  }

  .l2-pill:hover {
    background: #f1f9f3;
  }
  .l2-pill.active {
    background: #f1f9f3;
    color: #9fc131;
    font-weight: 500;
  }

  .search-bar-row {
    display: flex;
    /* gap: 1rem; */
  }

  .search-input-wrapper {
    flex: 1;
    border-top-left-radius: 8px;
    border-bottom-left-radius: 8px;
    padding: 0.75rem 1rem;
    background: #f8fafc;
    border: 1px solid #e2e8f0;
    display: flex;
    align-items: center;
    transition: all 0.2s ease;
  }
  .search-input-wrapper:focus-within {
    background: #ffffff;
    border-color: #9fc131;
  }

  .search-icon {
    color: #94a3b8;
    margin-right: 0.6rem;
    display: flex;
    align-items: center;
  }
  .search-input {
    flex: 1;
    border: none;
    outline: none;
    font-size: 0.95rem;
    color: #1e293b;
    background: transparent;
  }
  .search-input::placeholder {
    color: #94a3b8;
  }
  .clear-search-btn {
    background: #f1f5f9;
    border: none;
    color: #64748b;
    width: 24px;
    height: 24px;
    border-radius: 50%;
    display: flex;
    align-items: center;
    justify-content: center;
    cursor: pointer;
    font-size: 0.8rem;
    transition: all 0.2s;
  }
  .clear-search-btn:hover {
    background: #e2e8f0;
    color: #1e293b;
  }

  .btn-search-action {
    background: #9fc131;
    color: #ffffff;
    border: none;
    border-top-right-radius: 8px;
    border-bottom-right-radius: 8px;
    padding: 0 2rem;
    font-size: 1rem;
    font-weight: 600;
    cursor: pointer;
    transition: opacity 0.2s;
  }
  .btn-search-action:hover {
    opacity: 0.9;
  }

  .sort-tabs-container {
    display: flex;
    gap: 0.5rem;
    margin-bottom: 1.5rem;
  }

  .sort-tab {
    background: #f8fafc;
    color: #64748b;
    border: none;
    padding: 0.6rem 1.25rem;
    border-radius: 8px;
    font-size: 0.95rem;
    font-weight: 500;
    cursor: pointer;
    transition: all 0.2s;
  }
  .sort-tab:hover {
    background: #e2e8f0;
    color: #1e293b;
  }
  .sort-tab.active {
    background: #1e293b;
    color: #ffffff;
  }
  @media (max-width: 768px) {
    .l1-nav {
      overflow-x: auto;
      flex-wrap: nowrap;
      -webkit-overflow-scrolling: touch;
      padding-bottom: 4px;
      scrollbar-width: none;
    }
    .l1-nav::-webkit-scrollbar {
      display: none;
    }
    .l1-item {
      flex-shrink: 0 !important;
      white-space: nowrap;
    }

    .l2-nav {
      gap: 8px;
    }
    .l2-item {
      font-size: 13px;
      padding: 4px 10px;
    }

    .filter-bar {
      flex-direction: column;
      align-items: stretch;
      gap: 12px;
    }

    .search-bar-row {
      display: flex;
      align-items: center;
      width: 100%;
    }

    .search-input-wrapper {
      flex: 1 1 auto;
      min-width: 0;
      display: flex;
      align-items: center;
    }

    .search-input {
      flex: 1;
      min-width: 0;
      width: 100%;
    }

    .btn-search-action {
      flex-shrink: 0;
      white-space: nowrap;
      height: 50px;
    }

    .sort-tabs {
      width: 100%;
      overflow-x: auto;
      flex-wrap: nowrap;
      -webkit-overflow-scrolling: touch;
      scrollbar-width: none;
    }
    .sort-tabs::-webkit-scrollbar {
      display: none;
    }
    .sort-tab-item {
      flex-shrink: 0;
      white-space: nowrap;
      font-size: 13px;
      padding: 6px 12px;
    }
  }
</style>
