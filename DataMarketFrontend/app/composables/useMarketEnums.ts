// 商城前端的业务枚举常量。原本散落在 pages/index.vue 多处（行业 3 处、SORT_TAG_NAMES、营销标签名）。
// 后端目前仍按中文名存 tag.name，因此这里维持中文映射；待 Tag 表加 system_key 字段后改为按 key 引用（见 OPTIMIZATION_PLAN.md §3.1）。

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

/**
 * 排序 tab 的 i18n key → 后端存储的中文 tag 名。
 * 仅用于 `t.tags.includes(...)` 过滤。
 * TODO 待后端 Tag 表加 system_key 后改成按 key 走，与中文解耦。
 */
export const SORT_TAG_NAMES: Record<string, string> = {
  topConsole6: '热销推荐',
  topConsole7: '最新上架',
  topConsole8: '为您推荐',
  topConsole9: '最多播放',
}

/** 营销标签名集合（用于把营销 tag 从任务 tag 中分离） */
export const MARKETING_TAG_NAMES = ['热销推荐', '最新上架', '为您推荐', '最多播放'] as const
export const MARKETING_TAG_NAME_SET: ReadonlySet<string> = new Set(MARKETING_TAG_NAMES)

export const isMarketingTag = (name: string): boolean => MARKETING_TAG_NAME_SET.has(name)

export function useMarketEnums() {
  return {
    INDUSTRY_OPTIONS,
    INDUSTRY_VALUES,
    isValidIndustry,
    SORT_TAG_NAMES,
    MARKETING_TAG_NAMES,
    MARKETING_TAG_NAME_SET,
    isMarketingTag,
  }
}
