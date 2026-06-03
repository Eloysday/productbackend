<template>
  <div v-if="visible" class="detail-modal-overlay" @click="closeModal">
    <div class="detail-modal-content" @click.stop>
      <div class="modal-header-sticky">
        <div class="header-left">
          <h2>数据商品详情</h2>
          <span class="badge-official">官方认证</span>
        </div>
        <button class="close-btn" @click="closeModal">✕</button>
      </div>

      <div class="modal-body-scroll">
        <div class="video-section group">
          <video
            ref="videoRef"
            :src="getVideoUrl(task?.sku, task?.videoKey)"
            :poster="resolveImageUrl(task?.image ?? '')"
            :controls="isPlaying || isSeeking"
            muted
            preload="metadata"
            class="task-video"
            @play="onPlay"
            @pause="onPause"
            @seeking="onSeeking"
            @seeked="onSeeked"
            @loadedmetadata="handleMetadataLoaded"
          >
            您的浏览器不支持视频播放。
          </video>

          <div
            class="play-mask"
            :class="{ 'is-hidden': isPlaying || isSeeking }"
            @click="togglePlay"
          >
            <button class="play-btn-large">
              <svg
                viewBox="0 0 24 24"
                fill="none"
                stroke="currentColor"
                stroke-width="2"
                stroke-linecap="round"
                stroke-linejoin="round"
                class="play-icon-svg"
              >
                <polygon points="5 3 19 12 5 21 5 3"></polygon>
              </svg>
            </button>
          </div>

          <div class="video-overlays" :class="{ 'is-hidden': isPlaying || isSeeking }">
            <div class="overlay-left">
              <span class="badge-demo">DEMO</span>
              <span class="demo-text">完整操作演示 ({{ formattedDuration }})</span>
            </div>
            <div class="overlay-right">
              <span class="view-count">
                <svg
                  viewBox="0 0 24 24"
                  fill="none"
                  stroke="currentColor"
                  stroke-width="2"
                  class="icon-sm"
                >
                  <path d="M1 12s4-8 11-8 11 8 11 8-4 8-11 8-11-8-11-8z"></path>
                  <circle cx="12" cy="12" r="3"></circle>
                </svg>
                {{ realViewCount.toLocaleString('en-US') }} 次观看
              </span>
            </div>
          </div>
        </div>

        <div class="details-grid">
          <div class="main-details-col">
            <div class="title-row">
              <h1 class="task-title">{{ task?.name }}</h1>
            </div>

            <div class="info-card">
              <h3 class="card-title">
                <svg
                  xmlns="http://www.w3.org/2000/svg"
                  width="24"
                  height="24"
                  viewBox="0 0 24 24"
                  fill="none"
                  stroke="currentColor"
                  stroke-width="2"
                  stroke-linecap="round"
                  stroke-linejoin="round"
                  class="icon-md text-lime"
                >
                  <line x1="10" x2="21" y1="6" y2="6" />
                  <line x1="10" x2="21" y1="12" y2="12" />
                  <line x1="10" x2="21" y1="18" y2="18" />
                  <path d="M4 6h1v4" />
                  <path d="M4 10h2" />
                  <path d="M6 18H4c0-1 2-2 2-3s-1-1.5-2-1" />
                </svg>
                标准操作步骤分解
              </h3>
              <div class="steps-list">
                <template v-if="formattedDescSteps.length > 0">
                  <div v-for="(step, idx) in formattedDescSteps" :key="idx" class="demo-step">
                    <div class="step-title-wrapper">
                      <span class="step-dot"></span>
                      <div class="step-title">步骤 {{ idx + 1 }}: {{ step.title || '操作' }}</div>
                    </div>
                    <div class="step-desc">{{ step.desc }}</div>
                  </div>
                </template>
                <div v-else class="empty-desc">暂无详细动作描述</div>
              </div>
            </div>

            <div class="info-card">
              <h3 class="card-title">技术规格</h3>
              <div class="specs-grid">
                <div class="spec-item">
                  <span class="spec-label">采集设备</span><span class="spec-val">FastUMI Pro</span>
                </div>
                <div class="spec-item">
                  <span class="spec-label">夹爪类型</span
                  ><span class="spec-val">{{ getGripperType(task.tags?.gripperType ?? []) }}</span>
                </div>
                <div class="spec-item">
                  <span class="spec-label">单双臂型</span
                  ><span class="spec-val">{{ getHandType(task.tags?.acquisitionUnit ?? []) }}</span>
                </div>
                <div class="spec-item">
                  <span class="spec-label">采样频率</span
                  ><span class="spec-val">60 Hz 采样频率</span>
                </div>
                <div class="spec-item">
                  <span class="spec-label">硬件详情</span
                  ><span class="spec-val"
                    ><a href="https://lumosumi.lumosbot.tech/pro" target="_blank"
                      >https://lumosumi.lumosbot.tech/pro/</a
                    ></span
                  >
                </div>
              </div>
            </div>
          </div>
          <div class="side-actions-col">
            <div class="package-card">
              <div class="package-title">数据包包含</div>
              <ul class="package-list">
                <li>
                  <svg
                    class="check-icon"
                    viewBox="0 0 24 24"
                    fill="none"
                    stroke="currentColor"
                    stroke-width="3"
                  >
                    <polyline points="20 6 9 17 4 12"></polyline>
                  </svg>
                  RGB 视频流（1280 × 1280，60fps）
                </li>
                <li>
                  <svg
                    class="check-icon"
                    viewBox="0 0 24 24"
                    fill="none"
                    stroke="currentColor"
                    stroke-width="3"
                  >
                    <polyline points="20 6 9 17 4 12"></polyline>
                  </svg>
                  RGB 图像序列与时间戳（1280 × 1280，60fps，时间戳精度同步至帧）
                </li>
                <li>
                  <svg
                    class="check-icon"
                    viewBox="0 0 24 24"
                    fill="none"
                    stroke="currentColor"
                    stroke-width="3"
                  >
                    <polyline points="20 6 9 17 4 12"></polyline>
                  </svg>
                  夹爪状态传感数据（采样频率 500 Hz）
                </li>
                <li>
                  <svg
                    class="check-icon"
                    viewBox="0 0 24 24"
                    fill="none"
                    stroke="currentColor"
                    stroke-width="3"
                  >
                    <polyline points="20 6 9 17 4 12"></polyline>
                  </svg>
                  末端执行器合并轨迹数据（空间定位精度 1~3 mm，采样频率 500 Hz）
                </li>
              </ul>
            </div>

            <div class="checkout-card">
              <div class="price-row">
                <span class="price-current">¥ {{ priceFor100 }}</span>
              </div>
              <div class="discount-tip">100条数据</div>

              <button
                class="btn-action-large"
                :class="{ 'is-added': checkInCart(task?.sku) }"
                :disabled="checkInCart(task?.sku)"
                @click="handleToggle"
              >
                <svg
                  v-if="!checkInCart(task?.sku)"
                  class="icon-sm"
                  viewBox="0 0 24 24"
                  fill="none"
                  stroke="currentColor"
                  stroke-width="2"
                >
                  <circle cx="9" cy="21" r="1"></circle>
                  <circle cx="20" cy="21" r="1"></circle>
                  <path d="M1 1h4l2.68 13.39a2 2 0 0 0 2 1.61h9.72a2 2 0 0 0 2-1.61L23 6H6"></path>
                </svg>
                <svg
                  v-else
                  class="icon-sm"
                  viewBox="0 0 24 24"
                  fill="none"
                  stroke="currentColor"
                  stroke-width="3"
                >
                  <polyline points="20 6 9 17 4 12"></polyline>
                </svg>
                {{ checkInCart(task?.sku) ? '已加入' : '加入需求清单' }}
              </button>
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
  import { ref, computed, watch } from 'vue'
  import { getDisplayViews } from '../../utils/tools.js'

  const props = defineProps({
    visible: { type: Boolean, default: false },
    task: { type: Object, default: () => null },
    checkInCart: { type: Function, required: true },
  })

  const emit = defineEmits(['close', 'toggle-cart'])

  const isPlaying = ref(false)
  const isSeeking = ref(false)
  const actualVideoDuration = ref(0) // 存储视频的真实时长（秒）

  // 视频元数据加载完成时，提取时长并强制静音
  const handleMetadataLoaded = (event: Event) => {
    const videoElement = event.target as HTMLVideoElement
    if (videoElement) {
      if (videoElement.duration) {
        actualVideoDuration.value = Math.floor(videoElement.duration)
      }
      // 强制保持静音状态
      if (!videoElement.muted) {
        videoElement.muted = true
      }
    }
  }

  let pauseTimer: any = null // 播放定时器变量
  const onPlay = () => {
    if (pauseTimer) clearTimeout(pauseTimer)
    isPlaying.value = true
    // 播放时强制保持静音
    if (videoRef.value && !videoRef.value.muted) {
      videoRef.value.muted = true
    }
  }
  const onPause = () => {
    pauseTimer = setTimeout(() => {
      // 只有在【非拖拽】状态下发生的暂停，才显示播放按钮
      if (!isSeeking.value) {
        isPlaying.value = false
      }
    }, 100)
  }
  const onSeeking = () => {
    isSeeking.value = true
  }
  const onSeeked = async () => {
    if (videoRef.value) {
      try {
        // 拖拽一结束，立刻强制恢复播放！
        await videoRef.value.play()
      } catch (error) {
        console.warn('恢复播放失败:', error)
      }
    }
    // 稍作延迟后再关闭拖拽状态，确保无缝衔接，彻底消灭闪烁
    setTimeout(() => {
      isSeeking.value = false
    }, 50)
  }

  const videoRef = ref<HTMLVideoElement | null>(null)
  // 真实浏览量状态
  const realViewCount = ref(0)
  const { fetchViews, incrementViews } = useTaskViewsApi()
  // 监听弹窗打开和任务变化，触发浏览量逻辑
  watch(
    () => [props.visible, props.task?.sku],
    async ([isVisible, sku]) => {
      if (isVisible && sku) {
        await fetchAndIncrementViews(sku as string)
      }
      // 弹窗打开时强制静音
      setTimeout(() => {
        if (videoRef.value && !videoRef.value.muted) {
          videoRef.value.muted = true
        }
      }, 100)
    }
  )
  // 浏览量 +1 的 cooldown：同一 sku 30 分钟内只 +1 一次，防止用户反复打开刷量
  const VIEW_COOLDOWN_MS = 30 * 60 * 1000
  const VIEW_COOLDOWN_KEY = 'fastumi-view-cooldown'

  const readCooldownMap = (): Record<string, number> => {
    if (typeof sessionStorage === 'undefined') return {}
    try {
      return JSON.parse(sessionStorage.getItem(VIEW_COOLDOWN_KEY) || '{}')
    } catch {
      return {}
    }
  }

  const writeCooldownMap = (map: Record<string, number>) => {
    if (typeof sessionStorage === 'undefined') return
    try {
      sessionStorage.setItem(VIEW_COOLDOWN_KEY, JSON.stringify(map))
    } catch {
      /* 容忍配额错误 */
    }
  }

  const shouldIncrementView = (taskId: string): boolean => {
    const map = readCooldownMap()
    const last = map[taskId] || 0
    if (Date.now() - last < VIEW_COOLDOWN_MS) return false
    map[taskId] = Date.now()
    writeCooldownMap(map)
    return true
  }

  const fetchAndIncrementViews = async (taskId: string) => {
    try {
      const data = await fetchViews(taskId)
      const tempTask = { sku: taskId, viewCount: data?.data || 0 }
      realViewCount.value = getDisplayViews(tempTask)
      if (shouldIncrementView(taskId)) {
        setTimeout(() => incrementViews(taskId), 500)
      }
    } catch (e) {
      console.error('浏览量更新失败:', e)
    }
  }

  const formattedDescSteps = computed(() => {
    // 优先读取 operateSteps，没有则兜底读 desc
    const stepsData = props.task?.operateSteps || props.task?.desc
    if (!stepsData) return []

    // 如果存入数据库的已经是完美的 JSON 数组，直接返回
    if (Array.isArray(stepsData) && stepsData.length > 0 && stepsData[0].title) {
      return stepsData
    }

    // 兼容纯文本或序列化字符串的兜底解析逻辑
    if (typeof stepsData === 'string') {
      try {
        const parsed = JSON.parse(stepsData)
        if (Array.isArray(parsed)) return parsed
      } catch (e) {
        // 如果不是 JSON 字符串，按行拆分
        console.log(e)
        const parts = stepsData.split(/[1-9]、|\n/).filter((p) => p.trim())
        return parts.map((p) => ({ title: '操作', desc: p.trim() }))
      }
    }
    return []
  })

  const closeModal = () => {
    emit('close')
    isPlaying.value = false
    actualVideoDuration.value = 0 // 关闭弹窗时清空真实时长
    if (videoRef.value) {
      videoRef.value.pause()
    }
  }

  const togglePlay = () => {
    if (videoRef.value) {
      if (videoRef.value.paused) {
        videoRef.value.play()
      } else {
        videoRef.value.pause()
      }
    }
  }

  const handleToggle = () => {
    if (props.task) {
      emit('toggle-cart', props.task)
    }
  }

  const {
    public: { tosBaseUrl, deliveryBaseUrl },
  } = useRuntimeConfig()
  const { resolveImageUrl } = useImageUrl()

  const getVideoUrl = (sku: string, sourceObjectKey?: string) => {
    if (sourceObjectKey) return deliveryBaseUrl + sourceObjectKey
    return tosBaseUrl + sku + '.mp4'
  }

  const getHandType = (tags: { id: number; name: string }[]) => {
    if (tags.some((t) => t.name === '单臂')) return '单臂'
    return '双臂'
  }
  const getGripperType = (tags: { id: number; name: string }[]) => {
    if (tags.some((t) => t.name === '平动夹爪')) return '平动'
    return '非平动'
  }

  const formattedDuration = computed(() => {
    const totalSeconds =
      actualVideoDuration.value > 0 ? actualVideoDuration.value : props.task?.duration || 0
    const m = Math.floor(totalSeconds / 60)
    const s = totalSeconds % 60
    return `${m}:${s.toString().padStart(2, '0')}`
  })

  // 100 条报价：用 usePricing 与首页共用同一份完整矩阵；详情卡按 general/no 计算
  const { calculatePriceFor100 } = usePricing()
  const priceFor100 = computed(() => {
    if (!props.task) return '0.00'
    return calculatePriceFor100(props.task.operationType || 'two_hand', props.task.duration || 30)
  })

  // let isSeeking = false

  // // 播放
  // const onPlay = () => {
  //   isPlaying.value = true
  // }

  // // 暂停：只有不是拖动进度条时才设置暂停
  // const onPause = () => {
  //   if (!isSeeking) {
  //     isPlaying.value = false
  //   }
  // }

  // // 开始拖动
  // const onSeeking = () => {
  //   isSeeking = true
  // }

  // // 拖动结束, 自动继续播放
  // const onSeeked = () => {
  //   isSeeking = false
  //   const video = videoRef.value
  //   if (video && video.paused) {
  //     video.play() // 拖动完自动播放
  //   }
  // }
</script>

<style scoped>
  .detail-modal-overlay {
    position: fixed;
    inset: 0;
    background: rgba(0, 0, 0, 0.5);
    backdrop-filter: blur(4px);
    z-index: 2050;
    display: flex;
    align-items: center;
    justify-content: center;
    padding: 1rem;
  }

  .detail-modal-content {
    background: #ffffff;
    width: 100%;
    max-width: 896px;
    max-height: 90vh;
    border-radius: 1rem;
    display: flex;
    flex-direction: column;
    overflow: hidden;
    box-shadow: 0 25px 50px -12px rgba(0, 0, 0, 0.25);
    animation: modalFadeIn 0.2s ease-out forwards;
  }

  @keyframes modalFadeIn {
    from {
      opacity: 0;
      transform: translateY(10px);
    }
    to {
      opacity: 1;
      transform: translateY(0);
    }
  }

  .modal-header-sticky {
    position: sticky;
    top: 0;
    background: #ffffff;
    border-bottom: 1px solid #e2e8f0;
    padding: 1rem;
    display: flex;
    justify-content: space-between;
    align-items: center;
    z-index: 10;
  }
  .header-left {
    display: flex;
    align-items: center;
    gap: 0.75rem;
  }
  .header-left h2 {
    margin: 0;
    font-size: 1.25rem;
    font-weight: 700;
    color: #0f172a;
  }
  .badge-official {
    background: #ecfccb;
    color: #4d7c0f;
    padding: 0.25rem 0.5rem;
    border-radius: 0.25rem;
    font-size: 0.75rem;
    font-weight: 700;
  }
  .close-btn {
    background: transparent;
    border: none;
    width: 36px;
    height: 36px;
    border-radius: 0.5rem;
    font-size: 1.2rem;
    color: #64748b;
    display: flex;
    align-items: center;
    justify-content: center;
    cursor: pointer;
    transition: background-color 0.2s;
  }
  .close-btn:hover {
    background: #f1f5f9;
    color: #0f172a;
  }

  /*  滚动内容区  */
  .modal-body-scroll {
    flex: 1;
    overflow-y: auto;
    padding: 1.5rem;
  }

  /*  视频区  */
  .video-section {
    position: relative;
    width: 100%;
    aspect-ratio: 16 / 9;
    background: #0f172a;
    border-radius: 0.75rem;
    overflow: hidden;
    margin-bottom: 1.5rem;
    cursor: pointer;
  }
  .task-video {
    width: 100%;
    height: 100%;
    object-fit: cover;
    opacity: 0.9;
  }

  .play-mask {
    position: absolute;
    inset: 0;
    display: flex;
    align-items: center;
    justify-content: center;
    background: rgba(0, 0, 0, 0.1);
    transition: opacity 0.3s ease;
    cursor: pointer;
  }
  .play-mask.is-hidden {
    opacity: 0;
    pointer-events: none;
  }
  .play-btn-large {
    width: 5rem;
    height: 5rem;
    background: rgba(255, 255, 255, 0.9);
    border-radius: 50%;
    display: flex;
    align-items: center;
    justify-content: center;
    border: none;
    box-shadow: 0 25px 50px -12px rgba(0, 0, 0, 0.25);
    transition: transform 0.2s;
    cursor: pointer;
  }
  .video-section:hover .play-btn-large {
    transform: scale(1.1);
  }
  .play-icon-svg {
    width: 2.2rem;
    height: 2.2rem;
    color: #65a30d;
    margin-left: 2px;
  }

  /* 视频悬浮信息 */
  .video-overlays {
    position: absolute;
    bottom: 1rem;
    left: 1rem;
    right: 1rem;
    display: flex;
    justify-content: space-between;
    align-items: flex-end;
    transition: opacity 0.3s ease;
    pointer-events: none;
  }
  .video-overlays.is-hidden {
    opacity: 0;
  }
  .overlay-left {
    background: rgba(0, 0, 0, 0.6);
    backdrop-filter: blur(4px);
    padding: 0.5rem 0.75rem;
    border-radius: 0.5rem;
    color: white;
    display: flex;
    align-items: center;
    gap: 0.5rem;
    font-size: 0.875rem;
  }
  .badge-demo {
    background: #84cc16;
    color: white;
    padding: 2px 6px;
    border-radius: 0.25rem;
    font-size: 0.75rem;
    font-weight: 700;
  }
  .demo-text {
    font-weight: 500;
  }

  .overlay-right {
    background: rgba(255, 255, 255, 0.9);
    backdrop-filter: blur(4px);
    padding: 0.5rem 0.75rem;
    border-radius: 0.5rem;
    font-size: 0.75rem;
    color: #475569;
  }
  .view-count {
    display: flex;
    align-items: center;
    gap: 4px;
  }

  /*  详情网格  */
  .details-grid {
    display: grid;
    grid-template-columns: 2fr 1fr;
    gap: 1.5rem;
  }

  /* 左侧内容 */
  .title-row {
    display: flex;
    align-items: center;
    gap: 0.75rem;
    margin-bottom: 1rem;
  }
  .task-title {
    margin: 0;
    font-size: 1.5rem;
    font-weight: 700;
    color: #0f172a;
  }
  .badge-hot {
    background: #ffedd5;
    color: #c2410c;
    padding: 0.25rem 0.5rem;
    border-radius: 0.25rem;
    font-size: 0.75rem;
    font-weight: 700;
    white-space: nowrap;
  }

  .info-card {
    background: #f8fafc;
    border: 1px solid #e2e8f0;
    border-radius: 0.75rem;
    padding: 1rem;
    margin-bottom: 1.5rem;
  }
  .card-title {
    margin: 0 0 1rem 0;
    font-size: 0.975rem;
    font-weight: 700;
    color: #334155;
    display: flex;
    align-items: center;
    gap: 0.5rem;
  }
  .icon-md {
    width: 1.25rem;
    height: 1.25rem;
  }
  .text-lime {
    color: #65a30d;
  }

  .steps-list {
    display: flex;
    flex-direction: column;
  }
  .demo-step {
    display: flex;
    flex-direction: column;
    position: relative;
    padding-bottom: 1.2rem;
  }
  .demo-step:last-child {
    padding-bottom: 0;
  }
  /* 画连接细线 */
  .demo-step:not(:last-child)::before {
    content: '';
    position: absolute;
    left: 2px; /* 居中小圆点 (宽 6px 的圆点中心) */
    top: 18px; /* 从圆点下方开始 */
    bottom: 0; /* 延伸到下一个圆点 */
    width: 2px;
    background-color: #e2e8f0;
    z-index: 1;
  }

  .step-title-wrapper {
    display: flex;
    align-items: center;
    gap: 0.5rem;
    margin-bottom: 4px;
    position: relative;
    z-index: 2;
  }
  .step-dot {
    width: 6px;
    height: 6px;
    background-color: #65a30d;
    border-radius: 50%;
    flex-shrink: 0;
  }
  .step-title {
    font-size: 0.875rem;
    font-weight: 600;
    color: #1e293b;
  }
  .step-desc {
    font-size: 0.75rem;
    color: #475569;
    padding-left: 14px;
  }
  .empty-desc {
    font-size: 0.875rem;
    color: #94a3b8;
  }

  /* 规格网格 */
  .specs-grid {
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 0.75rem;
    font-size: 0.75rem;
  }
  .spec-item {
    display: flex;
    justify-content: space-between;
    font-size: 0.85rem;
  }
  .spec-label {
    color: #64748b;
    width: 100px;
  }
  .spec-val {
    font-weight: 500;
    color: #0f172a;
    text-align: end;
  }
  .spec-val a {
    color: #508fe2;
  }

  /* 右侧购买栏 */
  .side-actions-col {
    display: flex;
    flex-direction: column;
    gap: 1rem;
  }

  .package-card {
    background: #f7fee7;
    border: 1px solid #d9f99d;
    border-radius: 0.75rem;
    padding: 1rem;
  }
  .package-title {
    font-size: 0.75rem;
    font-weight: 700;
    color: #3f6212;
    margin-bottom: 0.5rem;
  }
  .package-list {
    list-style: none;
    padding: 0;
    margin: 0;
    display: flex;
    flex-direction: column;
    gap: 0.5rem;
    font-size: 0.75rem;
    color: #4d7c0f;
  }
  .package-list li {
    display: flex;
    align-items: flex-start;
    gap: 0.5rem;
    line-height: 1.4;
  }
  .check-icon {
    width: 14px;
    height: 14px;
    margin-top: 2px;
    flex-shrink: 0;
  }

  .checkout-card {
    background: #ffffff;
    border: 1px solid #e2e8f0;
    border-radius: 0.75rem;
    padding: 1rem;
    box-shadow: 0 1px 2px 0 rgba(0, 0, 0, 0.05);
  }
  .price-row {
    display: flex;
    align-items: baseline;
    gap: 0.5rem;
    margin-bottom: 2px;
  }
  .price-current {
    font-size: 1.875rem;
    font-weight: 700;
    color: #1e293b;
  }
  .discount-tip {
    font-size: 0.85rem;
    color: #64748b;
    margin-bottom: 1.2rem;
    font-weight: 500;
  }

  .btn-action-large {
    width: 100%;
    background: #84cc16;
    color: white;
    border: none;
    padding: 0.75rem;
    border-radius: 0.75rem;
    font-size: 1rem;
    font-weight: 700;
    display: flex;
    align-items: center;
    justify-content: center;
    gap: 0.5rem;
    cursor: pointer;
    transition: all 0.2s;
    box-shadow: 0 10px 15px -3px rgba(132, 204, 22, 0.3);
  }
  .btn-action-large:hover {
    background: #65a30d;
  }
  .btn-action-large.is-added {
    background: #f1f5f9;
    color: #64748b;
    box-shadow: none;
  }
  .icon-sm {
    width: 1.25rem;
    height: 1.25rem;
  }

  /* 移动端适配 */
  @media (max-width: 1024px) {
    .details-grid {
      grid-template-columns: 1fr;
    }
  }
  @media (max-width: 640px) {
    .detail-modal-overlay {
      padding: 0.5rem;
    }
    .modal-header-sticky {
      padding: 1rem;
    }
    .modal-body-scroll {
      padding: 1rem;
    }
    .specs-grid {
      grid-template-columns: 1fr;
    }
    .video-overlays {
      flex-direction: column;
      align-items: flex-start;
      gap: 0.5rem;
    }
  }
</style>
