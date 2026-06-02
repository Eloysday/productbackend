<template>
  <div class="market-page">
    <div class="bg-texture"></div>
    <div class="market-container">
      <DataMarketSidebar />
      <main class="main-content">
        <DataMarketFilterSearchConsole
          v-model:selected-l1="selectedL1"
          v-model:selected-l2="selectedL2"
          v-model:search-query="searchQuery"
          v-model:selected-sort="selectedSort"
          :categories="categories"
        />

        <!-- 商品卡片 -->
        <div class="product-grid">
          <div v-for="task in filteredTasks" :key="task.uid" class="card-wrapper">
            <!-- New 角标 - 七天上架产品显示，放在卡片外部 -->
            <div v-if="isNewProduct(task)" class="new-badge">New</div>
            <div class="product-card card" @click="openDetailModal(task)">
              <div class="card-image-wrapper">
                <img
                  :src="resolveImageUrl(task.image)"
                  alt="商品图片"
                  class="card-image"
                  loading="lazy"
                  decoding="async"
                  @error="handleImageError"
                />
                <div class="play-mask">
                  <div class="play-icon">▶</div>
                </div>
              </div>

              <div class="card-content">
                <h3 class="task-title">
                  {{ task.name }}
                </h3>

                <div class="task-tags-container">
                  <div
                    v-for="(tag, index) in filterDisplayTags(task.tags).slice(0, 3)"
                    :key="index"
                    class="tag-item-wrapper"
                  >
                    <span class="tag-label">{{ formatTag(tag) }}</span>
                    <div v-if="tag.length > 5" class="tag-tooltip">{{ tag }}</div>
                  </div>

                  <div v-if="filterDisplayTags(task.tags).length > 3" class="tag-item-wrapper">
                    <span class="tag-label">...</span>
                    <div class="tag-tooltip extra-tags-tooltip">
                      <span
                        v-for="(extraTag, idx) in filterDisplayTags(task.tags).slice(3)"
                        :key="idx"
                        class="extra-tag-item"
                      >
                        {{ extraTag }}
                      </span>
                    </div>
                  </div>
                </div>

                <!-- 营销徽章 - 靠右放置 -->
                <div class="marketing-badges">
                  <span v-if="getMarketingBadges(task.tags).includes('hot')" class="badge badge-hot"
                    >🔥 热销</span
                  >
                  <span
                    v-if="getMarketingBadges(task.tags).includes('recommend')"
                    class="badge badge-recommend"
                    >👍 推荐</span
                  >
                </div>

                <div class="card-footer">
                  <div class="card-footer-container">
                    <span class="task-duration">时长: {{ task.duration }} s</span>
                    <span class="task-quantity">库存数量: {{ formatStock(task.demandCount) }}</span>
                    <span class="task-id">SKU: {{ shortSku(task.sku) }}</span>
                  </div>

                  <button
                    class="btn-add"
                    :class="{ added: isTaskInCart(task.sku) }"
                    @click.stop="addToCart(task)"
                  >
                    {{ isTaskInCart(task.sku) ? '已添加' : '+ 加入需求清单' }}
                  </button>
                </div>
              </div>
            </div>
          </div>
          <div v-if="tasksLoading" class="empty-state card">加载中...</div>
          <div v-else-if="filteredTasks.length === 0" class="empty-state card">
            <template v-if="searchQuery"> 未找到相关任务，建议尝试其他关键词 </template>
            <template v-else> 该分类下暂无数据。 </template>
          </div>
        </div>
      </main>
    </div>
    <!-- 需求清单 -->
    <div v-if="isCartOpen" class="cart-overlay" @click="isCartOpen = false"></div>
    <aside class="cart-drawer" :class="{ open: isCartOpen }">
      <div class="cart-header">
        <div class="cart-header-title">
          <span class="cart-title-icon"
            ><img src="/images/data-market/general/cart.png" alt="cart_icon"
          /></span>
          <h2>需求清单</h2>
        </div>
        <button class="close-btn" @click="isCartOpen = false">✕</button>
      </div>
      <div class="cart-body">
        <div v-if="cart.length === 0" class="empty-cart">清单为空，快去添加需求吧~</div>

        <div v-for="item in cart" :key="item.sku" class="cart-item">
          <div class="item-checkbox-wrapper">
            <input v-model="item.selected" type="checkbox" class="custom-checkbox" />
          </div>

          <div class="item-image-wrapper">
            <img
              :src="resolveImageUrl(item.image)"
              class="item-image"
              loading="lazy"
              decoding="async"
              @error="handleImageError"
            />
          </div>

          <div class="item-info-wrapper">
            <div class="item-title-row">
              <h4 class="item-title">{{ item.name }}</h4>
              <button class="btn-delete" @click="removeFromCart(item.sku)">
                <img src="/images/data-market/general/trash_can.svg" alt="delete_icon" />
              </button>
            </div>

            <div class="item-id">SKU:{{ shortSku(item.sku) }}</div>

            <div class="item-controls-row">
              <div class="item-qty">
                <span class="qty-label">需求数量(条/次)：</span>
                <div class="stepper" :class="{ 'is-error': item.showError }">
                  <button class="step-btn" @click="decreaseCount(item)">-</button>
                  <input
                    v-model="item.demand_count"
                    type="number"
                    @change="handleCountChange(item)"
                  />
                  <button class="step-btn" @click="increaseCount(item)">+</button>
                </div>
              </div>

              <div class="item-price-block">
                <span class="price-label">预估：</span>
                <span class="price-value">
                  <span class="currency">¥</span>
                  {{ calculatePrice(item.operationType, item.duration, item.demand_count) }}
                </span>
              </div>
            </div>
          </div>
        </div>
      </div>

      <div v-if="cart.length > 0" class="cart-footer">
        <div class="footer-summary-row">
          <label class="select-all-label">
            <input v-model="isAllSelected" type="checkbox" class="custom-checkbox" />
            <span
              >全选
              <span class="selected-count">(已选 {{ selectedCartItems.length }} 项)</span></span
            >
          </label>
          <div v-if="selectedCartItems.length > 0" class="estimated-volume">
            预计数据量: <strong>{{ estimatedDataVolumeDisplay }} </strong>
          </div>
        </div>

        <div class="total-row">
          <span class="total-label">总计预估</span>
          <span class="total-price"><span class="currency">¥</span> {{ cartTotalPrice }}</span>
        </div>

        <button
          class="btn-checkout"
          :class="{ 'is-disabled': selectedCartItems.length === 0 }"
          :disabled="selectedCartItems.length === 0"
          @click="openCheckout"
        >
          {{ selectedCartItems.length === 0 ? '请选择至少一个需求' : '提 交 需 求' }}
        </button>
      </div>
    </aside>

    <!-- 提交表单 -->
    <div v-if="isCheckoutOpen" class="checkout-modal-overlay">
      <div class="checkout-modal">
        <div class="modal-header">
          <button class="back-btn" @click="backToCart">
            <img src="/images/data-market/general/arrow_left.svg" alt="back_to_cart" />
          </button>
          <h2>提交需求与询价</h2>
          <button class="close-btn" @click="closeCheckout">✕</button>
        </div>

        <div v-if="isSubmitSuccess" class="success-state">
          <h3>提交成功！</h3>
          <p>您的需求清单已收到，我们的专家顾问将在 <strong>24小时内</strong> 联系您。</p>
          <button class="btn-submit" style="width: 200px" @click="closeCheckout">我知道了</button>
        </div>

        <div v-else class="modal-body">
          <form class="checkout-form" @submit.prevent="submitInquiry">
            <div class="form-section">
              <h3 class="section-title">
                <img src="/images/data-market/general/icon_user.svg" class="sec-icon" alt="" />
                客户信息
              </h3>
              <div class="form-group-inline">
                <label><span class="required">*</span> 公司名称</label>
                <input
                  v-model="formData.company"
                  type="text"
                  placeholder="请输入公司全称"
                  class="form-control"
                  :class="{ 'input-error': formErrors.company }"
                  @blur="validateCompany"
                />
              </div>
              <div class="form-row">
                <div class="form-group-inline">
                  <label><span class="required">*</span> 手机号</label>
                  <input
                    v-model="formData.contact"
                    type="text"
                    placeholder="您的手机号"
                    class="form-control"
                    :class="{ 'input-error': formErrors.contact }"
                    @blur="validatePhone"
                  />
                </div>
                <div class="form-group-inline">
                  <label><span class="required">*</span> 企业邮箱</label>
                  <input
                    v-model="formData.email"
                    type="email"
                    placeholder="您的邮箱"
                    class="form-control"
                    :class="{ 'input-error': formErrors.email }"
                    @blur="validateEmail"
                  />
                </div>
              </div>
              <div class="form-group-inline">
                <label><span class="required">*</span> 所属行业</label>
                <select
                  v-model="formData.industry"
                  required
                  class="form-select"
                  :class="{ 'input-error': formErrors.industry }"
                  @blur="validateIndustry"
                >
                  <option value="" disabled>请选择所属行业</option>
                  <option v-for="opt in INDUSTRY_OPTIONS" :key="opt.value" :value="opt.value">
                    {{ opt.label }}
                  </option>
                </select>
              </div>
            </div>
            <div class="form-section">
              <h3 class="section-title">
                <img src="/images/data-market/general/icon_type.svg" class="sec-icon" alt="" />
                数据服务类型
              </h3>
              <div class="form-row">
                <div class="form-group-inline">
                  <label>服务类型</label>
                  <div class="form-control-static">通用（非定制）</div>
                </div>
                <div class="form-group-inline">
                  <label>是否标注</label>
                  <div class="form-control-static">无标注</div>
                </div>
              </div>
              <div
                :style="{
                  fontSize: '0.8rem',
                  color: '#64748b',
                }"
              >
                数据定制需求可通过邮箱
                <i>data@lumosbot.tech</i> 与我们联系。
              </div>
            </div>

            <div class="form-section">
              <h3 class="section-title">
                <img src="/images/data-market/general/icon_config.svg" class="sec-icon" alt="" />
                交付与配置需求
              </h3>

              <div v-if="selectedCartItems.length > 0" class="volume-alert-box">
                <div class="volume-text">
                  预计数据总量：<strong>{{ estimatedDataVolumeDisplay }} </strong>
                </div>
                <div v-if="estimatedDataVolume > 20" class="volume-warning">
                  ⚠️ 当前数据量超过20TB，请联系销售确认定制交付方案。
                </div>
              </div>

              <div class="form-group-flex">
                <div class="label-col">数据传输方式</div>
                <div class="input-col">火山云TOS，费用预估：¥ {{ deliveryFee.toFixed(2) }} 元</div>
              </div>
              <div class="form-group-flex">
                <div class="label-col"><span class="required">*</span> 预计交付时间</div>
                <div class="input-col radio-group-vertical">
                  <label class="custom-radio-label">
                    <input v-model="formData.delivery_time" type="radio" value="标准交付" />
                    <span class="radio-circle"></span>
                    <span>标准交付（*交付周期为3-7天）</span>
                  </label>
                  <label class="custom-radio-label">
                    <input v-model="formData.delivery_time" type="radio" value="加急交付" />
                    <span class="radio-circle"></span>
                    <span>加急交付（*加急项目需与销售沟通具体情况）</span>
                  </label>

                  <div v-if="formData.delivery_time === '加急交付'" class="urgent-input-wrapper">
                    <input
                      v-model="formData.urgent_delivery_description"
                      type="text"
                      class="form-control"
                      :class="{ 'input-error': formErrors.urgent_desc }"
                      placeholder="请输入加急原因及期望交付时间"
                      @blur="validateUrgentDesc"
                    />
                  </div>
                </div>
              </div>
            </div>

            <div class="form-section">
              <h3 class="section-title">
                <img src="/images/data-market/general/icon_edit.svg" class="sec-icon" alt="" />
                补充需求描述
              </h3>
              <div class="form-group-flex" style="align-items: flex-start">
                <textarea
                  v-model="formData.comments"
                  rows="3"
                  class="form-control"
                  placeholder="如果库里没有您需要的特殊动作，或者需要定制化数据，请在此描述。"
                ></textarea>
              </div>
            </div>
            <div class="form-section hcaptcha-section">
              <vue-hcaptcha
                :sitekey="hcaptchaSiteKey"
                @verify="onCaptchaVerified"
                @expired="onCaptchaExpired"
                @error="onCaptchaExpired"
              ></vue-hcaptcha>
            </div>

            <div class="form-actions-wrapper">
              <label class="terms-checkbox-label">
                <input
                  v-model="formData.agreedToTerms"
                  type="checkbox"
                  class="custom-checkbox small-checkbox"
                />
                <span
                  >我已阅读并同意
                  <a href="#" class="terms-link" @click.prevent="openAgreement"
                    >《数据使用许可协议》</a
                  ></span
                >
              </label>
              <div class="form-actions">
                <button
                  type="submit"
                  class="btn-submit-large"
                  :disabled="!isFormValid || isSubmitting"
                >
                  {{ isSubmitting ? '发送中...' : '发送询价' }}
                </button>
              </div>
            </div>
          </form>

          <div class="checkout-summary">
            <div class="summary-header">
              <div class="sum-title">
                <img
                  src="/images/data-market/general/cart.png"
                  class="sec-icon"
                  alt="cart"
                  style="width: 20px"
                />
                已选需求清单
              </div>
              <div class="sum-count">(共 {{ selectedCartItems.length }} 项)</div>
            </div>

            <div class="summary-list-scroll">
              <div v-for="item in selectedCartItems" :key="item.sku" class="sum-item-new">
                <div class="sum-item-name">{{ item.name }}</div>
                <div class="sum-item-bot">
                  <span class="sum-item-qty">数量: {{ item.demand_count }}</span>
                  <span class="sum-item-price"
                    >预估:
                    <strong
                      >¥
                      {{
                        calculatePrice(item.operationType, item.duration, item.demand_count)
                      }}</strong
                    ></span
                  >
                </div>
              </div>
            </div>

            <div class="summary-footer-new">
              <div class="cost-breakdown-mini">
                <div class="cost-row-mini">
                  <span>数据服务费用:</span>
                  <span>¥ {{ cartTotalPrice }}</span>
                </div>
                <div v-if="formData.transfer_method" class="cost-row-mini">
                  <span>数据交付费用 (火山云TOS):</span>
                  <span>¥ {{ deliveryFee.toFixed(2) }}</span>
                </div>
                <div v-if="depositFee > 0" class="cost-row-mini deposit-text">
                  <span>另需支付押金 (可退):</span>
                  <span>¥ {{ depositFee.toFixed(2) }}</span>
                </div>
              </div>

              <div class="sum-total-row">
                <span class="total-label">总计预估</span>
                <span class="total-amount">¥ {{ finalTotalPrice }}</span>
              </div>
              <p class="sum-disclaimer">本报价为系统自动测算，最终价格以合同确认金额为准。</p>
            </div>
          </div>
        </div>
      </div>
    </div>
    <!-- 协议 -->
    <DataMarketAgreementModal :visible="isAgreementModalOpen" @close="closeAgreement" />
    <!-- 商品卡片详情 -->
    <DataMarketTaskDetailModal
      :visible="isDetailModalOpen"
      :task="currentDetailTask"
      :check-in-cart="isTaskInCart"
      @close="closeDetailModal"
      @toggle-cart="toggleCart"
    />
    <div class="fixed-tools-wrapper">
      <div class="fixed-tools-container">
        <BackToTop class="btt-btn" />
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
  import VueHcaptcha from '@hcaptcha/vue3-hcaptcha'

  definePageMeta({
    layout: 'data-market',
  })
  const config = useRuntimeConfig()

  // 任务卡片详情
  const isDetailModalOpen = ref(false)
  const currentDetailTask = ref<any>(null)

  // ================= 筛选与搜索状态 =================
  const selectedL1 = ref<string | null>(null)
  const selectedL2 = ref<string | null>(null)
  const selectedSort = ref('topConsole5')

  const { INDUSTRY_OPTIONS, isValidIndustry } = useMarketEnums()
  // 排序 tab key → 营销 tag 名（顺序与后端 marketing_tags 固定对应：热销推荐/最新上架/为您推荐/最多播放）
  const SORT_CONSOLE_KEYS = ['topConsole6', 'topConsole7', 'topConsole8', 'topConsole9'] as const
  const sortTagNames = computed(() => {
    const names = filterOptions.value?.marketing_tags ?? []
    return Object.fromEntries(SORT_CONSOLE_KEYS.map((key, i) => [key, names[i] ?? '']))
  })
  const hcaptchaSiteKey = config.public.hcaptchaSiteKey as string

  const openDetailModal = (task: any) => {
    currentDetailTask.value = task
    isDetailModalOpen.value = true
  }

  const closeDetailModal = () => {
    isDetailModalOpen.value = false
    setTimeout(() => {
      currentDetailTask.value = null
    }, 200)
  }
  const selectedCategory = ref<string | null>(null)
  const searchQuery = ref('')
  const hcaptchaToken = ref('')

  watch(searchQuery, (newVal) => {
    if (newVal.trim() !== '') {
      selectedCategory.value = null // 清空分类
    }
  })

  const categoryWeightMap: Record<string, number> = {
    工业生产装配: 100,
    家庭生活: 70,
    教育场景: 40,
    酒店服务: 90,
    商业零售与陈列: 95,
    食品与餐饮: 80,
    医疗护理: 60,
    专业科研: 50,
    特种作业: 10,
    物流仓储: 95,
  }

  // 分类树：结构来自 /api/tasks/filter，不依赖 allTasks 加载状态（allTasks 用 lazy，会导致初始空集合）
  const categories = computed(() => {
    return (filterOptions.value?.l1l2 ?? [])
      .map((l1) => {
        const children = l1.children.map((l2) => ({ id: `${l1.name}/${l2.name}`, name: l2.name }))
        return { id: l1.name, name: l1.name, weight: categoryWeightMap[l1.name] || 0, children }
      })
      .filter((l1) => l1.children.length > 0)
      .sort((a, b) => {
        if (b.weight !== a.weight) return b.weight - a.weight
        return a.name.localeCompare(b.name)
      })
  })

  // 图片加载失败时的回退处理
  const handleImageError = (e: Event) => {
    const img = e.target as HTMLImageElement
    if (img) {
      // 1. 防止死循环（如果默认图也丢了，会无限触发error）
      img.onerror = null
      // 2. 替换为本地默认图
      img.src = '/images/data-market/general/default_task_img.jpeg'
    }
  }

  // 存量向下取整百算法 (例如: 988 -> 900)
  const formatStock = (count: number) => {
    if (!count) return 0
    return Math.floor(count / 100) * 100
  }

  // 标签超长截断算法 (超过5个字符，取前4个加...)
  const formatTag = (tag: string) => {
    if (!tag) return ''
    return tag.length > 5 ? tag.substring(0, 4) + '...' : tag
  }

  // 剥离 SKU 的日期前缀（前8位），与管理端 generateShortCode 逻辑一致
  const shortSku = (sku: string) => (sku && sku.length > 8 ? sku.slice(8) : sku)

  // 商品卡片展示非营销标签（采集单元 + 夹爪类型 + 场景）
  const filterDisplayTags = (tags: any) => {
    if (!tags) return []
    return [
      ...(tags.acquisitionUnit ?? []),
      ...(tags.gripperType ?? []),
      ...(tags.scene ?? []),
    ].map((t: any) => t.name)
  }

  // 检查商品是否有营销标签
  const getMarketingBadges = (tags: any) => {
    const badges: string[] = []
    const marketingTags = tags?.marketing?.map((t: any) => t.name) ?? []
    const hotTag = sortTagNames.value.topConsole6 // 热销推荐
    const recommendTag = sortTagNames.value.topConsole8 // 为您推荐
    if (marketingTags.includes(hotTag)) badges.push('hot')
    if (marketingTags.includes(recommendTag)) badges.push('recommend')
    return badges
  }

  // 判断是否为7天内上架的新品
  const isNewProduct = (task: any) => {
    const publishTime = task.publishedAt || task.createdAt
    if (!publishTime) return false
    const publishDate = new Date(publishTime)
    const now = new Date()
    const diffDays = Math.floor((now.getTime() - publishDate.getTime()) / (1000 * 60 * 60 * 24))
    return diffDays <= 7
  }

  const { resolveImageUrl } = useImageUrl()
  const { data: allTasks, pending: tasksLoading } = await useTasks()
  const { data: filterOptions } = await useTaskFilters()
  const { createInquiry } = useInquiriesApi()

  // 计价规则：抽到 usePricing composable，与 TaskDetailModal 共用同一份矩阵
  const { calculatePrice: basePriceCalc } = usePricing()
  const calculatePrice = (operationType: string, duration: number, count: number) =>
    basePriceCalc(operationType, duration, count, {
      serviceType: formData.value.service_type as 'general' | 'custom',
      isLabeled: formData.value.is_labeled as 'no' | 'yes',
    })

  //  需求清单 - 购物车状态
  const cart = useState<any[]>('market-cart', () => [])
  const isCartOpen = useState('isCartOpen', () => false)
  const CART_STORAGE_KEY = 'fastumi-market-cart'

  // 页面加载时从 localStorage 恢复数据
  onMounted(() => {
    const savedData = localStorage.getItem(CART_STORAGE_KEY)
    if (savedData) {
      try {
        const parsed = JSON.parse(savedData)
        // 兼容老数据：如果没有 selected 字段，默认设为 true
        cart.value = parsed.map((item: any) => ({
          ...item,
          selected: item.selected ?? true,
          showError: false,
        }))
      } catch (e) {
        console.error('Failed to parse cart storage', e)
      }
    }
  })

  // 监听 cart 变化，深度同步至 localStorage
  watch(
    cart,
    (newVal) => {
      localStorage.setItem(CART_STORAGE_KEY, JSON.stringify(newVal))
    },
    { deep: true }
  )

  const isTaskInCart = (sku: string) => !!cart.value.find((item) => item.sku === sku)

  const addToCart = (task: any) => {
    if (!isTaskInCart(task.sku)) {
      cart.value.push({
        ...task,
        original_stock: task.demandCount, // 保护真实存量不被覆盖
        demand_count: 100, // 购物车内部数量字段（默认100）
        selected: true, // 加入购物车时默认勾选
        showError: false, // 初始化动画状态
      })
    }
    // isCartOpen.value = true
  }
  // 勾选与数据量计算
  const selectedCartItems = computed(() => {
    return cart.value.filter((item) => item.selected)
  })

  const isAllSelected = computed({
    get: () => cart.value.length > 0 && selectedCartItems.value.length === cart.value.length,
    set: (val: boolean) => {
      cart.value.forEach((item) => (item.selected = val))
    },
  })

  // 计算：已勾选的总预估费用
  const cartTotalPrice = computed(() => {
    const total = selectedCartItems.value.reduce((sum, item) => {
      return sum + parseFloat(calculatePrice(item.operationType, item.duration, item.demand_count))
    }, 0)
    return total.toFixed(2)
  })
  // 已勾选的总需求条数
  const totalDemandCount = computed(() => {
    return selectedCartItems.value.reduce((sum, item) => {
      return sum + (parseInt(item.demand_count, 10) || 0)
    }, 0)
  })
  // 原来的保持不变，用于费用计算（单位始终是TB）
  const estimatedDataVolume = computed(() => {
    if (totalDemandCount.value === 0) return 0
    const tb = totalDemandCount.value / 10000
    return tb < 0.01 ? 0.01 : parseFloat(tb.toFixed(2))
  })

  // 新增：用于显示的自适应单位
  const estimatedDataVolumeDisplay = computed(() => {
    const tb = estimatedDataVolume.value
    if (tb < 1) {
      const gb = parseFloat((tb * 1024).toFixed(1))
      return `${gb} GB`
    }
    return `${tb} TB`
  })

  // 触发数量控件红框提醒
  const triggerError = (item: any) => {
    item.showError = true
    setTimeout(() => {
      item.showError = false
    }, 400) // 400ms后红框自动消失
  }

  // 动态获取当前项的有效最大存量 (向下取整百)
  const getMaxStock = (item: any) => {
    let task = null

    let taskList: Task[] = []
    if (Array.isArray(allTasks.value)) {
      taskList = allTasks.value
    }

    if (taskList.length > 0) {
      task = taskList.find((t: any) => t.sku === item.sku)
    }

    const stock = task ? task.demandCount : item.original_stock || 10000
    const max = formatStock(stock)
    return max < 100 ? 100 : max // 保证下限不能低于 100
  }

  // 减少数量（步长100，最低100）
  const decreaseCount = (item: any) => {
    const val = parseInt(item.demand_count, 10) || 100
    if (val <= 100) {
      item.demand_count = 100
      triggerError(item) // 触底红框报警
      return
    }
    item.demand_count = val - 100
  }
  // 增加数量（步长100）
  const increaseCount = (item: any) => {
    const val = parseInt(item.demand_count, 10) || 100
    const maxStock = getMaxStock(item)

    if (val >= maxStock) {
      item.demand_count = maxStock
      triggerError(item) // 触顶红框报警
      return
    }
    item.demand_count = val + 100
  }

  const handleCountChange = (item: any) => {
    let val = parseInt(item.demand_count, 10) || 100
    const maxStock = getMaxStock(item)

    if (val < 100) {
      val = 100
      triggerError(item) // 输入低于下限，强制设为100并报警
    } else if (val > maxStock) {
      val = maxStock
      triggerError(item) // 输入高于存量，强制变为最大存量并报警
    } else {
      // 正常区间内，向上取整百
      val = Math.ceil(val / 100) * 100
    }
    item.demand_count = val
  }

  const removeFromCart = (sku: string) => {
    cart.value = cart.value.filter((item) => item.sku !== sku)
  }
  const toggleCart = (task: any) => {
    if (isTaskInCart(task.sku)) {
      removeFromCart(task.sku)
    } else {
      addToCart(task)
    }
  }

  // 结算与留资表单状态
  const isCheckoutOpen = ref(false)
  // 成功状态页面
  const isSubmitSuccess = ref(false)
  // 提交 loading 状态
  const isSubmitting = ref(false)
  // 协议弹窗状态
  const isAgreementModalOpen = ref(false)
  const closeAgreement = () => {
    isAgreementModalOpen.value = false
  }
  const openAgreement = () => {
    isAgreementModalOpen.value = true
  }

  const formData = ref({
    company: '',
    contact: '',
    email: '',
    industry: '',
    transfer_method: '火山云',
    delivery_time: '',
    urgent_delivery_description: '',
    comments: '',
    service_type: 'general', // general: 通用 | custom: 定制
    is_labeled: 'no', // no: 无标注 | yes: 标注
    agreedToTerms: false, // 新增协议勾选状态
  })

  const formErrors = ref({
    company: false,
    contact: false,
    email: false,
    industry: false,
    urgent_desc: false,
  })

  // 打开表单弹窗
  const openCheckout = () => {
    isCartOpen.value = false
    isCheckoutOpen.value = true
    isSubmitSuccess.value = false // 每次打开重置为填写状态
  }

  // 关闭表单弹窗
  const closeCheckout = () => {
    hcaptchaToken.value = ''
    isCheckoutOpen.value = false
    isSubmitSuccess.value = false
  }

  const backToCart = () => {
    isCheckoutOpen.value = false
    isSubmitSuccess.value = false
    isCartOpen.value = true
  }

  // 数据交付费用：按条数换算 GB（totalDemandCount / 10000 * 1024），仅火山云收费，1 元/GB 向下取整
  const deliveryFee = computed(() => {
    if (formData.value.transfer_method === '火山云') {
      const gb = (totalDemandCount.value / 10000) * 1024
      return Math.floor(gb) // 1元/GB，向下取整
    }
    return 0
  })

  // 押金：移动硬盘方案已下线，永远为 0
  const depositFee = computed(() => 0)

  // 最终总计预估 (服务费 + 交付费 + 押金)
  const finalTotalPrice = computed(() => {
    const serviceFee = parseFloat(cartTotalPrice.value) || 0
    return (serviceFee + deliveryFee.value + depositFee.value).toFixed(2)
  })

  // 报价表单咨询校验逻辑
  const validateCompany = () => {
    formErrors.value.company = formData.value.company.trim() === ''
  }

  const validatePhone = () => {
    formErrors.value.contact = !/^\d+$/.test(formData.value.contact.trim())
  }

  const validateEmail = () => {
    const emailRegex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/
    formErrors.value.email = !emailRegex.test(formData.value.email)
  }

  const validateIndustry = () => {
    formErrors.value.industry = !isValidIndustry(formData.value.industry)
  }

  const validateUrgentDesc = () => {
    if (formData.value.delivery_time === '加急交付') {
      formErrors.value.urgent_desc = formData.value.urgent_delivery_description.trim() === ''
    } else {
      formErrors.value.urgent_desc = false
    }
  }

  // 监听交付方式变化，如果切回标准交付，清除报错和加急原因
  watch(
    () => formData.value.delivery_time,
    (newVal) => {
      if (newVal === '标准交付') {
        formErrors.value.urgent_desc = false
        formData.value.urgent_delivery_description = ''
      }
    }
  )

  // 提交按钮高亮与最后校验
  const isFormValid = computed(() => {
    const isCompanyValid = formData.value.company.trim() !== ''
    const isPhoneValid = /^\d+$/.test(formData.value.contact.trim())
    const emailRegex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/
    const isEmailValid = emailRegex.test(formData.value.email)
    const isIndustryValid = isValidIndustry(formData.value.industry)
    const isTransferValid = true
    const isDeliveryValid = formData.value.delivery_time !== ''
    const isUrgentValid =
      formData.value.delivery_time === '加急交付'
        ? formData.value.urgent_delivery_description.trim() !== ''
        : true

    // 必须全部通过，且勾选了协议，且人机验证(hCaptcha)通过
    return (
      isCompanyValid &&
      isPhoneValid &&
      isEmailValid &&
      isIndustryValid &&
      isTransferValid &&
      isDeliveryValid &&
      isUrgentValid &&
      formData.value.agreedToTerms &&
      !!hcaptchaToken.value
    )
  })

  // 提交表单
  const submitInquiry = async () => {
    if (isSubmitting.value) return
    isSubmitting.value = true

    const processedCartItems = selectedCartItems.value.map((item) => {
      return {
        ...item,
        itemPrice: calculatePrice(item.operationType, item.duration, item.demand_count),
      }
    })

    const inquires_ayload = {
      company: formData.value.company,
      contact: formData.value.contact,
      email: formData.value.email,
      industry: formData.value.industry,
      service_type: formData.value.service_type,
      is_labeled: formData.value.is_labeled,
      transfer_method: formData.value.transfer_method,
      delivery_time: formData.value.delivery_time,
      urgent_desc: formData.value.urgent_delivery_description,
      comments: formData.value.comments,
      cart_items: JSON.stringify(processedCartItems),
      estimated_volume: estimatedDataVolume.value,
      service_fee: cartTotalPrice.value,
      delivery_fee: deliveryFee.value,
      deposit_fee: depositFee.value,
      total_price: finalTotalPrice.value,
    }

    try {
      const res = await createInquiry(inquires_ayload)

      if (res.code !== 0) {
        throw new Error(res.msg || '提交失败')
      }

      // 提交成功，清除数据进入成功界面
      isSubmitSuccess.value = true
      cart.value = []
      localStorage.removeItem(CART_STORAGE_KEY)

      formData.value = {
        company: '',
        contact: '',
        email: '',
        transfer_method: '火山云',
        industry: '',
        delivery_time: '',
        urgent_delivery_description: '',
        comments: '',
        service_type: 'general',
        is_labeled: 'no',
      } as any
    } catch (error: any) {
      console.error('提交失败:', error)
      alert('抱歉，提交失败，请稍后重试或直接联系我们。')
    } finally {
      isSubmitting.value = false
      hcaptchaToken.value = ''
    }
  }

  const onCaptchaVerified = (token: string) => {
    hcaptchaToken.value = token
    // console.log('Verified!', token)
  }
  const onCaptchaExpired = () => {
    hcaptchaToken.value = ''
  }

  // ======== 平台展示demo数据 ========
  const platformStats = ref({
    visitors: 0,
    dataVolume: 0,
  })

  onMounted(() => {
    const baseDate = new Date('2026-02-18T00:00:00').getTime()
    const now = Date.now()

    const daysPassed = Math.floor((now - baseDate) / (1000 * 60 * 60 * 24))
    const hoursToday = new Date().getHours()

    const baseVisitors = 15200
    const dailyVisitorGrowth = daysPassed * 125
    const hourlyVisitorGrowth = hoursToday * 5
    const visitorJitter = Math.floor(now / (1000 * 60 * 5)) % 10

    const baseVolume = 1
    const dailyVolumeGrowth = daysPassed * 4

    platformStats.value = {
      visitors: baseVisitors + dailyVisitorGrowth + hourlyVisitorGrowth + visitorJitter,
      dataVolume: baseVolume + dailyVolumeGrowth,
    }
  })

  // 格式化数字工具 (例如：15200 变成 15,200)
  // const formatNumber = (num: number) => {
  //   // return num.toLocaleString('en-US')
  //   return num
  // }

  // const toFastumiPro = () => {
  //   window.open('https://fastumi.com/pro')
  // }

  // 最新上架
  // const { data: lastestPublishTasks } = await useFetch('/api/tasks/latest-publish', {
  //  transform: (res: any) => {
  //    console.log(res)
  //    if (res && res.code === 0 && Array.isArray(res.data)) {
  //      return res.data
  //    }
  //  }
  // })

  // 新版本
  const filteredTasks = computed(() => {
    let result = allTasks.value || []

    // 1. 分类过滤 (交集)
    if (selectedL1.value) {
      if (selectedL2.value) {
        result = result.filter((t: any) =>
          t.categories?.some((c: any) => `${c.l1Name}/${c.l2Name}` === selectedL2.value)
        )
      } else {
        result = result.filter((t: any) =>
          t.categories?.some((c: any) => c.l1Name === selectedL1.value)
        )
      }
    }

    // 2. 搜索框过滤 (交集)
    if (searchQuery.value.trim() !== '') {
      const query = searchQuery.value.toLowerCase().trim()
      result = result.filter((t: any) => {
        const matchName = t.name?.toLowerCase().includes(query)
        const matchId = t.sku?.toLowerCase().includes(query)
        const allTagNames = [
          ...(t.tags?.acquisitionUnit ?? []),
          ...(t.tags?.gripperType ?? []),
          ...(t.tags?.scene ?? []),
          ...(t.tags?.marketing ?? []),
        ].map((tag: any) => tag.name)
        const matchTag = allTagNames.some((name: string) => name.toLowerCase().includes(query))
        return matchName || matchId || matchTag
      })
    }

    // ==========================================
    // 3. 营销标签过滤 (Filter)
    // ==========================================
    // 所有 tab 都不过滤，保留全部商品
    // 热销推荐/为您推荐 通过排序阶段的区域划分实现"置顶+顺延托底"策略
    // 综合排序/最新上架/最多播放 直接进行对应排序

    // ==========================================
    // 4. 对应标签的专属排序 (Sort)
    // ==========================================
    result = [...result] // 拷贝数组，避免直接突变原始数据

    switch (selectedSort.value) {
      case 'topConsole6': // 热销推荐
        // 区域1：有"热销推荐"标签的商品，按上架时间倒序
        // 区域2：其余商品按虚拟播放量倒序
        {
          const tagName = sortTagNames.value.topConsole6
          const withTag: any[] = []
          const withoutTag: any[] = []
          result.forEach((t: any) => {
            const hasTag = t.tags?.marketing?.some((tag: any) => tag.name === tagName)
            if (hasTag) withTag.push(t)
            else withoutTag.push(t)
          })
          withTag.sort((a: any, b: any) => {
            const timeA = new Date(a.publishedAt || a.createdAt || 0).getTime()
            const timeB = new Date(b.publishedAt || b.createdAt || 0).getTime()
            return timeB - timeA
          })
          withoutTag.sort((a: any, b: any) => (b.viewCount || 0) - (a.viewCount || 0))
          result = [...withTag, ...withoutTag]
        }
        break

      case 'topConsole7': // 最新上架
        // 严格按上架时间新到旧排序 (优先用 publishedAt，兜底用 createdAt)
        result.sort((a: any, b: any) => {
          const timeA = new Date(a.publishedAt || a.createdAt || 0).getTime()
          const timeB = new Date(b.publishedAt || b.createdAt || 0).getTime()
          return timeB - timeA
        })
        break

      case 'topConsole9': // 最多播放
        // 优先级1：按虚拟播放量倒序
        // 优先级2：播放量相同时按上架时间倒序
        result.sort((a: any, b: any) => {
          const viewDiff = (b.viewCount || 0) - (a.viewCount || 0)
          if (viewDiff !== 0) return viewDiff
          const timeA = new Date(a.publishedAt || a.createdAt || 0).getTime()
          const timeB = new Date(b.publishedAt || b.createdAt || 0).getTime()
          return timeB - timeA
        })
        break

      case 'topConsole8': // 为您推荐
        // 区域1：有"为您推荐"标签的商品，按上架时间倒序
        // 区域2：其余商品按虚拟播放量倒序
        {
          const tagName = sortTagNames.value.topConsole8
          const withTag: any[] = []
          const withoutTag: any[] = []
          result.forEach((t: any) => {
            const hasTag = t.tags?.marketing?.some((tag: any) => tag.name === tagName)
            if (hasTag) withTag.push(t)
            else withoutTag.push(t)
          })
          withTag.sort((a: any, b: any) => {
            const timeA = new Date(a.publishedAt || a.createdAt || 0).getTime()
            const timeB = new Date(b.publishedAt || b.createdAt || 0).getTime()
            return timeB - timeA
          })
          withoutTag.sort((a: any, b: any) => (b.viewCount || 0) - (a.viewCount || 0))
          result = [...withTag, ...withoutTag]
        }
        break

      case 'topConsole5': {
        // 综合排序 - 8分制评分系统
        // 计算最大播放量
        const maxViewCount = Math.max(...result.map((t: any) => t.viewCount || 0), 1)
        // 获取所有商品的上架时间并排序
        const sortedByTime = [...result].sort((a: any, b: any) => {
          const timeA = new Date(a.publishedAt || a.createdAt || 0).getTime()
          const timeB = new Date(b.publishedAt || b.createdAt || 0).getTime()
          return timeB - timeA
        })
        const totalCount = sortedByTime.length

        // 获取标签名称
        const hotTagName = sortTagNames.value.topConsole6 // 热销推荐
        const recommendTagName = sortTagNames.value.topConsole8 // 为您推荐

        // 计算综合得分
        const getScore = (task: any, index: number) => {
          let score = 0

          // 1. 热销标签（4分）- 权重最高
          const marketingTags = task.tags?.marketing ?? []
          const hasHotTag = marketingTags.some((tag: any) => tag.name === hotTagName)
          const hasRecommendTag = marketingTags.some((tag: any) => tag.name === recommendTagName)

          if (hasHotTag) {
            score += 2
          }
          if (hasRecommendTag) {
            score += 2
          }

          // 2. 播放量（1分）- 权重较低
          const viewScore = ((task.viewCount || 0) / maxViewCount) * 2
          score += viewScore

          // 3. 最新上架（2分）
          const percentile = index / totalCount
          if (percentile < 0.25) {
            score += 2
          } else if (percentile < 0.5) {
            score += 1.5
          } else if (percentile < 0.75) {
            score += 1
          } else {
            score += 0.5
          }

          return score
        }

        // 创建带索引和得分的数组
        const scoredTasks = sortedByTime.map((task: any, index: number) => ({
          task,
          index,
          score: getScore(task, index),
        }))

        // 按得分倒序排列
        scoredTasks.sort((a: any, b: any) => b.score - a.score)

        // 提取排序后的任务
        result = scoredTasks.map((item: any) => item.task)
        break
      }
    }

    return result
  })
</script>

<style scoped>
  .market-page {
    background-color: #fefefe;
    color: #1e293b;
    position: relative;
    padding: 2rem 1.5rem;
    /* 恢复trust bar 就注释上面padding样式  */
  }

  .market-container {
    position: relative;
    z-index: 1;
    max-width: 1680px;
    margin: 0 auto;
    display: flex;
    gap: 2rem;
    align-items: flex-start;
  }

  .card {
    background: #ffffff;
    border: 1px solid #e2e8f0;
    border-radius: 12px;
    box-shadow:
      0 1px 3px 0 rgba(0, 0, 0, 0.1),
      0 1px 2px 0 rgba(0, 0, 0, 0.06);
    cursor: pointer;
  }

  /* === 主内容 === */
  .main-content {
    flex: 1;
    min-width: 0;
  }
  .content-header {
    padding: 1.5rem;
    margin-bottom: 2rem;
    display: flex;
    justify-content: space-between;
    align-items: center;
  }
  .page-title {
    font-size: 1.5rem;
    color: #1e293b;
    margin: 0 0 0.5rem 0;
  }
  .page-subtitle {
    color: #64748b;
    font-size: 0.95rem;
    margin: 0;
  }
  .highlight {
    color: #86c022;
    font-weight: 600;
    margin: 0 0.25rem;
  }
  .count-badge {
    background: #f1f5f9;
    padding: 2px 8px;
    border-radius: 12px;
    font-size: 0.8rem;
    margin-left: 0.5rem;
    color: #94a3b8;
  }

  /*  顶部搜索框  */
  .search-bar-container {
    margin-bottom: 1.5rem;
  }
  .search-input-wrapper {
    position: relative;
    display: flex;
    align-items: center;
    background: #ffffff;
    border: 1px solid #cbd5e1;
    border-radius: 30px;
    padding: 0.85rem 1.2rem;
    box-shadow: 0 2px 8px rgba(0, 0, 0, 0.02);
    transition: all 0.2s ease;
  }
  .search-input-wrapper:focus-within {
    border-color: #9fc131;
    box-shadow: 0 4px 12px rgba(159, 193, 49, 0.15);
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
  .search-result-tip {
    margin-top: 0.8rem;
    margin-left: 0.5rem;
    font-size: 0.85rem;
    color: #64748b;
  }
  .search-result-tip strong {
    color: #9fc131;
    font-size: 0.95rem;
  }

  /* 商品网格 */
  .product-grid {
    display: grid;
    grid-template-columns: repeat(auto-fill, minmax(300px, 1fr));
    gap: 1.25rem;
    align-items: stretch;
  }
  .card-wrapper {
    position: relative;
    width: 100%;
    display: flex;
    flex-direction: column;
    height: 100%;
  }
  .product-card {
    display: flex;
    flex-direction: column;
    overflow: hidden;
    transition: all 0.2s;
    padding: 0;
    border-radius: 12px;
    box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
    border: 1px solid rgba(0, 0, 0, 0.01);
    height: 100%;
  }
  .product-card:hover {
    transform: translateY(-4px);
    box-shadow: 0 2px 8px rgba(0, 0, 0, 0.35);
    border-color: #d8e4c0;
    border-width: 1px;
  }
  /* 图片容器 */
  .card-image-wrapper {
    height: 225px;
    position: relative;
    overflow: hidden;
    background: #f1f5f9;
    border-radius: 12px;
    cursor: pointer;
    border-bottom-left-radius: 0px;
    border-bottom-right-radius: 0px;
  }

  .card-image {
    width: 100%;
    height: 100%;
    object-fit: cover;
    will-change: transform;
    transition: transform 0.3s ease;
  }

  .task-tags-container {
    display: flex;
    flex-wrap: wrap;
    gap: 0.5rem;
    margin-bottom: 1.2rem;
    min-height: 3.5rem;
    align-content: flex-start;
  }

  .tag-item-wrapper {
    position: relative;
    display: inline-flex;
  }

  /* 标签本体*/
  .tag-label {
    background: #dfecf2;
    color: #334155;
    padding: 0.25rem 0.5rem;
    border-radius: 4px;
    font-size: 0.75rem;
    font-weight: 500;
    cursor: pointer;
  }

  /* 营销徽章容器 - 靠右对齐 */
  .marketing-badges {
    display: flex;
    justify-content: flex-end;
    gap: 0.75rem;
    margin-top: 0.5rem;
    min-height: 1.5rem;
  }

  /* 徽章基础样式 - 仅图标无背景 */
  .badge {
    font-size: 0.875rem;
    font-weight: 500;
    display: inline-flex;
    align-items: center;
    gap: 0.25rem;
  }

  /* 热销徽章 */
  .badge-hot {
    color: #0e141f; /* 黑色 */
  }

  /* 推荐徽章 */
  .badge-recommend {
    color: #0e141f; /* 黑色 */
  }

  /* New 角标 - 卡片右上角，覆盖并向上向右突出1/3 */
  .new-badge {
    position: absolute;
    top: -8px;
    right: -8px;
    background: #fff;
    color: #22c55e;
    font-size: 0.7rem;
    font-weight: 600;
    width: 33px;
    height: 33px;
    line-height: 33px;
    text-align: center;
    border-radius: 50%;
    z-index: 10;
    box-shadow: 0 2px 8px rgba(0, 0, 0, 0.15);
  }

  /* 悬浮气泡：默认隐藏 */
  .tag-tooltip {
    position: absolute;
    bottom: 125%;
    left: 50%;
    transform: translateX(-50%);
    background: rgba(0, 0, 0, 0.85);
    color: #fff;
    padding: 0.4rem 0.6rem;
    border-radius: 6px;
    font-size: 0.75rem;
    white-space: nowrap;
    z-index: 10;
    pointer-events: none;
    box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);

    /* 鼠标移出时，延迟为 0s，立刻消失 */
    visibility: hidden;
    opacity: 0;
    transition:
      visibility 0s 0s,
      opacity 0.1s 0s;
  }

  /* 气泡小倒三角 */
  .tag-tooltip::after {
    content: '';
    position: absolute;
    top: 100%;
    left: 50%;
    margin-left: -4px;
    border-width: 4px;
    border-style: solid;
    border-color: rgba(0, 0, 0, 0.85) transparent transparent transparent;
  }

  .tag-item-wrapper:hover .tag-tooltip {
    visibility: visible;
    opacity: 1;
    transition:
      visibility 0s 0.3s,
      opacity 0.2s 0.3s;
  }

  /* 超过3个标签的折叠气泡排版 */
  .extra-tags-tooltip {
    display: flex;
    flex-direction: column;
    gap: 0.4rem;
    align-items: center;
  }

  /* 数量字体样式 */
  .task-quantity {
    font-size: 0.75rem;
    color: #94a3b8;
    font-family: monospace;
  }

  /* 播放遮罩效果 */
  .play-mask {
    position: absolute;
    inset: 0;
    background: rgba(0, 0, 0, 0.2);
    display: flex;
    align-items: center;
    justify-content: center;
    opacity: 1;
    transition: opacity 0.3s ease;
  }

  .product-card:hover .play-mask {
    opacity: 1;
    background: rgba(0, 0, 0, 0.05);
  }

  .play-icon {
    font-size: 1.75rem;
    color: white;
    filter: drop-shadow(0 2px 4px rgba(0, 0, 0, 0.3));
    background: rgba(0, 0, 0, 0.6);
    color: white;
    border-radius: 50%;
    display: flex;
    align-items: center;
    justify-content: center;
    width: 50px;
    height: 50px;
    padding-left: 4px;
  }
  .product-card:hover .play-icon {
    width: 60px;
    height: 60px;
    font-size: 2.5rem;
    opacity: 0.8;
  }

  .card-content {
    padding: 1.5rem 1.2rem;
    flex: 1;
    display: flex;
    flex-direction: column;
    min-height: 280px;
  }
  .task-title {
    font-size: 1.15rem;
    margin: 0 0 0.5rem 0;
    color: #1e293b;
    font-weight: 600;
    min-height: 3.6rem;
    line-height: 1.5rem;
    display: -webkit-box;
    -webkit-line-clamp: 2;
    -webkit-box-orient: vertical;
    overflow: hidden;
  }
  .task-desc {
    font-size: 0.9rem;
    color: #64748b;
    margin-bottom: 1.5rem;
    flex: 1;
    line-height: 1.5;
    display: -webkit-box;
    -webkit-line-clamp: 3;
    -webkit-box-orient: vertical;
    overflow: hidden;
  }
  .card-footer {
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-top: auto;
    border-top: 1px solid #f1f5f9;
    padding-top: 1rem;
  }
  .card-footer .card-footer-container {
    display: flex;
    justify-content: space-between;
    flex-direction: column;
    gap: 0.3rem;
  }
  .task-id,
  .task-duration,
  .task-views {
    font-size: 0.75rem;
    color: #94a3b8;
    font-family: monospace;
  }
  .btn-add {
    background: #9fc131;
    color: white;
    border: none;
    padding: 0.6rem 0.8rem;
    border-radius: 6px;
    font-weight: 600;
    cursor: pointer;
    transition: opacity 0.2s;
  }
  .btn-add:hover {
    opacity: 0.9;
  }
  .btn-add.added {
    background: #f1f5f9;
    color: #94a3b8;
    cursor: default;
    pointer-events: none;
  }
  .empty-state {
    grid-column: 1 / -1;
    text-align: center;
    padding: 4rem;
    color: #64748b;
    font-size: 1rem;
  }

  /* 购物车抽屉样式 */
  .cart-overlay {
    position: fixed;
    inset: 0;
    background: rgba(0, 0, 0, 0.4);
    z-index: 999;
    backdrop-filter: blur(3px);
  }
  .cart-drawer {
    position: fixed;
    right: -500px;
    top: 16px;
    bottom: 16px;
    width: 460px;
    /* background: #ffffff; */
    background: #f5f5f5;
    border-radius: 24px;
    z-index: 1000;
    box-shadow: -4px 10px 30px rgba(0, 0, 0, 0.15);
    transition: right 0.05s cubic-bezier(0.4, 0, 0.2, 1);
    display: flex;
    flex-direction: column;
    overflow: hidden;
  }
  .cart-drawer.open {
    /* right: 0; */
    right: 16px;
  }
  .cart-header {
    padding: 1.5rem 0;
    margin: 0 1.25rem;
    border-bottom: 1px solid #282828;
    display: flex;
    justify-content: space-between;
    align-items: center;
    /* background: white; */
    background: #f5f5f5;
  }
  .cart-header-title {
    display: flex;
    align-items: center;
    gap: 0.6rem;
  }
  .cart-header h2 {
    margin: 0;
    font-size: 1.3rem;
    font-weight: 800;
    color: #1a1a1a;
  }
  .cart-title-icon img {
    /* font-size: 3rem; */
    width: 28px;
    height: 28px;
    margin-top: 5px;
  }
  .close-btn {
    background: none;
    border: none;
    font-size: 1.5rem;
    color: #94a3b8;
    cursor: pointer;
    transition: color 0.2s;
  }
  .close-btn:hover {
    color: #1a1a1a;
  }
  /* 购物车中间区域 */
  .cart-body {
    flex: 1;
    overflow-y: auto;
    padding: 0.5rem 1rem;
    display: flex;
    flex-direction: column;
    margin-top: 1.25rem;
    margin-bottom: 1.5rem;
  }
  .empty-cart {
    text-align: center;
    color: #94a3b8;
    margin-top: 3rem;
  }

  /* 购物车单项 */
  .cart-item {
    display: flex;
    gap: 1.2rem;
    padding: 0.75rem;
    border-bottom: 1px solid #f1f5f9;
    background: #ffffff;
    margin-bottom: 0.5rem;
    border-radius: 12px;
  }

  /* 缩略图 */
  .item-image-wrapper {
    width: 130px;
    height: 110px;
    border-radius: 10px;
    overflow: hidden;
    position: relative;
    flex-shrink: 0;
    background: #f8fafc;
  }
  .item-image {
    width: 100%;
    height: 100%;
    object-fit: cover;
  }
  .item-play-mask {
    position: absolute;
    inset: 0;
    background: rgba(0, 0, 0, 0.2);
    display: flex;
    align-items: center;
    justify-content: center;
  }
  .item-play-icon {
    width: 24px;
    height: 24px;
    background: rgba(0, 0, 0, 0.5);
    color: white;
    border-radius: 50%;
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 10px;
  }

  /* 信息排版 */
  .item-info-wrapper {
    flex: 1;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
  }
  .item-title-row {
    display: flex;
    justify-content: space-between;
    align-items: flex-start;
  }
  .item-title {
    margin-right: 0.75rem;
    font-size: 1.1rem;
    font-weight: 700;
    color: #1a1a1a;
  }
  .btn-delete {
    background: none;
    border: none;
    color: #ef4444;
    cursor: pointer;
    font-size: 1.2rem;
    padding: 0;
    transition: transform 0.2s;
  }
  .btn-delete:hover {
    transform: scale(1.1);
  }
  .item-id {
    font-size: 0.75rem;
    color: #94a3b8;
    margin-bottom: 0.8rem;
    margin-top: 0.2rem;
  }

  .item-controls-row {
    display: flex;
    justify-content: space-between;
    align-items: flex-end;
  }

  .item-qty {
    display: flex;
    flex-direction: column;
    gap: 0.3rem;
  }
  .qty-label {
    font-size: 0.75rem;
    color: #94a3b8;
  }
  .stepper {
    display: flex;
    align-items: center;
    background: #f8fafc;
    border-radius: 6px;
    border: 1px solid #e2e8f0;
    overflow: hidden;
    height: 28px;
    transition: all 0.3s ease;
  }
  .stepper.is-error {
    border-color: #ef4444;
    background: #fff5f5;
    box-shadow: 0 0 0 2px rgba(239, 68, 68, 0.2);
  }
  .step-btn {
    width: 28px;
    height: 100%;
    background: transparent;
    border: none;
    color: #64748b;
    font-size: 1.1rem;
    font-weight: 600;
    cursor: pointer;
    display: flex;
    align-items: center;
    justify-content: center;
  }
  .step-btn:hover {
    background: #e2e8f0;
    color: #1a1a1a;
  }
  .stepper input {
    width: 44px;
    height: 100%;
    text-align: center;
    border: none;
    background: transparent;
    font-size: 0.9rem;
    font-weight: 600;
    color: #1a1a1a;
    -moz-appearance: textfield;
  }
  .stepper input::-webkit-outer-spin-button,
  .stepper input::-webkit-inner-spin-button {
    -webkit-appearance: none;
    margin: 0;
  }

  /* 单个价格 */
  .item-price-block {
    display: flex;
    flex-direction: column;
    align-items: flex-start;
    gap: 0.1rem;
  }
  .price-label {
    font-size: 0.75rem;
    color: #94a3b8;
  }
  .price-value {
    font-size: 1.2rem;
    font-weight: 800;
    color: #1a1a1a;
  }
  .currency {
    font-size: 0.9rem;
    margin-right: 2px;
  }

  /* 底部结算 */
  .cart-footer {
    padding: 1.5rem 0rem;
    margin: 0 1.25rem;
    background: #f5f5f5;
    border-top: 1px solid #f1f5f9;
    box-shadow: 0 -4px 20px rgba(0, 0, 0, 0.02);
    border-top: 1px solid #c7c7c7;
  }
  .total-row {
    display: flex;
    justify-content: space-between;
    align-items: flex-end;
    margin-bottom: 1.5rem;
  }
  .total-label {
    font-size: 1rem;
    color: #64748b;
    margin-bottom: 0.4rem;
  }
  .total-price {
    font-size: 2rem;
    font-weight: 800;
    color: #1a1a1a;
  }
  .total-price .currency {
    font-size: 1.4rem;
  }

  .btn-checkout {
    width: 100%;
    padding: 1rem;
    background: #9fc131;
    color: #1a1a1a;
    border: none;
    border-radius: 30px;
    font-weight: 800;
    font-size: 1.2rem;
    letter-spacing: 4px;
    cursor: pointer;
    transition:
      transform 0.1s,
      background 0.05s;
  }
  .btn-checkout:hover {
    background: #8eaf28;
    transform: translateY(-2px);
  }

  /* 03-02 购物车加勾选功能 */
  .item-checkbox-wrapper {
    display: flex;
    align-items: center;
    justify-content: center;
  }

  .custom-checkbox {
    appearance: none;
    -webkit-appearance: none;
    width: 22px;
    height: 22px;
    border: 2px solid #cbd5e1;
    border-radius: 50%;
    outline: none;
    cursor: pointer;
    position: relative;
    transition: all 0.2s;
    background: #ffffff;
    flex-shrink: 0;
  }
  .custom-checkbox:hover {
    border-color: #9fc131;
  }
  .custom-checkbox:checked {
    background-color: #9fc131;
    border-color: #9fc131;
  }
  .custom-checkbox:checked::after {
    content: '';
    position: absolute;
    top: 50%;
    left: 50%;
    transform: translate(-50%, -60%) rotate(45deg);
    width: 5px;
    height: 10px;
    border: solid white;
    border-width: 0 2px 2px 0;
  }

  .footer-summary-row {
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: 1rem;
    padding-bottom: 1rem;
    border-bottom: 1px dashed #e2e8f0;
  }
  .select-all-label {
    display: flex;
    align-items: center;
    gap: 0.5rem;
    font-size: 0.95rem;
    color: #1e293b;
    cursor: pointer;
    font-weight: 600;
  }
  .selected-count {
    font-weight: 400;
    color: #64748b;
    font-size: 0.85rem;
  }
  .estimated-volume {
    font-size: 0.85rem;
    color: #64748b;
    background: #f8fafc;
    padding: 4px 10px;
    border-radius: 20px;
    border: 1px solid #e2e8f0;
  }
  .estimated-volume strong {
    color: #9fc131;
  }

  .btn-checkout.is-disabled {
    background: #e2e8f0;
    color: #94a3b8;
    cursor: not-allowed;
    letter-spacing: 1px;
    box-shadow: none;
    transform: none;
  }

  /* Checkout 弹窗 */
  .checkout-modal-overlay {
    position: fixed;
    inset: 0;
    background: rgba(0, 0, 0, 0.45);
    z-index: 1001;
    display: flex;
    align-items: center;
    justify-content: center;
    backdrop-filter: blur(4px);
    padding: 2rem;
  }

  .checkout-modal {
    width: 100%;
    max-width: 1100px;
    max-height: 90vh;
    background: #ffffff;
    border-radius: 16px;
    display: flex;
    flex-direction: column;
    overflow: hidden;
    box-shadow: 0 20px 40px rgba(0, 0, 0, 0.1);
  }

  .modal-header {
    padding: 1.2rem 2rem;
    border-bottom: 1px solid #f1f5f9;
    display: flex;
    justify-content: space-between;
    align-items: center;
    background: white;
    position: relative;
  }
  .modal-header h2 {
    margin: 0;
    color: #1a1a1a;
    font-size: 1.35rem;
    font-weight: 800;
    position: absolute;
    left: 50%;
    transform: translateX(-50%);
  }
  .back-btn {
    background: none;
    border: none;
    color: #64748b;
    cursor: pointer;
    display: flex;
    align-items: center;
    justify-content: center;
    padding: 0;
    transition:
      color 0.2s,
      transform 0.2s;
  }
  .back-btn:hover {
    color: #1a1a1a;
    transform: translateX(-2px);
  }
  .modal-body {
    display: flex;
    flex: 1;
    overflow: hidden;
    flex-direction: row;
  }

  /* --- 左侧表单区 --- */
  .checkout-form {
    flex: 1.6;
    padding: 2rem;
    overflow-y: auto;
    background: white;
  }

  .form-section {
    margin-bottom: 2rem;
  }
  .section-title {
    font-size: 1.05rem;
    color: #1a1a1a;
    margin: 0 0 1.2rem 0;
    padding-bottom: 0.8rem;
    border-bottom: 1px solid #f1f5f9;
    font-weight: 700;
    display: flex;
    align-items: center;
    gap: 0.5rem;
  }
  .sec-icon {
    width: 18px;
    height: 18px;
    object-fit: contain;
  }

  /* 表单行与对齐布局 */
  .form-row {
    display: flex;
    gap: 1.5rem;
  }
  .form-row .form-group-inline {
    flex: 1;
  }
  .form-group-inline {
    display: flex;
    align-items: center;
    margin-bottom: 1.2rem;
  }
  .form-group-inline label {
    width: 110px;
    flex-shrink: 0;
    font-size: 0.9rem;
    color: #1a1a1a;
    font-weight: 500;
  }
  .form-group-flex {
    display: flex;
    align-items: flex-start;
    margin-bottom: 1.2rem;
  }
  .form-group-flex .label-col {
    width: 120px;
    flex-shrink: 0;
    font-size: 0.9rem;
    color: #1a1a1a;
    font-weight: 500;
    padding-top: 2px;
  }
  .input-col {
    flex: 1;
  }
  .required {
    color: #ff0000;
  }

  .form-control {
    flex: 1;
    width: 100%;
    padding: 0.6rem 0.8rem;
    border: 1px solid #d1d5db;
    border-radius: 6px;
    outline: none;
    font-size: 0.95rem;
    color: #1a1a1a;
    transition: border 0.2s;
    background: #ffffff;
  }
  .form-control:focus {
    border-color: #9fc131;
  }
  textarea.form-control {
    resize: vertical;
  }
  select.form-select {
    width: 180px;
    padding: 0.6rem 0.4rem;
    border: 1px solid #d1d5db;
    border-radius: 6px;
    outline: none;
    font-size: 0.95rem;
    color: #1a1a1a;
    transition: border 0.2s;
    background: #ffffff;
  }
  select:invalid {
    color: #999;
  }

  /* 提示警告框 */
  .volume-alert-box {
    background: #f8fafc;
    border: 1px solid #e2e8f0;
    border-radius: 6px;
    padding: 0.8rem 1rem;
    margin-bottom: 1.5rem;
  }
  .volume-text {
    font-size: 0.95rem;
    color: #1e293b;
  }
  .volume-text strong {
    color: #9fc131;
  }
  .volume-warning {
    margin-top: 0.5rem;
    color: #ef4444;
    font-size: 0.85rem;
    font-weight: 600;
  }
  .error-tip {
    color: #ef4444;
    font-size: 0.85rem;
    margin-left: 0.5rem;
  }

  .radio-group-vertical {
    display: flex;
    flex-direction: column;
    gap: 1rem;
  }
  .custom-radio-label {
    display: flex;
    align-items: center;
    cursor: pointer;
    font-size: 0.9rem;
    color: #334155;
    gap: 0.6rem;
  }
  .custom-radio-label input[type='radio'] {
    display: none;
  }
  .radio-circle {
    width: 16px;
    height: 16px;
    border: 1px solid #cbd5e1;
    border-radius: 50%;
    display: inline-block;
    position: relative;
    transition: all 0.2s;
  }
  .custom-radio-label input:checked + .radio-circle {
    border-color: #9fc131;
    background: white;
  }
  .custom-radio-label input:checked + .radio-circle::after {
    content: '';
    position: absolute;
    width: 8px;
    height: 8px;
    background: #9fc131;
    border-radius: 50%;
    top: 50%;
    left: 50%;
    transform: translate(-50%, -50%);
  }
  .custom-radio-label.disabled-item {
    opacity: 0.5;
    cursor: not-allowed;
  }
  .urgent-input-wrapper {
    margin-top: 0.5rem;
  }

  /* 失焦校验失败的红框提示 */
  .input-error {
    border-color: #ef4444 !important;
    background-color: #fff5f5 !important;
  }
  .input-error:focus {
    box-shadow: 0 0 0 3px rgba(239, 68, 68, 0.1) !important;
  }

  /* 底部提交按钮 */
  .hcaptcha-section {
    display: flex;
    justify-content: flex-end;
    margin-top: 1rem;
    margin-bottom: 0;
  }
  /* 底部提交区域 */
  .form-actions-wrapper {
    display: flex;
    flex-direction: row;
    justify-content: space-between;
    align-items: center;
    margin-top: 2rem;
    padding-top: 1.5rem;
  }

  /* 协议复选框 */
  .terms-checkbox-label {
    display: flex;
    align-items: center;
    gap: 0.5rem;
    font-size: 1rem;
    letter-spacing: 0.2rem;
    color: #2c2c2c;
    cursor: pointer;
  }
  .terms-checkbox-label span {
    font-weight: 700;
  }
  .terms-checkbox-label .small-checkbox {
    width: 16px;
    height: 16px;
    border-width: 1px;
  }
  .terms-link {
    color: #9fc131;
    text-decoration: none;
    font-weight: 500;
  }
  .terms-link:hover {
    text-decoration: underline;
  }

  .form-actions {
    display: flex;
    justify-content: flex-end;
    margin-top: 0.5rem;
  }
  .btn-submit {
    width: 180px;
    padding: 0.75rem;
    background: #9fc131;
    color: #000;
    border: none;
    border-radius: 30px;
    font-weight: 800;
    font-size: 1.2rem;
    letter-spacing: 4px;
    cursor: pointer;
  }
  .btn-submit-large {
    padding: 0.8rem 3rem;
    border: none;
    background: #9fc131;
    color: #000;
    border-radius: 30px;
    cursor: pointer;
    transition: all 0.1s;
    font-weight: 800;
    font-size: 1.2rem;
    letter-spacing: 4px;
  }
  .btn-submit-large:hover {
    opacity: 0.9;
    transform: translateY(-1px);
  }
  .btn-submit-large:disabled {
    background: #e2e8f0;
    color: #94a3b8;
    cursor: not-allowed;
    box-shadow: none;
    transform: none;
    opacity: 1;
  }

  /* 右侧汇总区 */
  .checkout-summary {
    flex: 1;
    background: #f5f5f5;
    padding: 2rem;
    display: flex;
    flex-direction: column;
    border-left: 1px solid #e2e8f0;
    border-radius: 20px;
    margin: 30px 15px;
  }
  .summary-header {
    display: flex;
    justify-content: space-between;
    align-items: flex-end;
    border-bottom: 2px solid #e2e8f0;
    padding-bottom: 0.8rem;
    margin-bottom: 1rem;
  }
  .sum-title {
    font-size: 1.1rem;
    font-weight: 800;
    color: #1a1a1a;
    display: flex;
    align-items: center;
    gap: 0.5rem;
  }
  .sum-count {
    font-size: 0.85rem;
    color: #64748b;
  }

  /* 滚动列表 */
  .summary-list-scroll {
    flex: 1;
    overflow-y: auto;
    display: flex;
    flex-direction: column;
    padding-right: 0.5rem;
  }
  .summary-list-scroll::-webkit-scrollbar {
    width: 4px;
  }
  .summary-list-scroll::-webkit-scrollbar-thumb {
    background: #cbd5e1;
    border-radius: 4px;
  }

  .sum-item-new {
    padding: 1rem 0;
    border-bottom: 1px solid #e2e8f0;
  }
  .sum-item-name {
    font-weight: 600;
    color: #1a1a1a;
    font-size: 0.95rem;
    margin-bottom: 0.5rem;
  }
  .sum-item-bot {
    display: flex;
    justify-content: space-between;
    font-size: 0.85rem;
    color: #64748b;
  }
  .sum-item-qty {
    color: #9fc131;
  }
  .sum-item-price strong {
    color: #1a1a1a;
    font-size: 1.1rem;
  }

  /* 底部汇总计价 */
  .summary-footer-new {
    margin-top: 1.5rem;
    padding-top: 1rem;
  }
  .cost-breakdown-mini {
    display: flex;
    flex-direction: column;
    gap: 0.5rem;
    margin-bottom: 1.2rem;
    font-size: 0.85rem;
    color: #64748b;
  }
  .cost-row-mini {
    display: flex;
    justify-content: space-between;
  }
  .deposit-text {
    color: #f59e0b;
  }

  .sum-total-row {
    display: flex;
    justify-content: space-between;
    align-items: flex-end;
    border-top: 2px solid #1a1a1a;
    padding-top: 1rem;
  }
  .total-label {
    font-size: 1rem;
    color: #64748b;
    margin-bottom: 4px;
  }
  .total-amount {
    font-size: 1.8rem;
    font-weight: 800;
    color: #1a1a1a;
  }

  .sum-disclaimer {
    font-size: 0.75rem;
    color: #94a3b8;
    text-align: right;
    margin-top: 0.5rem;
  }
  /* 成功提交 */
  .success-state {
    padding: 3rem 1rem;
    text-align: center;
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    background: white;
    border-radius: 0 0 12px 12px;
  }

  .success-icon {
    font-size: 4rem;
    margin-bottom: 1.5rem;
  }

  .success-state h3 {
    font-size: 1.5rem;
    color: #1e293b;
    margin-bottom: 1rem;
  }

  .success-state p {
    color: #64748b;
    margin-bottom: 2rem;
    line-height: 1.6;
    font-size: 1.05rem;
  }

  .success-state strong {
    color: #86c022;
  }

  /* 右侧预览清单样式 */
  .sum-price {
    color: #f97316;
    font-weight: 500;
  }

  .summary-tip {
    font-size: 0.75rem;
    color: #94a3b8;
    margin-top: 1rem;
    text-align: right;
  }
  /* PC端：隐藏移动端专属元素 */
  .sidebar-overlay,
  .close-sidebar-btn,
  .mobile-filter-bar {
    display: none;
  }

  /* 移动端样式 (< 768px) */
  @media (max-width: 768px) {
    .market-page {
      /* padding: 1rem; */
    }
    .market-container {
      flex-direction: column;
      gap: 1rem;
      align-items: stretch;
      padding: 1rem;
    }
    .main-content {
      width: 100%;
    }
    /* 移动端专属元素  */
    .close-sidebar-btn {
      display: block;
      background: none;
      border: none;
      font-size: 1.5rem;
      color: #94a3b8;
      cursor: pointer;
    }
    .mobile-filter-bar {
      display: flex;
      justify-content: space-between;
      align-items: center;
      background: #ffffff;
      padding: 0.8rem 1.2rem;
      border-radius: 12px;
      border: 1px solid #e2e8f0;
      margin-bottom: 1.2rem;
      box-shadow: 0 2px 8px rgba(0, 0, 0, 0.02);
    }
    .btn-toggle-filter {
      display: flex;
      align-items: center;
      gap: 0.5rem;
      background: none;
      border: none;
      font-size: 1rem;
      font-weight: 700;
      color: #1a1a1a;
      cursor: pointer;
      padding: 0;
    }
    .current-filter-text {
      font-size: 0.85rem;
      color: #9fc131;
      font-weight: 600;
      background: rgba(159, 193, 49, 0.1);
      padding: 4px 10px;
      border-radius: 20px;
    }
    .product-grid {
      grid-template-columns: 1fr;
    }
    .cart-drawer {
      width: calc(100vw - 32px);
      right: -100vw;
    }
    .cart-drawer.open {
      right: 16px;
    }
    .cart-item {
      flex-direction: column;
    }
    .item-image-wrapper {
      width: 100%;
      height: 180px;
    }

    /* 表单弹窗适配 */
    .modal-body {
      flex-direction: column-reverse;
      overflow-y: auto;
    }
    .checkout-form,
    .checkout-summary {
      border-radius: 0;
      border-left: none;
    }
    .form-row {
      flex-direction: column;
      gap: 0;
    }
    .form-actions-wrapper {
      display: flex;
      flex-direction: column;
      /* justify-content: space-between;     */
      align-items: center;
      /* padding-top: 1.5rem; */
    }
    .form-actions-wrapper label {
      margin-bottom: 1.5rem;
    }
  }
  .form-control-static {
    flex: 1;
    padding: 0.6rem 0.8rem;
    border: 1px solid #e2e8f0;
    border-radius: 6px;
    font-size: 0.95rem;
    color: #64748b;
    background: #f8fafc;
  }
  .fixed-tools-wrapper {
    position: fixed;
    bottom: 1rem;
    left: 6rem;
    width: 100%;
    height: 0;
    z-index: 1999;
    /* 2. 关键魔法：让这个全屏隐形层允许鼠标穿透，否则会挡住页面下方的点击！ */
    pointer-events: none;
  }

  .fixed-tools-container {
    /* 3. 和你的 .market-container 保持一模一样的宽度和居中规则 */
    max-width: 1680px;
    margin: 0 auto;
    position: relative;
    width: 100%;
  }

  /* 如果你的 BackToTop 组件没有暴露 class 属性，你可以用 :deep() 穿透控制它 */
  .fixed-tools-container :deep(.btt-btn),
  .btt-btn {
    position: absolute;
    right: 1.5rem;
    bottom: 0;

    pointer-events: auto;
  }
  @media (min-width: 769px) and (max-width: 2200px) {
    .fixed-tools-wrapper {
      left: 0rem;
      bottom: 6rem;
    }
  }
  /* 移动端适配：小屏幕下可能不需要这么复杂的对齐，直接靠右即可，或者隐藏 */
  @media (max-width: 768px) {
    .fixed-tools-container :deep(.btt-btn),
    .btt-btn {
      position: fixed;
      right: 16px;
      bottom: 1rem;
    }
  }
</style>
