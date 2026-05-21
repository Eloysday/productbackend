<template>
  <div class="market-layout">
    <div class="sticky-header-wrapper">
      <!-- 4/23 需求改到左侧sidebar -->
      <!-- <div class="hf-banner">
        <div class="hf-bg-svg">
          <svg viewBox="0 0 100 100" preserveAspectRatio="none">
            <path d="M0,50 Q25,30 50,50 T100,50 L100,100 L0,100 Z" fill="#FFD21E" />
          </svg>
        </div>
        <div class="hf-content">
          <div class="hf-left">
            <div class="hf-badge">
              <svg class="hf-icon-float" fill="currentColor" viewBox="0 0 24 24">
                <path
                  d="M12 2C6.48 2 2 6.48 2 12s4.48 10 10 10 10-4.48 10-10S17.52 2 12 2zm-2 15l-5-5 1.41-1.41L10 14.17l7.59-7.59L19 8l-9 9z"
                />
              </svg>
              <span>NEW</span>
            </div>
            <p class="hf-text-main">
              开源数据集请至 Hugging Face 🤗 获取
              <span class="hf-text-sub"> | 全球开发者社区实时同步更新</span>
            </p>
          </div>

          <a
            href="https://huggingface.co/datasets/LumosRobotics-FastUMIPro/example_data_fastumi_pro_raw"
            target="_blank"
            class="hf-btn"
          >
            <span>立即访问</span>
            <svg class="hf-btn-icon" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path
                stroke-linecap="round"
                stroke-linejoin="round"
                stroke-width="2"
                d="M10 6H6a2 2 0 00-2 2v10a2 2 0 002 2h10a2 2 0 002-2v-4M14 4h6m0 0v6m0-6L10 14"
              />
            </svg>
          </a>
        </div>
      </div> -->
      <header class="market-header">
        <div class="header-content">
          <div class="header-left">
            <a to="/data-market" class="logo">
              <span class="icon-placeholder"
                ><img src="/images/data-market/general/logo-black.png" alt="lumos logo"
              /></span>
            </a>
          </div>

          <div class="header-center">
            <span class="site-title"> {{ t('dataMarket.title') }}</span>
            <!-- <span class="site-title">Lumos UMI 数据商城</span> -->
          </div>

          <div class="header-right">
            <!-- <LanguageSwitcher /> -->
            <button class="cart-btn" @click="toggleCart">
              <span class="cart-icon"
                ><img src="/images/data-market/general/cart.png" alt="cart_icon"
              /></span>
              <span class="cart-text">{{ t('dataMarket.cartList') }}</span>
              <span v-if="cartCount > 0" class="cart-badge">{{ cartCount }}</span>
            </button>
          </div>
        </div>
      </header>
    </div>
    <main class="market-main">
      <slot />
    </main>
    <FloatingContact />
  </div>
</template>
<script setup lang="ts">
  import { computed } from 'vue'
  const { t } = useI18n()

  // 共享购物车全局状态
  const cart = useState<any[]>('market-cart', () => [])
  const isCartOpen = useState('isCartOpen', () => false)

  // 动态计算角标数量
  const cartCount = computed(() => cart.value.length)

  // 触发打开侧边栏
  const toggleCart = () => {
    // 触发点击事件测试
    try {
      LA?.track('event4')
    } catch (error) {
      console.error('LA.track 失败:', error)
    }
    isCartOpen.value = true
  }
</script>

<style scoped>
  .market-layout {
    display: flex;
    flex-direction: column;
    min-height: 100vh;
    background-color: #f7f9fc;
  }
  .sticky-header-wrapper {
    position: sticky;
    top: 0;
    z-index: 100;
    display: flex;
    flex-direction: column;
    width: 100%;
  }
  /* Hugging Face Banner 专属样式 */
  /* .hf-banner {
    background-color: #0b0f19;
    color: white;
    padding: 0.75rem 1.75rem;
    position: relative;
    overflow: hidden;
  }
  .hf-bg-svg {
    position: absolute;
    inset: 0;
    opacity: 0.1;
  }
  .hf-bg-svg svg {
    width: 100%;
    height: 100%;
  }
  .hf-content {
    max-width: 1400px;
    margin: 0 auto;
    display: flex;
    align-items: center;
    justify-content: space-between;
    position: relative;
    z-index: 10;
  }
  .hf-left {
    display: flex;
    align-items: center;
    gap: 1rem;
  }
  .hf-badge {
    display: flex;
    align-items: center;
    gap: 0.5rem;
    background: rgba(255, 255, 255, 0.1);
    backdrop-filter: blur(4px);
    border-radius: 9999px;
    padding: 0.375rem 1rem;
    border: 1px solid rgba(250, 204, 21, 0.3);
  }
  .hf-icon-float {
    width: 1.25rem;
    height: 1.25rem;
    color: #ffd21e;
    animation: float 2s ease-in-out infinite;
  }
  .hf-badge span {
    font-size: 0.875rem;
    font-weight: 600;
    color: #ffd21e;
    letter-spacing: 1px;
  }
  .hf-text-main {
    font-size: 1rem;
    font-weight: 500;
    margin: 0;
    display: flex;
    align-items: center;
  }
  .hf-text-sub {
    color: #9ca3af;
    margin-left: 0.5rem;
  }
  .hf-btn {
    display: flex;
    align-items: center;
    gap: 0.5rem;
    background: linear-gradient(135deg, #ffd21e 0%, #ff9d00 100%);
    color: #000;
    font-weight: 700;
    padding: 0.5rem 1.25rem;
    border-radius: 9999px;
    text-decoration: none;
    transition: all 0.3s ease;
    animation: pulse-border 2s infinite;
  }
  .hf-btn:hover {
    transform: scale(1.05);
    box-shadow: 0 10px 15px -3px rgba(0, 0, 0, 0.1);
  }
  .hf-btn-icon {
    width: 1rem;
    height: 1rem;
    transition: transform 0.3s;
  }
  .hf-btn:hover .hf-btn-icon {
    transform: translateX(4px);
  } */

  /* 动画关键帧 */
  @keyframes pulse-border {
    0%,
    100% {
      box-shadow: 0 0 0 0 rgba(255, 210, 30, 0.4);
    }
    50% {
      box-shadow: 0 0 0 8px rgba(255, 210, 30, 0);
    }
  }
  @keyframes float {
    0%,
    100% {
      transform: translateY(0px);
    }
    50% {
      transform: translateY(-4px);
    }
  }
  .market-header {
    /* position: sticky;
    top: 0;
    z-index: 100; */
    background: #ffffff;
    backdrop-filter: blur(12px);
    border-bottom: 1px solid #e2e8f0;
    box-shadow: 0 3px 3px 0 rgba(0, 0, 0, 0.05);
    padding: 0rem 1.75rem;
  }

  .header-content {
    max-width: 1400px;
    margin: 0 auto;
    padding: 0;
    height: 70px;
    display: flex;
    justify-content: space-between;
    align-items: center;
    position: relative;
  }

  /* 左侧 Logo */
  .header-left {
    display: flex;
    align-items: center;
  }
  .logo {
    display: flex;
    align-items: center;
    gap: 0.5rem;
  }
  .icon-placeholder {
    display: inline-block;
    padding-top: 5px;
  }

  /* 中间标题 */
  .header-center {
    position: absolute;
    left: 50%;
    transform: translateX(-50%);
    font-size: 1.25rem;
    font-weight: 600;
    color: #1a1a1a;
    letter-spacing: 0.7px;
  }

  /* 右侧购物车 */
  .header-right {
    display: flex;
    align-items: center;
    gap: 1.2rem;
  }
  .cart-text {
    color: #1a1a1a;
    font-size: 1rem;
  }
  .cart-btn {
    background: #9fc131;
    border: none;
    border-radius: 20px;
    padding: 0.5rem 1.3rem;
    color: #ffffff;
    font-weight: 600;
    display: flex;
    align-items: center;
    gap: 0.5rem;
    cursor: pointer;
    transition: all 0.2s;
    position: relative;
    box-shadow: 0 4px 10px rgba(134, 192, 34, 0.2);
  }
  .cart-btn:hover {
    background: #85a224;
    transform: translateY(-1px);
  }
  .cart-badge {
    background: #ef4444;
    color: white;
    font-size: 0.75rem;
    font-weight: bold;
    padding: 2px 6px;
    border-radius: 10px;
    position: absolute;
    top: -6px;
    right: -6px;
    border: 2px solid #ffffff;
  }

  @media (max-width: 768px) {
    /* .hf-banner {
      padding: 1.1rem 1rem;
    }
    .hf-badge,
    .hf-text-sub {
      display: none; 
    }
    .hf-left {
      gap: 0;
    }
    .hf-text-main {
      font-size: 0.85rem;
    }
    .hf-btn {
      padding: 0.4rem 0.8rem;
      font-size: 0.85rem;
    }
    .hf-btn-icon {
      width: 0.9rem;
      height: 0.9rem;
    } */
    .market-header {
      padding: 0rem 1rem;
    }
    .logo img {
      width: 110px;
    }
    .header-center {
      display: none;
      /* display: flex; */
      /* justify-content: space-between; */
      /* font-size: 13px; */
      /* margin-left: 10px; */
      /* width: 200px; */
    }

    .cart-text {
      display: none;
    }

    .cart-btn {
      padding: 0.5rem 0.55rem;
    }

    .cart-icon img {
      width: 22px;
      height: 22px;
      display: block;
    }
  }
</style>
