<script setup lang="ts">
  import { ref, onMounted, onUnmounted } from 'vue'

  // Figma 素材 可替换我们的视频
  const slides = [
    {
      id: 1,
      image:
        'https://images.unsplash.com/photo-1575388902449-6bca946ad549?crop=entropy&cs=tinysrgb&fit=max&fm=jpg&q=80&w=1920',
      title: 'Next-Gen Data Architecture',
      subtitle: 'Experience the future of hardware and software integration.',
    },
    {
      id: 2,
      image:
        'https://images.unsplash.com/photo-1689692784625-1ce82784a25a?crop=entropy&cs=tinysrgb&fit=max&fm=jpg&q=80&w=1920',
      title: 'Scalable Infrastructure',
      subtitle: "Powering the world's most demanding AI applications.",
    },
    {
      id: 3,
      image:
        'https://images.unsplash.com/photo-1685871286419-58e4fc0de8e1?crop=entropy&cs=tinysrgb&fit=max&fm=jpg&q=80&w=1920',
      title: 'Real-time Analytics',
      subtitle: 'Visualizing complex data streams in milliseconds.',
    },
  ]

  // 状态
  const currentSlideIndex = ref(0)
  let timer: NodeJS.Timeout | null = null

  // 切换
  const nextSlide = () => {
    currentSlideIndex.value = (currentSlideIndex.value + 1) % slides.length
  }

  const goToSlide = (index: number) => {
    currentSlideIndex.value = index
    resetTimer()
  }

  // 自动播放
  const startTimer = () => {
    timer = setInterval(nextSlide, 5000)
  }

  const resetTimer = () => {
    if (timer) clearInterval(timer)
    startTimer()
  }

  onMounted(() => {
    startTimer()
  })

  onUnmounted(() => {
    if (timer) clearInterval(timer)
  })
</script>

<template>
  <section class="hero-container">
    <div class="slider-wrapper">
      <TransitionGroup name="fade">
        <div
          v-for="(slide, index) in slides"
          v-show="currentSlideIndex === index"
          :key="slide.id"
          class="slide-item"
        >
          <div class="slide-bg" :style="{ backgroundImage: `url(${slide.image})` }"></div>
          <div class="overlay-multiply"></div>
          <div class="overlay-gradient"></div>

          <div class="content-wrapper">
            <h1 class="hero-title enter-animation delay-1">{{ slide.title }}</h1>
            <p class="hero-subtitle enter-animation delay-2">{{ slide.subtitle }}</p>
            <div class="hero-actions enter-animation delay-3">
              <button class="btn-viewdemo">
                View Demo
                <svg
                  xmlns="http://www.w3.org/2000/svg"
                  width="20"
                  height="20"
                  viewBox="0 0 24 24"
                  fill="none"
                  stroke="currentColor"
                  stroke-width="2"
                  stroke-linecap="round"
                  stroke-linejoin="round"
                >
                  <path d="m9 18 6-6-6-6" />
                </svg>
              </button>
            </div>
          </div>
        </div>
      </TransitionGroup>
    </div>

    <div class="dots-container">
      <button
        v-for="(slide, index) in slides"
        :key="'dot-' + slide.id"
        :class="['dot', { active: currentSlideIndex === index }]"
        @click="goToSlide(index)"
      ></button>
    </div>
  </section>
</template>

<style scoped>
  .hero-container {
    position: relative;
    width: 100%;
    height: 100vh;
    background-color: #1b1b1b;
    overflow: hidden;
    margin-top: -80px;
  }

  .slider-wrapper {
    position: relative;
    width: 100%;
    height: 100%;
  }

  .slide-item {
    position: absolute;
    inset: 0;
    width: 100%;
    height: 100%;
  }

  /* 背景图样式 */
  .slide-bg {
    position: absolute;
    inset: 0;
    background-size: cover;
    background-position: center;
    filter: grayscale(100%);
    transform: scale(1.05);
  }

  .overlay-multiply {
    position: absolute;
    inset: 0;
    background-color: rgba(27, 27, 27, 0.7);
    mix-blend-mode: multiply;
  }

  .overlay-gradient {
    position: absolute;
    inset: 0;
    background: linear-gradient(to top, #1b1b1b 0%, transparent 50%, #1b1b1b 100%);
  }

  .content-wrapper {
    position: relative;
    z-index: 10;
    height: 100%;
    display: flex;
    flex-direction: column;
    justify-content: center;
    align-items: center;
    text-align: center;
    max-width: 1200px;
    margin: 0 auto;
    padding: 0 1.5rem;
  }

  .hero-title {
    font-size: 3rem;
    font-weight: 700;
    color: white;
    margin-bottom: 1.5rem;
    line-height: 1.1;
    letter-spacing: -0.02em;
  }

  .hero-subtitle {
    font-size: 1.25rem;
    color: #d1d5db;
    margin-bottom: 2.5rem;
    max-width: 48rem;
    font-weight: 300;
  }

  @media (min-width: 768px) {
    .hero-title {
      font-size: 4.5rem;
    }
    .hero-subtitle {
      font-size: 1.5rem;
    }
  }

  .btn-viewdemo {
    display: inline-flex;
    align-items: center;
    gap: 0.5rem;
    background-color: #86c022;
    color: black;
    padding: 1rem 2rem;
    font-size: 1.125rem;
    font-weight: 600;
    border-radius: 4px;
    border: none;
    cursor: pointer;
    transition: all 0.3s;
  }

  .btn-viewdemo:hover {
    background-color: #f3f4f6;
    transform: translateY(-2px);
  }

  /* 底部指示点 */
  .dots-container {
    position: absolute;
    bottom: 8rem;
    left: 0;
    right: 0;
    display: flex;
    justify-content: center;
    gap: 0.75rem;
    z-index: 20;
  }

  .dot {
    width: 0.75rem;
    height: 0.75rem;
    border-radius: 50%;
    background-color: rgba(255, 255, 255, 0.2);
    border: none;
    cursor: pointer;
    transition: background-color 0.3s;
  }

  .dot:hover {
    background-color: #86c022;
  }

  .dot.active {
    background-color: white;
    transform: scale(1.2);
  }

  .enter-animation {
    opacity: 0;
    transform: translateY(30px);
    animation: fadeInUp 0.5s cubic-bezier(0.7, 0, 0.3, 1) forwards;
  }

  .delay-1 {
    animation-delay: 0.1s;
  }
  .delay-2 {
    animation-delay: 0.2s;
  }
  .delay-3 {
    animation-delay: 0.3s;
  }

  @keyframes fadeInUp {
    to {
      opacity: 1;
      transform: translateY(0);
    }
  }

  .fade-enter-active,
  .fade-leave-active {
    transition: opacity 1s ease;
  }

  .fade-enter-from,
  .fade-leave-to {
    opacity: 0;
  }
</style>
