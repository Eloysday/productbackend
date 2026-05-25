export const INDUSTRY_OPTIONS = [
  { value: '工业', label: '工业' },
  { value: '物流', label: '物流' },
  { value: '医疗', label: '医疗' },
  { value: '教育', label: '教育' },
  { value: '科研', label: '科研' },
  { value: '农业', label: '农业' },
  { value: '餐饮', label: '餐饮' },
  { value: '家政', label: '家政' },
] as const

export const INDUSTRY_VALUES = INDUSTRY_OPTIONS.map((o) => o.value)
export type IndustryValue = (typeof INDUSTRY_OPTIONS)[number]['value']

export const isValidIndustry = (v: string): v is IndustryValue =>
  (INDUSTRY_VALUES as readonly string[]).includes(v)

export function useMarketEnums() {
  return {
    INDUSTRY_OPTIONS,
    INDUSTRY_VALUES,
    isValidIndustry,
  }
}
