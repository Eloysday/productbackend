<template>
  <div class="floating-contact-wrapper">
    <div v-if="isContactPanelOpen" class="contact-mask" @click="isContactPanelOpen = false"></div>

    <transition name="slide-fade">
      <div v-if="isContactPanelOpen" class="contact-panel">
        <div class="panel-header">
          <h3>{{ t('floatingContact.innerTitle') }}</h3>
          <button class="close-btn" @click="isContactPanelOpen = false">✕</button>
        </div>
        <div class="panel-body">
          <p class="panel-desc">{{ t('floatingContact.innerDesc') }}</p>

          <div class="qr-code-box" @mouseenter="trackQrCode">
            <img src="/images/data-market/wecom-sale-qr.jpeg" alt="企业微信二维码" />
            <span>{{ t('dataMarket.qrcodeDesc') }}</span>
          </div>

          <div class="contact-info">
            <div class="info-row">
              <span class="label">{{ t('floatingContact.emailLabel') }}</span>
              <span class="value">data@lumosbot.tech</span>
              <button class="btn-copy" @click="copyText('xxx@lumos.com', '邮箱')">
                {{ t('floatingContact.emailBtn') }}
              </button>
            </div>
            <!-- <div class="info-row">
              <span class="label">电话：</span>
              <span class="value">+86 123-456-789</span>
              <button class="btn-copy" @click="copyText('+86 123-456-789', '电话')">复制</button>
            </div> -->
          </div>
        </div>
      </div>
    </transition>

    <button
      class="btn-floating"
      :class="{ 'is-active': isContactPanelOpen }"
      @click="toggleContactPanel"
    >
      <span class="floating-text-mb">👋</span>
      <span class="floating-text">{{ t('floatingContact.outterText') }}</span>
    </button>
  </div>
</template>

<script setup lang="ts">
  const { t } = useI18n()
  const isContactPanelOpen = ref(false)

  const toggleContactPanel = () => {
    isContactPanelOpen.value = !isContactPanelOpen.value
    if (isContactPanelOpen.value) {
      console.log('埋点Track: 售前咨询按钮被点击')
      try {
        LA?.track('event1')
      } catch (error) {
        console.error('LA.track 失败:', error)
      }
    }
  }

  const trackQrCode = () => {
    console.log('埋点Track: 二维码展开')
    try {
      LA?.track('event2')
    } catch (error) {
      console.error('LA.track 失败:', error)
    }
  }

  const copyText = async (text: string, type: string) => {
    console.log(type)
    try {
      console.log('埋点Track: 联系方式被复制')
      await navigator.clipboard.writeText(text)
      try {
        LA?.track('event3')
      } catch (error) {
        console.error('LA.track 失败:', error)
      }
    } catch (err) {
      console.error('复制失败', err)
    }
  }
</script>

<style scoped>
  .floating-contact-wrapper {
    position: fixed;
    bottom: 1rem;
    right: 24px;
    z-index: 999;
    display: flex;
    flex-direction: column;
    align-items: flex-end;
  }

  /* 透明遮罩，用于点击外部关闭 */
  .contact-mask {
    position: fixed;
    inset: 0;
    z-index: -1;
  }
  /* 悬浮按钮 */
  .btn-floating {
    display: flex;
    align-items: center;
    gap: 0.5rem;
    background: #9fc131;
    color: white;
    border: none;
    border-radius: 30px;
    padding: 0.7rem 1rem;
    font-size: 1rem;
    font-weight: 600;
    cursor: pointer;
    box-shadow: 0 4px 15px rgba(159, 193, 49, 0.4);
    transition: all 0.3s cubic-bezier(0.25, 0.8, 0.25, 1);
  }
  .btn-floating:hover {
    transform: translateY(-2px);
    box-shadow: 0 6px 20px rgba(159, 193, 49, 0.5);
  }
  .btn-floating.is-active {
    background: #85a224;
    transform: scale(0.95);
  }

  /* 展开的面板 */
  .contact-panel {
    background: #ffffff;
    border-radius: 16px;
    box-shadow: 0 10px 30px rgba(0, 0, 0, 0.15);
    width: 340px;
    margin-bottom: 1rem;
    overflow: hidden;
    border: 1px solid #e2e8f0;
    transform-origin: bottom right;
  }
  .panel-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    padding: 1rem 1.2rem;
    background: #f5f5f5;
    border-bottom: 1px solid #e2e8f0;
  }
  .panel-header h3 {
    margin: 0;
    font-size: 1.05rem;
    color: #1e293b;
    font-weight: 700;
  }
  .close-btn {
    background: none;
    border: none;
    font-size: 1.2rem;
    color: #94a3b8;
    cursor: pointer;
  }
  .panel-body {
    padding: 1.2rem;
  }
  .panel-desc {
    font-size: 0.85rem;
    color: #64748b;
    margin-bottom: 1rem;
    line-height: 1.4;
  }

  /* 二维码区域 */
  .qr-code-box {
    display: flex;
    flex-direction: column;
    align-items: center;
    background: #f5f5f5;
    padding: 1rem;
    border-radius: 8px;
    margin-bottom: 1.2rem;
  }
  .qr-code-box img {
    width: 150px;
    height: 150px;
    object-fit: cover;
    margin-bottom: 0.5rem;
    border-radius: 4px;
    background: white;
  }
  .qr-code-box span {
    font-size: 0.8rem;
    color: #475569;
    font-weight: 500;
  }

  /* 文本信息与复制按钮 */
  .info-row {
    display: flex;
    align-items: center;
    margin-bottom: 0.8rem;
    font-size: 0.9rem;
  }
  .info-row:last-child {
    margin-bottom: 0;
  }
  .info-row .label {
    color: #64748b;
    width: 45px;
  }
  .info-row .value {
    color: #1e293b;
    font-weight: 600;
    flex: 1;
  }
  .btn-copy {
    background: #f1f5f9;
    border: 1px solid #cbd5e1;
    border-radius: 4px;
    padding: 2px 8px;
    font-size: 0.75rem;
    color: #475569;
    cursor: pointer;
    transition: all 0.2s;
  }
  .btn-copy:hover {
    background: #e2e8f0;
    color: #9fc131;
    border-color: #9fc131;
  }

  .slide-fade-enter-active,
  .slide-fade-leave-active {
    transition: all 0.3s cubic-bezier(0.25, 0.8, 0.25, 1);
  }
  .slide-fade-enter-from,
  .slide-fade-leave-to {
    opacity: 0;
    transform: translateY(20px) scale(0.95);
  }

  .floating-text-mb {
    display: none;
  }
  @media (max-width: 1440px) {
    .btn-floating {
      padding: 0.6rem 1rem;
      font-size: 0.85rem;
    }
  }

  /* 移动端适配 (变成底部上滑面板)  */
  @media (max-width: 768px) {
    .floating-contact-wrapper {
      bottom: 1rem;
      right: 16px;
    }
    .btn-floating {
      padding: 0.75rem; /* 手机端变成纯圆形大按钮 */
      border-radius: 50%;
    }
    .floating-text {
      display: none;
    }
    .floating-text-mb {
      display: contents;
    }
    .contact-mask {
      background: rgba(0, 0, 0, 0.5);
      z-index: 1000;
    }
    .contact-panel {
      position: fixed;
      bottom: 0;
      left: 0;
      right: 0;
      width: 100%;
      margin: 0;
      border-radius: 20px 20px 0 0;
      z-index: 1001;
    }

    .slide-fade-enter-from,
    .slide-fade-leave-to {
      transform: translateY(100%);
    }
  }
</style>
