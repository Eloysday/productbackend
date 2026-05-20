<template>
  <Transition name="fade">
    <button v-show="isVisible" class="back-to-top-btn" aria-label="回到顶部" @click="scrollToTop">
      <svg
        viewBox="0 0 24 24"
        fill="none"
        stroke="currentColor"
        stroke-width="2.5"
        stroke-linecap="round"
        stroke-linejoin="round"
        class="arrow-icon"
      >
        <line x1="12" y1="19" x2="12" y2="5"></line>
        <polyline points="5 12 12 5 19 12"></polyline>
      </svg>
    </button>
  </Transition>
</template>

<script setup lang="ts">
  import { ref, onMounted, onUnmounted } from 'vue'

  const isVisible = ref(false)

  // 监听滚动事件：向下滚动超过 400px 时显示按钮
  const handleScroll = () => {
    isVisible.value = window.scrollY > 400
  }

  // 平滑滚动到顶部
  const scrollToTop = () => {
    window.scrollTo({
      top: 0,
      behavior: 'smooth',
    })
  }

  onMounted(() => {
    window.addEventListener('scroll', handleScroll)
  })

  onUnmounted(() => {
    window.removeEventListener('scroll', handleScroll)
  })
</script>

<style scoped>
  /* 悬浮按钮基础样式 */
  .back-to-top-btn {
    position: fixed;
    bottom: 1rem;
    right: 1rem;
    /* left: 280px; */
    z-index: 19999;
    width: 50px;
    height: 50px;
    background-color: #ffffff;
    color: #9fc131;
    border: 1px solid #9fc131;
    border-radius: 50%;
    display: flex;
    align-items: center;
    justify-content: center;
    cursor: pointer;
    box-shadow: 0 4px 15px rgba(0, 0, 0, 0.2);
    transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
  }

  /* 悬浮效果：变色并微微上浮 */
  .back-to-top-btn:hover {
    background-color: #ffffff;
    color: #7c9726;
    border-color: #7c9726;
    transform: translateY(-7px);
    box-shadow: 0 8px 25px rgba(130, 157, 40, 0.25);
  }

  .arrow-icon {
    width: 22px;
    height: 22px;
    transition: transform 0.3s ease;
  }

  .back-to-top-btn:hover .arrow-icon {
    transform: translateY(-2px);
  }

  .fade-enter-active,
  .fade-leave-active {
    transition:
      opacity 0.3s ease,
      transform 0.3s ease;
  }

  .fade-enter-from,
  .fade-leave-to {
    opacity: 0;
    transform: translateY(20px);
  }

  /* 移动端适配 */
  @media (max-width: 768px) {
    .back-to-top-btn {
      /* display: none; */
      bottom: 1.5rem;
      left: 1.5rem;
      width: 42px;
      height: 42px;
    }
    .arrow-icon {
      width: 18px;
      height: 18px;
    }
  }
</style>
