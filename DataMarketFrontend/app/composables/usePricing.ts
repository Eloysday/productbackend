// 商城计价规则：价格矩阵 + 单价计算 + 双手系数
// 原本在 pages/index.vue 和 TaskDetailModal.vue 各有一份；详情弹窗当时只有 general+no 一档与首页不一致。
// 统一为一份完整矩阵，由各使用方按需传 serviceType / isLabeled。

export type ServiceType = 'general' | 'custom'
export type IsLabeled = 'no' | 'yes'

interface PriceTier {
  '0-10': number
  '10-30': number
  '30-50': number
}

const BASE_PRICE_MATRIX: Record<ServiceType, Record<IsLabeled, PriceTier>> = {
  general: {
    no: { '0-10': 0.66, '10-30': 0.78, '30-50': 0.99 },
    yes: { '0-10': 0.88, '10-30': 1.0, '30-50': 1.28 },
  },
  custom: {
    no: { '0-10': 1.88, '10-30': 2.28, '30-50': 2.88 },
    yes: { '0-10': 2.56, '10-30': 3.28, '30-50': 3.88 },
  },
}

const TWO_HAND_COEFFICIENT = 1.8
const ONE_HAND_COEFFICIENT = 1

function getUnitPrice(serviceType: ServiceType, isLabeled: IsLabeled, durationSec: number): number {
  const base: PriceTier = BASE_PRICE_MATRIX[serviceType][isLabeled]
  if (durationSec <= 10) return base['0-10']
  if (durationSec <= 30) return base['10-30']
  if (durationSec <= 50) return base['30-50']
  const stepDelta = base['30-50'] - base['10-30']
  const extraSteps = Math.ceil((durationSec - 50) / 20)
  return base['30-50'] + extraSteps * stepDelta
}

function getHandCoefficient(operationType: string | undefined): number {
  const t = operationType || 'two_hand'
  return t === 'one_hand' || t.includes('单') ? ONE_HAND_COEFFICIENT : TWO_HAND_COEFFICIENT
}

export interface PriceOptions {
  serviceType?: ServiceType
  isLabeled?: IsLabeled
}

export function usePricing() {
  /** 计算指定操作类型 / 时长 / 数量下的总价。返回 toFixed(2) 字符串便于直接展示 */
  const calculatePrice = (
    operationType: string,
    durationSec: number,
    count: number,
    opts: PriceOptions = {}
  ): string => {
    const serviceType = opts.serviceType ?? 'general'
    const isLabeled = opts.isLabeled ?? 'no'
    const safeDuration = durationSec || 30
    const safeCount = count || 0
    const unit = getUnitPrice(serviceType, isLabeled, safeDuration)
    const coef = getHandCoefficient(operationType)
    return (unit * safeCount * coef).toFixed(2)
  }

  /** 100 条数据的报价（详情卡用），默认 general / no */
  const calculatePriceFor100 = (
    operationType: string,
    durationSec: number,
    opts: PriceOptions = {}
  ): string => calculatePrice(operationType, durationSec, 100, opts)

  return { calculatePrice, calculatePriceFor100 }
}
