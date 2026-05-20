<template>
  <div class="platform-stats-banner">
    <div class="stat-item">
      <div class="stat-icon-wrapper visitor-bg">
        <img
          src="/images/data-market/general/icon_user_plus.svg"
          class="stat-icon"
          alt="visitors"
        />
      </div>
      <div class="stat-info">
        <span class="stat-label">累计服务访问者</span>
        <div class="stat-value-box">
          <strong class="stat-value">{{ formatNumber(platformStats.visitors) }}</strong>
          <span class="stat-unit">人次</span>
        </div>
      </div>
    </div>

    <div class="stat-divider"></div>

    <div class="stat-item">
      <div class="stat-icon-wrapper volume-bg">
        <img src="/images/data-market/general/icon_dataVolume.svg" class="stat-icon" alt="volume" />
      </div>
      <div class="stat-info">
        <span class="stat-label">数据交付总量</span>
        <div class="stat-value-box">
          <strong class="stat-value">{{ formatNumber(platformStats.dataVolume) }}</strong>
          <span class="stat-unit">GB</span>
        </div>
      </div>
    </div>

    <div class="stat-divider"></div>

    <div class="stat-item stat-item-click" @click="toFastumiPro()">
      <div class="stat-icon-wrapper home-bg">
        <img
          src="/images/data-market/general/icon_home.svg"
          class="stat-icon home-fastumipro"
          alt="fastumi_pro"
        />
      </div>
      <div class="stat-info">
        <span class="stat-label">了解更多</span>
        <div class="stat-value-box">
          <span class="stat-unit">FastUMI Pro</span>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
  // 格式化数字工具 (例如：15200 变成 15,200)
  const formatNumber = (num: number) => {
    return num.toLocaleString('en-US')
    // return num
  }

  const toFastumiPro = () => {
    window.open('https://fastumi.com/pro')
  }
  //  平台展示demo数据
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
</script>

<style scoped>
  .platform-stats-banner {
    display: flex;
    align-items: center;
    justify-content: space-around;
    background: linear-gradient(135deg, #ffffff 0%, #f8fafc 100%);
    border: 1px solid #e2e8f0;
    border-radius: 12px;
    padding: 1.5rem 2rem;
    margin-bottom: 1.5rem;
    box-shadow: 0 4px 15px rgba(0, 0, 0, 0.02);
  }

  .stat-item {
    display: flex;
    align-items: center;
    gap: 1.2rem;
    flex: 1;
    justify-content: center;
  }
  .stat-item-click {
    cursor: pointer;
  }
  .stat-icon-wrapper {
    width: 48px;
    height: 48px;
    border-radius: 12px;
    display: flex;
    align-items: center;
    justify-content: center;
    flex-shrink: 0;
  }
  .visitor-bg {
    background: linear-gradient(135deg, #e0f2fe 0%, #bae6fd 100%);
  }
  .volume-bg {
    background: linear-gradient(135deg, #f4f7e6 0%, #e4f0b3 100%);
  }
  .home-bg {
    background: linear-gradient(135deg, #e0f2fe 0%, #d1d1d1 100%);
  }
  .stat-icon {
    width: 33px;
    height: 33px;
    opacity: 0.8;
  }

  .home-fastumipro {
    width: 28px;
    height: 28px;
  }

  .stat-info {
    display: flex;
    flex-direction: column;
    gap: 0.2rem;
  }

  .stat-label {
    font-size: 0.95rem;
    color: #64748b;
    font-weight: 500;
  }

  .stat-value-box {
    display: flex;
    align-items: baseline;
    gap: 0.3rem;
  }

  .stat-value {
    font-size: 1.8rem;
    font-weight: 800;
    color: #1e293b;
    font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, monospace;
    letter-spacing: -0.5px;
  }

  .stat-unit {
    font-size: 0.95rem;
    color: #94a3b8;
    font-weight: 600;
  }

  /* 柔和的中间分割线 */
  .stat-divider {
    width: 1px;
    height: 40px;
    background: #e2e8f0;
    margin: 0 2rem;
  }
  @media (max-width: 768px) {
    /* 商城数据看板样式  */
    .platform-stats-banner {
      flex-direction: column;
      gap: 1.5rem;
      padding: 1.2rem;
    }
    .stat-item {
      width: 100%;
      justify-content: flex-start;
      padding-left: 1rem;
    }
    .stat-divider {
      width: 80%;
      height: 1px;
      margin: 0 auto;
    }
  }
</style>
