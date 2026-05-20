<template>
  <aside class="right-sidebar">
    <div class="sidebar-sticky">
      <div class="rs-widget sidebar-trust-section">
        <h3 class="sidebar-section-title">
          <svg
            width="34"
            height="34"
            viewBox="0 0 24 24"
            fill="none"
            xmlns="http://www.w3.org/2000/svg"
            style="vertical-align: middle"
          >
            <path
              d="M7 15V12"
              stroke="#84cc16"
              stroke-width="2"
              stroke-linecap="round"
              stroke-linejoin="round"
            />
            <path
              d="M10 15V9"
              stroke="#84cc16"
              stroke-width="2"
              stroke-linecap="round"
              stroke-linejoin="round"
            />
            <path
              d="M13 15V11"
              stroke="#84cc16"
              stroke-width="2"
              stroke-linecap="round"
              stroke-linejoin="round"
            />
            <path
              d="M16 15V8"
              stroke="#84cc16"
              stroke-width="2"
              stroke-linecap="round"
              stroke-linejoin="round"
            />
            <path
              d="M19 15V10"
              stroke="#84cc16"
              stroke-width="2"
              stroke-linecap="round"
              stroke-linejoin="round"
            /></svg
          >数据概览
        </h3>
        <div class="trust-grid" :class="{ 'is-en': locale.includes('en') }">
          <div class="trust-item">
            <div class="trust-num">92</div>
            <div class="trust-sub">{{ t('dataMarket.sideBarData1') }}</div>
            <div class="trust-label">{{ t('dataMarket.sideBarData2') }}</div>
          </div>
          <div class="trust-item">
            <div class="trust-num">{{ t('dataMarket.sideBarData3') }}</div>
            <div class="trust-sub">{{ t('dataMarket.sideBarData4') }}</div>
            <div class="trust-label">{{ t('dataMarket.sideBarData5') }}</div>
          </div>
          <div class="trust-item">
            <div class="trust-num">37+</div>
            <div class="trust-sub">{{ t('dataMarket.sideBarData6') }}</div>
            <div class="trust-label">{{ t('dataMarket.sideBarData7') }}</div>
          </div>
          <div class="trust-item">
            <div class="trust-num">35+</div>
            <div class="trust-sub">{{ t('dataMarket.sideBarData8') }}</div>
            <div class="trust-label">{{ t('dataMarket.sideBarData9') }}</div>
          </div>
        </div>
      </div>
      <div class="rs-widget rs-alerts">
        <div class="rs-widget-header">
          <svg
            class="rs-icon text-blue"
            viewBox="0 0 24 24"
            fill="none"
            stroke="currentColor"
            stroke-width="2"
            stroke-linecap="round"
            stroke-linejoin="round"
          >
            <path d="M18 8A6 6 0 0 0 6 8c0 7-3 9-3 9h18s-3-2-3-9"></path>
            <path d="M13.73 21a2 2 0 0 1-3.46 0"></path>
          </svg>
          <h3>{{ t('dataMarket.sideBarData10') }}</h3>
        </div>
        <div class="rs-alert-list">
          <div class="rs-alert-item">
            <div class="rs-alert-title">{{ t('dataMarket.sideBarData11') }}</div>
            <div class="rs-alert-time">{{ t('dataMarket.sideBarData12') }}</div>
          </div>
          <div class="rs-alert-item">
            <div class="rs-alert-title">{{ t('dataMarket.sideBarData13') }}</div>
            <div class="rs-alert-time">{{ t('dataMarket.sideBarData14') }}</div>
          </div>
        </div>
        <!-- <button
              class="rs-btn-blue"
              :class="{ 'is-subscribed': isSubscribed }"
              @click="isSubscribed = !isSubscribed"
            >
              {{ isSubscribed ? '已订阅 ✓' : '订阅上新通知' }}
            </button> -->
      </div>
      <div class="rs-widget rs-trends">
        <h3 class="rs-widget-header">
          <svg
            class="rs-icon text-blue-primary"
            viewBox="0 0 24 24"
            fill="none"
            stroke="currentColor"
            stroke-width="2"
            stroke-linecap="round"
            stroke-linejoin="round"
          >
            <polyline points="22 12 18 12 15 21 9 3 6 12 2 12"></polyline>
          </svg>
          {{ t('dataMarket.sideBarData15') }}
        </h3>
        <div class="rs-trend-list">
          <!-- 柔性抓取：深绿色 #22C55E -->
          <div class="rs-trend-item">
            <div class="rs-trend-info">
              <span class="rs-trend-name">{{ t('dataMarket.sideBarData16') }}</span>
              <span class="rs-trend-val text-green">
                85
                <svg
                  class="rs-icon-sm"
                  viewBox="0 0 24 24"
                  fill="none"
                  stroke="currentColor"
                  stroke-width="2"
                  stroke-linecap="round"
                  stroke-linejoin="round"
                >
                  <line x1="7" y1="17" x2="17" y2="7"></line>
                  <polyline points="7 7 17 7 17 17"></polyline>
                </svg>
              </span>
            </div>
            <div class="rs-progress-bg">
              <div class="rs-progress-bar bg-green" style="width: 85%"></div>
            </div>
          </div>

          <!-- 双臂协调：亮绿色 #A3E635 -->
          <div class="rs-trend-item">
            <div class="rs-trend-info">
              <span class="rs-trend-name">{{ t('dataMarket.sideBarData17') }}</span>
              <span class="rs-trend-val text-light-green">
                72
                <svg
                  class="rs-icon-sm"
                  viewBox="0 0 24 24"
                  fill="none"
                  stroke="currentColor"
                  stroke-width="2"
                  stroke-linecap="round"
                  stroke-linejoin="round"
                >
                  <line x1="7" y1="17" x2="17" y2="7"></line>
                  <polyline points="7 7 17 7 17 17"></polyline>
                </svg>
              </span>
            </div>
            <div class="rs-progress-bg">
              <div class="rs-progress-bar bg-light-green" style="width: 72%"></div>
            </div>
          </div>

          <!-- 平动夹爪：蓝色 #3B82F6 -->
          <div class="rs-trend-item">
            <div class="rs-trend-info">
              <span class="rs-trend-name">{{ t('dataMarket.sideBarData18') }}</span>
              <span class="rs-trend-val text-blue">
                65
                <svg
                  class="rs-icon-sm"
                  viewBox="0 0 24 24"
                  fill="none"
                  stroke="currentColor"
                  stroke-width="2"
                  stroke-linecap="round"
                  stroke-linejoin="round"
                >
                  <line x1="5" y1="12" x2="19" y2="12"></line>
                </svg>
              </span>
            </div>
            <div class="rs-progress-bg">
              <div class="rs-progress-bar bg-blue" style="width: 65%"></div>
            </div>
          </div>
        </div>

        <!-- 洞察区域：浅蓝色背景 + 蓝色文字 -->
        <div class="rs-insight">
          <div class="insight-content">
            <span class="text-blue-primary font-medium">{{ t('dataMarket.sideBarData19') }}</span>
            {{ t('dataMarket.sideBarData20') }}
          </div>
        </div>
      </div>
      <a
        href="https://huggingface.co/datasets/LumosRobotics-FastUMIPro/example_data_fastumi_pro_raw"
        target="_blank"
        class="rs-widget hf-sidebar-card"
      >
        <div class="hf-top-bar"></div>

        <div class="hf-badge-new">
          <svg class="star-icon" viewBox="0 0 24 24" fill="currentColor">
            <polygon
              points="12 2 15.09 8.26 22 9.27 17 14.14 18.18 21.02 12 17.77 5.82 21.02 7 14.14 2 9.27 8.91 8.26 12 2"
            ></polygon>
          </svg>
          <span>{{ t('dataMarket.sideBarData21') }}</span>
        </div>

        <div class="hf-content">
          <h3 class="hf-title">
            {{ t('dataMarket.sideBarData22') }}<br />
            <span class="hf-gradient-text">{{ t('dataMarket.sideBarData23') }} </span
            >{{ t('dataMarket.sideBarData24') }}
          </h3>
          <p class="hf-desc">{{ t('dataMarket.sideBarData25') }}</p>
        </div>

        <div class="hf-action-btn">
          {{ t('dataMarket.sideBarData26') }}
          <svg
            class="external-link-icon"
            viewBox="0 0 24 24"
            fill="none"
            stroke="currentColor"
            stroke-width="2"
            stroke-linecap="round"
            stroke-linejoin="round"
          >
            <path d="M18 13v6a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V8a2 2 0 0 1 2-2h6"></path>
            <polyline points="15 3 21 3 21 9"></polyline>
            <line x1="10" y1="14" x2="21" y2="3"></line>
          </svg>
        </div>
      </a>
    </div>
  </aside>
</template>

<script setup lang="ts">
  const { t, locale } = useI18n()
</script>

<style scoped>
  /*  右侧边栏样式 */
  .right-sidebar {
    width: 288px;
    flex-shrink: 0;
    position: sticky;
    top: calc(70px + 2rem);
    max-height: calc(100vh - 100px);
    overflow-y: auto;
    scrollbar-width: none;
  }
  .sidebar-sticky {
    padding-bottom: 2rem;
  }
  @media (max-width: 1440px) {
    .right-sidebar {
      display: block;
      width: 288px;
    }
  }

  @media (max-width: 880px) {
    .right-sidebar {
      display: none;
    }
  }

  .rs-widget {
    border-radius: 0.75rem;
    padding: 1rem;
    margin-bottom: 0.75rem;
    @media (max-width: 1440px) {
      padding: 0.75rem;
    }
  }

  /* 提醒模块 */
  .rs-alerts {
    background-color: #eff6ff;
    box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
    border: 1px solid rgba(0, 0, 0, 0.07);
  }
  .rs-widget-header {
    display: flex;
    align-items: center;
    gap: 0.5rem;
    margin-bottom: 0.75rem;
  }
  .rs-widget-header h3 {
    margin: 0;
    font-weight: 700;
    font-size: 0.975rem;
    color: #1e3a8a;
    @media (max-width: 1440px) {
      font-size: 0.875rem;
    }
  }
  .rs-widget-header.text-white {
    color: white;
    margin-bottom: 1rem;
    @media (max-width: 1440px) {
      font-size: 0.875rem;
    }
  }
  .rs-icon {
    width: 1rem;
    height: 1rem;
  }
  .rs-icon-sm {
    width: 0.75rem;
    height: 0.75rem;
  }
  .text-blue {
    color: #2563eb;
  }
  .text-lime {
    color: #a3e635;
    font-size: 14px;
    @media (max-width: 1440px) {
      font-size: 13px;
    }
  }
  .text-lime-2 {
    color: #42c62a;
    font-size: 14px;
    @media (max-width: 1440px) {
      font-size: 13px;
    }
  }

  .rs-alert-list {
    display: flex;
    flex-direction: column;
    gap: 0.5rem;
  }
  .rs-alert-item {
    background-color: #ffffff;
    border-radius: 0.5rem;
    padding: 0.5rem;
    border: 1px solid #dbeafe;
  }
  .rs-alert-title {
    font-size: 0.9rem;
    font-weight: 500;
    color: #1e293b;
    margin-bottom: 0.25rem;
  }
  .rs-alert-time {
    font-size: 13px;
    color: #64748b;
  }
  .rs-btn-blue {
    width: 100%;
    margin-top: 0.75rem;
    padding: 0.5rem 0;
    background-color: #2563eb;
    color: white;
    border: none;
    border-radius: 0.5rem;
    font-size: 0.75rem;
    font-weight: 500;
    cursor: pointer;
    transition: background-color 0.2s;
  }
  .rs-btn-blue:hover {
    background-color: #1d4ed8;
  }
  .rs-btn-blue.is-subscribed {
    background-color: #9fc131;
    color: white;
  }

  /*  研究热度指数 容器样式  */
  .rs-trends {
    background: #ffffff;
    border-radius: 1rem;
    padding: 1.5rem;
    color: #1e293b;
    font-family:
      system-ui,
      -apple-system,
      sans-serif;
    box-shadow: 0 2px 8px rgba(0, 0, 0, 0.15);
    border: 1px solid rgba(0, 0, 0, 0.07);
  }

  /*  标题样式  */
  .rs-widget-header {
    display: flex;
    align-items: center;
    gap: 0.5rem;
    font-size: 1.1rem;
    font-weight: 600;
    margin: 0 0 1.25rem 0;
    color: #1e293b;
  }

  .rs-icon {
    width: 1.25rem;
    height: 1.25rem;
    color: #2563eb;
  }

  /*  列表与项样式  */
  .rs-trend-list {
    display: flex;
    flex-direction: column;
    gap: 1.25rem;
    margin-bottom: 1.5rem;
  }

  .rs-trend-info {
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: 0.4rem;
  }

  .rs-trend-name {
    font-size: 0.875rem;
    font-weight: 500;
    color: #1e293b;
  }

  .rs-trend-val {
    display: flex;
    align-items: center;
    gap: 0.25rem;
    font-size: 0.9rem;
    font-weight: 700;
    color: #1e293b;
  }

  .rs-icon-sm {
    width: 1rem;
    height: 1rem;
  }

  /*  进度条样式  */
  .rs-progress-bg {
    width: 100%;
    height: 6px;
    background: #f1f5f9;
    border-radius: 9999px;
    overflow: hidden;
  }

  .rs-progress-bar {
    height: 100%;
    border-radius: 9999px;
    transition: width 0.8s cubic-bezier(0.4, 0, 0.2, 1);
  }

  /* 进度条颜色 */
  .bg-green {
    background: #22c55e;
  }
  .bg-light-green {
    background: #a3e635;
  }
  .bg-blue {
    background: #3b82f6;
  }
  .text-green {
    color: #22c55e;
  }
  .text-blue {
    color: #3b82f6;
  }
  .text-light-green {
    color: #a3e635;
  }

  .rs-insight {
    background: #eff6ff;
    padding: 0.875rem 1rem;
    border-radius: 0.75rem;
    font-size: 0.8125rem;
    color: #1e293b;
    line-height: 1.6;
  }
  .insight-content {
    color: #2563eb;
  }
  /* 洞察标题的高亮色 */
  .text-blue-primary {
    color: #2563eb;
    font-weight: 600;
  }

  /* 数据概览  */
  .sidebar-trust-section {
    background: #ffffff;
    border-radius: 16px;
    padding: 24px;
    background: #ffffff;
    box-shadow: 0 2px 5px rgba(0, 0, 0, 0.1);
    border: 1px solid rgba(0, 0, 0, 0.07);
    overflow: hidden;
    overflow-wrap: break-word;
  }

  .sidebar-section-title {
    font-size: 1.1rem;
    font-weight: 700;
    color: #141414;
    margin: 0 0 1.25rem 0;
  }
  .sidebar-section-title svg {
    margin-left: -8px;
  }

  /* 2x2 网格排列 */
  .trust-grid {
    display: grid;
    grid-template-columns: repeat(2, 1fr);
    gap: 1.5rem 1.5rem;
  }

  .trust-item {
    display: flex;
    flex-direction: column;
    gap: 4px;
    overflow-wrap: break-word;
    word-wrap: break-word;
    hyphens: auto;
  }

  /* 品牌绿数字 */
  .trust-num {
    font-size: 1.5rem;
    font-weight: 800;
    color: #84cc16;
    line-height: 1.1;
    margin: 0;
  }

  /* 黑色副标题 */
  .trust-sub {
    font-size: 0.85rem;
    font-weight: 600;
    color: #000000;
    line-height: 1.4;
    margin: 0;
  }

  /* 灰色说明文字 */
  .trust-label {
    font-size: 0.75rem;
    color: #76808d;
    line-height: 1.5;
    margin: 0;
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
  }

  .trust-grid.is-en {
    grid-template-columns: 1fr;
    gap: 1rem;
  }

  .is-en .trust-item {
    overflow-wrap: break-word;
  }

  .is-en .trust-label {
    white-space: normal;
    overflow: visible;
    text-overflow: clip;
  }

  .is-en .trust-sub {
    font-size: 0.95rem;
  }

  /* ================= Hugging Face 侧边栏卡片 ================= */
  .hf-sidebar-card {
    display: block; /* a 标签转块级 */
    text-decoration: none;
    background: linear-gradient(180deg, #f8fdf0 0%, #ffffff 100%);
    border: 1px solid #dcfce7; /* 浅绿色边框 */
    border-radius: 1rem;
    position: relative;
    overflow: hidden;
    padding: 1.5rem 1.25rem;
    transition: all 0.3s ease;
    box-shadow: 0 4px 12px rgba(132, 204, 22, 0.05);
  }

  .hf-sidebar-card:hover {
    transform: translateY(-3px);
    box-shadow: 0 8px 20px rgba(132, 204, 22, 0.12);
    border-color: #bbf7d0;
  }

  /* 顶部 4px 主题绿至亮黄色的渐变装饰条 */
  .hf-top-bar {
    position: absolute;
    top: 0;
    left: 0;
    right: 0;
    height: 4px;
    background: linear-gradient(90deg, #84cc16 0%, #ffd21e 100%);
  }

  /* NEW 状态徽标 */
  .hf-badge-new {
    display: inline-flex;
    align-items: center;
    gap: 4px;
    background: #ecfccb; /* 浅绿底色 */
    color: #65a30d; /* 主题绿文字 */
    padding: 3px 10px;
    border-radius: 12px;
    font-size: 0.75rem;
    font-weight: 800;
    margin-bottom: 1rem;
    letter-spacing: 0.5px;
  }
  .star-icon {
    width: 12px;
    height: 12px;
  }

  /* 核心文案 */
  .hf-title {
    font-size: 1.05rem;
    color: #1e293b;
    font-weight: 600;
    line-height: 1.4;
    margin: 0 0 0.5rem 0;
  }

  .hf-gradient-text {
    display: inline-block;
    margin-top: 4px;
    background: linear-gradient(90deg, #65a30d 0%, #eab308 100%); /* 绿黄渐变 */
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    font-size: 1.35rem; /* 放大 */
    font-weight: 900; /* 加粗 */
    letter-spacing: -0.5px;
  }

  .hf-desc {
    font-size: 0.8rem;
    color: #94a3b8; /* 灰色小字 */
    margin: 0 0 1.25rem 0;
  }

  /* 底部交互按钮 */
  .hf-action-btn {
    background: #ffd21e; /* HF 代表色亮黄 */
    color: #1a1a1a;
    font-weight: 700;
    font-size: 0.95rem;
    padding: 0.7rem 0;
    border-radius: 8px;
    display: flex;
    align-items: center;
    justify-content: center;
    gap: 6px;
    transition: background 0.2s;
    width: 100%;
  }

  .external-link-icon {
    width: 14px;
    height: 14px;
    stroke-width: 2.5;
  }

  /* Hover 时背景微调变暗 */
  .hf-sidebar-card:hover .hf-action-btn {
    background: #e6bd1b;
  }
</style>
